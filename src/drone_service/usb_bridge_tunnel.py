"""Explicit, temporary internet transport for the USB Nexus TLS endpoint.

Only a selected local service is forwarded. USB Nexus still owns authentication,
pair approval and device ACLs; this module never implements USB commands. No
tunnel starts on import. Connection codes are credentials and must not be logged.
"""
from __future__ import annotations

import asyncio
import base64
from dataclasses import dataclass
import hmac
import json
from pathlib import Path
import re
import secrets
import subprocess
import tempfile
import threading
import time

HOST = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.trycloudflare\.com\Z")
TOKEN = re.compile(r"[A-Za-z0-9_-]{43}\Z")
LIFETIME = 3600
CHUNK = 65536


class TunnelError(RuntimeError):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True, repr=False)
class ConnectionCode:
    hostname: str
    token: str
    expires: int

    def encode(self) -> str:
        raw = json.dumps({"v": 1, "host": self.hostname, "token": self.token,
                          "expires": self.expires}, separators=(",", ":")).encode()
        return "OSDSS1." + base64.urlsafe_b64encode(raw).decode().rstrip("=")

    @classmethod
    def parse(cls, code: str, *, now: float | None = None) -> ConnectionCode:
        now = time.time() if now is None else now
        try:
            if not isinstance(code, str) or not code.startswith("OSDSS1.") or len(code) > 1024:
                raise ValueError()
            encoded = code.strip()[7:]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", encoded):
                raise ValueError()
            value = json.loads(base64.b64decode(encoded + "=" * (-len(encoded) % 4),
                                              altchars=b"-_", validate=True))
            if set(value) != {"v", "host", "token", "expires"} or type(value["v"]) is not int or value["v"] != 1:
                raise ValueError()
            if not isinstance(value["host"], str) or not HOST.fullmatch(value["host"]):
                raise ValueError()
            if not isinstance(value["token"], str) or not TOKEN.fullmatch(value["token"]):
                raise ValueError()
            if type(value["expires"]) is not int or value["expires"] > now + LIFETIME + 120:
                raise ValueError()
            if value["expires"] <= now:
                raise TunnelError("code_expired")
            return cls(value["host"], value["token"], value["expires"])
        except TunnelError:
            raise
        except (ValueError, TypeError, KeyError, UnicodeError):
            raise TunnelError("invalid_code") from None


async def _pipe(websocket, reader, writer):
    """Bounded binary frames with backpressure; close both halves on any EOF."""
    async def to_ws():
        while data := await reader.read(CHUNK):
            await websocket.send(data)

    async def to_tcp():
        async for data in websocket:
            if not isinstance(data, bytes):
                raise TunnelError("binary_required")
            writer.write(data)
            await writer.drain()

    tasks = [asyncio.create_task(to_ws()), asyncio.create_task(to_tcp())]
    try:
        done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in done:
            task.result()
    finally:
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        writer.close()
        try:
            await writer.wait_closed()
        except OSError:
            pass
        await websocket.close()


class _BridgeServer:
    def __init__(self, token, expires, *, target_port=3241):
        self.token, self.expires = token, expires
        self.target_port = target_port
        self.server = None
        self.port = None
        self.connections = set()

    async def start(self):
        from websockets.asyncio.server import serve

        def authenticate(connection, request):
            if request.path != "/bridge" or time.time() >= self.expires:
                return connection.respond(404, "Unavailable\n")
            try:
                auth = request.headers.get("Authorization", "")
            except Exception:
                return connection.respond(401, "Unauthorized\n")
            if not hmac.compare_digest(auth, "Bearer " + self.token):
                return connection.respond(401, "Unauthorized\n")
            if len(self.connections) >= 8:
                return connection.respond(429, "Busy\n")

        self.server = await serve(self.handle, "127.0.0.1", 0,
                                  process_request=authenticate, max_size=CHUNK,
                                  max_queue=4, compression=None, ping_interval=20,
                                  ping_timeout=20, close_timeout=3)
        self.port = self.server.sockets[0].getsockname()[1]
        return self.port

    async def handle(self, websocket):
        self.connections.add(websocket)
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection("127.0.0.1", self.target_port), 10)
            await _pipe(websocket, reader, writer)
        except Exception:
            await websocket.close(code=1011, reason="USB service unavailable")
        finally:
            self.connections.discard(websocket)

    async def close(self):
        if self.server:
            self.server.close()
            await self.server.wait_closed()
            self.server = None


