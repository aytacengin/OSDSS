"""Technician-hosted rendezvous for the explicitly selected USB Nexus session."""
from __future__ import annotations

import asyncio
import hmac
import ipaddress
import json
import re
import secrets
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import Request, build_opener

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve
from websockets.exceptions import WebSocketException

from .usb_bridge_codes import Rendezvous, _NoRedirect, decode_route
from .usb_bridge_tunnel import CHUNK, HOST, TunnelError, _Background, _pipe


def public_tunnel_address(host):
    """Resolve only the advertised public tunnel. Never send credentials to a LAN address."""
    if not HOST.fullmatch(host):
        raise TunnelError("invalid_code")
    try:
        addresses = [row[4][0] for row in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)]
    except OSError:
        addresses = []
    for address in addresses:
        if ipaddress.ip_address(address).is_global:
            return address
    request = Request("https://cloudflare-dns.com/dns-query?type=A&name=" + host,
                      headers={"Accept": "application/dns-json"})
    with build_opener(_NoRedirect()).open(request, timeout=4) as response:
        result = json.loads(response.read(16385))
    for answer in result.get("Answer", []):
        if answer.get("type") == 1 and answer.get("name", "").rstrip(".").lower() == host:
            address = ipaddress.IPv4Address(answer["data"])
            if address.is_global:
                return str(address)
    raise OSError("Public tunnel address unavailable")


class ReverseRelay:
    """Pair loopback Nexus streams with authenticated customer connections."""
    def __init__(self, expires):
        self.expires = expires
        self.token = None
        self.health = "/ready/" + secrets.token_urlsafe(24)
        self.idle = {}
        self.available = asyncio.Event()
        self.web = self.tcp = None

    async def start(self):
        self.web = await serve(self._incoming, "127.0.0.1", 0, process_request=self._authorize,
                               compression=None, max_size=CHUNK, max_queue=4, close_timeout=2)
        self.tcp = await asyncio.start_server(self._local, "127.0.0.1", 0)

    def _authorize(self, connection, request):
        if request.path == self.health:
            if request.headers.get("Upgrade", "").lower() == "websocket":
                return None
            return connection.respond(200, "OSDSS reverse ready\n")
        if request.path != "/customer" or self.expires <= time.time() or not self.token:
            return connection.respond(404, "Unavailable\n")
        auth = request.headers.get_all("Authorization")
        if len(auth) != 1 or not hmac.compare_digest(auth[0].encode(), ("Bearer " + self.token).encode()):
            return connection.respond(401, "Unauthorized\n")
        if len(self.web.connections) >= 12:
            return connection.respond(429, "Busy\n")

    async def _incoming(self, ws):
        if ws.request.path == self.health:
            await ws.send("OSDSS reverse ready")
            return
        assigned = asyncio.get_running_loop().create_future()
        closed = asyncio.create_task(ws.wait_closed())
        self.idle[ws] = assigned
        self.available.set()
        try:
            await asyncio.wait((assigned, closed), return_when=asyncio.FIRST_COMPLETED)
            if not assigned.done():
                return
            reader, writer = assigned.result()
            try:
                await ws.send("open")
                if await asyncio.wait_for(ws.recv(), 8) == "ready":
                    await _pipe(ws, reader, writer)
            finally:
                writer.close()
        finally:
            self.idle.pop(ws, None)
            if not self.idle:
                self.available.clear()
            closed.cancel()
            await asyncio.gather(closed, return_exceptions=True)

    async def _local(self, reader, writer):
        try:
            async with asyncio.timeout(8):
                while not self.idle:
                    await self.available.wait()
                _, assigned = self.idle.popitem()
                if not self.idle:
                    self.available.clear()
                assigned.set_result((reader, writer))
                return  # Socket ownership passes to the WebSocket handler.
        except (OSError, TimeoutError, asyncio.CancelledError):
            writer.close()

    async def close(self):
        if self.tcp:
            self.tcp.close()
        if self.web:
            self.web.close()
            await self.web.wait_closed()
        if self.tcp:
            await self.tcp.wait_closed()


class TechnicianHost(_Background):
    def __init__(self, entry, expiry, executable):
        super().__init__()
        self.entry, self.expiry, self.executable = entry, expiry, executable
        self.relay = self.process = self.drainer = self.temp = None

    def start(self):
        try:
            return self._run(self._start(), timeout=180)
        except Exception:
            self.close()
            raise

    async def _start(self):
        self.relay = ReverseRelay(self.expiry)
        await self.relay.start()
        port = self.relay.web.sockets[0].getsockname()[1]
        self.temp = tempfile.TemporaryDirectory(prefix="osdss-tech-")
        config = Path(self.temp.name) / "config.yml"
        config.write_text("{}\n", encoding="utf-8")
        self.process = await asyncio.create_subprocess_exec(
            str(self.executable), "tunnel", "--config", str(config), "--no-autoupdate",
            "--protocol", "http2", "--url", f"http://127.0.0.1:{port}",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        async with asyncio.timeout(35):
            while line := await self.process.stdout.readline():
                match = re.search(rb"https://([a-z0-9-]+\.trycloudflare\.com)\b", line)
                if match and HOST.fullmatch(host := match[1].decode("ascii")):
                    break
            else:
                raise TunnelError("public_route_unavailable")
        self.drainer = asyncio.create_task(self._drain())
        async def reachable():
            try:
                address = await asyncio.to_thread(public_tunnel_address, host)
                async with connect("wss://" + host + self.relay.health, host=address, server_hostname=host,
                                   proxy=None, open_timeout=4, close_timeout=2) as ws:
                    return await asyncio.wait_for(ws.recv(), 4) == "OSDSS reverse ready"
            except (OSError, ValueError, WebSocketException):
                return False
        deadline = time.monotonic() + 85
        while not await reachable():
            if self.process.returncode is not None or time.monotonic() >= deadline:
                raise TunnelError("public_route_unavailable")
            await asyncio.sleep(0.6)
        self.relay.token = await asyncio.to_thread(self.entry.offer, host, self.expiry)
        try:
            await asyncio.wait_for(self.relay.available.wait(), 35)
        except TimeoutError:
            raise TunnelError("customer_unavailable") from None
        self.active = True
        self._expire_after(max(0, self.expiry-time.time()))
        return "127.0.0.1:" + str(self.relay.tcp.sockets[0].getsockname()[1])

    async def _drain(self):
        while await self.process.stdout.readline():
            pass
        self.active = False
        self.error_code = "public_route_unavailable"

    async def _stop(self):
        self.active = False
        if self._expiry and self._expiry is not asyncio.current_task():
            self._expiry.cancel()
        if self.process and self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 4)
            except TimeoutError:
                self.process.kill()
                await self.process.wait()
        if self.drainer:
            await asyncio.gather(self.drainer, return_exceptions=True)
        if self.relay:
            await self.relay.close()
        if self.temp:
            self.temp.cleanup()


class CustomerLink(_Background):
    def __init__(self, entry, *, local_port=3241):
        super().__init__()
        self.entry = entry
        self.local_port = local_port
        self.watch = None
        self.lanes = []

    def start(self):
        async def begin():
            self.active = True
            self.watch = asyncio.create_task(self._watch())
            self._expire_after(max(0, self.entry.expires-time.time()))
        self._run(begin())
        return self.entry.short

    async def _watch(self):
        previous = None
        while self.active:
            try:
                record = await asyncio.to_thread(self.entry.read)
                if record.get("host") and record.get("tag") != previous:
                    code = decode_route(self.entry.key, record)
                    await self._close_lanes()
                    self.lanes = [asyncio.create_task(self._lane(code)) for _ in range(4)]
                    previous = record["tag"]
            except TunnelError as exc:
                if exc.code in ("code_expired", "invalid_code"):
                    self.error_code = exc.code
                    self.active = False
                    await self._close_lanes()
                    return
            await asyncio.sleep(4 if previous else 1.5)

    async def _lane(self, code):
        while self.active and time.time() < code.expires:
            try:
                address = await asyncio.to_thread(public_tunnel_address, code.hostname)
                async with connect("wss://"+code.hostname+"/customer", proxy=None,
                                   host=address, server_hostname=code.hostname,
                                   additional_headers={"Authorization": "Bearer "+code.token},
                                   max_size=CHUNK, max_queue=4, compression=None,
                                   open_timeout=6, close_timeout=2) as ws:
                    if await ws.recv() != "open":
                        return
                    reader, writer = await asyncio.wait_for(asyncio.open_connection("127.0.0.1", self.local_port), 5)
                    try:
                        await ws.send("ready")
                        await _pipe(ws, reader, writer)
                    finally:
                        writer.close()
            except (OSError, ValueError, WebSocketException):
                await asyncio.sleep(1.5)

    async def _close_lanes(self):
        for task in self.lanes:
            task.cancel()
        await asyncio.gather(*self.lanes, return_exceptions=True)
        self.lanes.clear()

    async def _stop(self):
        self.active = False
        for task in (self.watch, self._expiry):
            if task and task is not asyncio.current_task():
                task.cancel()
        if self.watch and self.watch is not asyncio.current_task():
            await asyncio.gather(self.watch, return_exceptions=True)
        await self._close_lanes()