class _LocalForwarder:
    def __init__(self, code, *, test_uri=None):
        self.code = code
        # Tests may use plaintext loopback; user-supplied codes cannot set a URI.
        if test_uri and not re.fullmatch(r"ws://127\.0\.0\.1:[0-9]+/bridge", test_uri):
            raise ValueError("Test URI must be loopback")
        self.uri = test_uri or f"wss://{code.hostname}/bridge"
        self.server = None
        self.tasks = set()
        self.error_code = None
        self._closing = False

    async def start(self):
        self._closing = False
        self.server = await asyncio.start_server(self.handle, "127.0.0.1", 0)
        return "127.0.0.1:" + str(self.server.sockets[0].getsockname()[1])

    async def handle(self, reader, writer):
        from websockets.asyncio.client import connect
        task = asyncio.current_task()
        self.tasks.add(task)
        try:
            if self._closing:
                return
            if time.time() >= self.code.expires:
                raise TunnelError("code_expired")
            async with connect(self.uri, additional_headers={"Authorization": "Bearer " + self.code.token},
                               proxy=None, max_size=CHUNK, max_queue=4, compression=None,
                               ping_interval=20, ping_timeout=20, open_timeout=20, close_timeout=3) as websocket:
                await _pipe(websocket, reader, writer)
        except asyncio.CancelledError:
            raise
        except Exception:
            self.error_code = "connection_lost"
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except OSError:
                pass
            self.tasks.discard(task)

    async def close(self):
        self._closing = True
        server, self.server = self.server, None
        if server:
            server.close()
        tasks = list(self.tasks)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        # Python 3.13 also waits for active clients here. Their handlers must
        # close their streams first; queued handlers reject work while closing.
        if server:
            await server.wait_closed()


class _Background:
    def __init__(self):
        self.loop = None
        self.thread = None
        self.error_code = None
        self.active = False
        self._expiry = None

    def _run(self, coroutine, timeout=60):
        if self.thread is None:
            ready = threading.Event()
            def run():
                self.loop = asyncio.new_event_loop()
                asyncio.set_event_loop(self.loop)
                ready.set()
                self.loop.run_forever()
                tasks = asyncio.all_tasks(self.loop)
                for task in tasks:
                    task.cancel()
                if tasks:
                    self.loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
                self.loop.close()
            self.thread = threading.Thread(target=run, daemon=True, name="osdss-usb-tunnel")
            self.thread.start()
            ready.wait(5)
        return asyncio.run_coroutine_threadsafe(coroutine, self.loop).result(timeout)

    def _expire_after(self, seconds):
        async def expire():
            await asyncio.sleep(max(0, seconds))
            self.error_code = "code_expired"
            await self._stop()
        self._expiry = asyncio.create_task(expire())

    def close(self):
        if self.loop is not None and self.thread is not None:
            try:
                self._run(self._stop(), timeout=15)
            finally:
                self.loop.call_soon_threadsafe(self.loop.stop)
                self.thread.join(timeout=5)
                self.thread = None
                self.loop = None
        self.active = False


class CustomerTunnel(_Background):
    def __init__(self, cloudflared: Path):
        super().__init__()
        self.executable = Path(cloudflared).resolve()
        self.bridge = None
        self.process = None
        self._drainer = None
        self._temp = None

    def start(self):
        if not self.executable.is_file():
            raise TunnelError("runtime_missing")
        if self.active:
            raise TunnelError("already_active")
        try:
            return self._run(self._start(), timeout=90)
        except Exception as error:
            self.close()
            if isinstance(error, TunnelError):
                raise
            raise TunnelError("tunnel_failed") from None

    async def _start(self):
        token = secrets.token_urlsafe(32)
        expires = int(time.time()) + LIFETIME
        self.bridge = _BridgeServer(token, expires)
        port = await self.bridge.start()
        self._temp = tempfile.TemporaryDirectory(prefix="osdss-bridge-")
        config = Path(self._temp.name) / "config.yml"
        config.write_text("{}\n", encoding="utf-8")
        self.process = await asyncio.create_subprocess_exec(
            str(self.executable), "tunnel", "--config", str(config), "--no-autoupdate",
            "--protocol", "http2", "--url", f"http://127.0.0.1:{port}",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        deadline = time.monotonic() + 45
        while time.monotonic() < deadline:
            line = await asyncio.wait_for(self.process.stdout.readline(), max(.1, deadline-time.monotonic()))
            if not line:
                raise TunnelError("tunnel_failed")
            match = re.search(rb"https://([a-z0-9]+(?:-[a-z0-9]+)*\.trycloudflare\.com)\b", line)
            if match:
                hostname = match.group(1).decode("ascii")
                from .usb_bridge_codes import publish
                short, self.bridge.token = await asyncio.to_thread(publish, hostname, expires)
                self.active = True
                self._expire_after(max(0, expires - time.time()))
                self._drainer = asyncio.create_task(self._drain())
                return short
        raise TunnelError("tunnel_failed")

    async def _drain(self):
        while await self.process.stdout.readline():
            pass  # Do not retain URLs, codes, tokens or external process output.
        if self.active:
            self.error_code = "connection_lost"
            self.active = False
            await self.bridge.close()

    async def _stop(self):
        self.active = False
        if self._expiry and self._expiry is not asyncio.current_task():
            self._expiry.cancel()
        if self.process and self.process.returncode is None:
            self.process.terminate()
            try:
                await asyncio.wait_for(self.process.wait(), 5)
            except asyncio.TimeoutError:
                self.process.kill()
                await self.process.wait()
        if self._drainer:
            await asyncio.gather(self._drainer, return_exceptions=True)
        if self.bridge:
            await self.bridge.close()
        if self._temp:
            self._temp.cleanup()
            self._temp = None


class TechnicianTunnel(_Background):
    def __init__(self):
        super().__init__()
        self.forwarder = None
        self.host = None

    def start(self, text):
        from .usb_bridge_codes import Rendezvous, decode_route
        value = text.strip() if isinstance(text, str) else ""
        if self.active:
            raise TunnelError("already_active")
        if len(value) == 8:
            entry = Rendezvous(value)
            record = entry.read()
            if record.get("mode") == "reverse":
                from .usb_bridge_reverse import TechnicianHost
                from .usb_bridge_runtime import runtime_file
                expiry = record.get("expires")
                if type(expiry) is not int or not time.time() < expiry <= time.time() + LIFETIME + 120:
                    raise TunnelError("code_expired")
                self.host = TechnicianHost(entry, expiry, runtime_file("cloudflared"))
                endpoint = self.host.start()
                self.active = True
                return endpoint
            code = decode_route(entry.key, record)
        else:
            code = ConnectionCode.parse(value)
        async def start():
            self.forwarder = _LocalForwarder(code)
            endpoint = await self.forwarder.start()
            self.active = True
            self._expire_after(code.expires - time.time())
            return endpoint
        try:
            return self._run(start())
        except Exception:
            self.close()
            raise TunnelError("tunnel_failed") from None

    def close(self):
        if self.host:
            self.host.close()
            self.host = None
        super().close()

    async def _stop(self):
        self.active = False
        if self._expiry and self._expiry is not asyncio.current_task():
            self._expiry.cancel()
        if self.forwarder:
            await self.forwarder.close()
