"""Real loopback TCP/WebSocket contract tests; no cloud account, USB or drone."""
from __future__ import annotations

import asyncio
import base64
import json
import logging
import secrets
import socket
import time
import unittest

from drone_service.usb_bridge_tunnel import (
    CHUNK, LIFETIME, ConnectionCode, TechnicianTunnel, TunnelError,
    _BridgeServer, _LocalForwarder,
)

try:
    from websockets.asyncio.client import connect
    from websockets.exceptions import ConnectionClosed, InvalidStatus
    HAVE_WEBSOCKETS = True
except ImportError:
    HAVE_WEBSOCKETS = False


class ConnectionCodeTests(unittest.TestCase):
    def setUp(self):
        self.now = time.time()
        self.value = {"v": 1, "host": "test-fixture.trycloudflare.com",
                      "token": secrets.token_urlsafe(32), "expires": int(self.now) + 300}

    def encode(self, value):
        return "OSDSS1." + base64.urlsafe_b64encode(json.dumps(value).encode()).decode().rstrip("=")

    def test_valid_code_roundtrip_without_secret_in_repr(self):
        code = ConnectionCode.parse(self.encode(self.value), now=self.now)
        self.assertEqual(ConnectionCode.parse(code.encode(), now=self.now), code)
        self.assertNotIn(self.value["token"], repr(code))
        self.assertNotIn(self.value["host"], repr(code))

    def test_rejects_arbitrary_hosts_and_malformed_values(self):
        cases = [None, [], {**self.value, "host": "127.0.0.1"},
                 {**self.value, "host": "test.trycloudflare.com.evil.example"},
                 {**self.value, "host": "https://test.trycloudflare.com"},
                 {**self.value, "token": "short"}, {**self.value, "token": "x" * 44},
                 {**self.value, "v": True}, {**self.value, "v": "1"},
                 {**self.value, "expires": True},
                 {**self.value, "expires": int(self.now) + LIFETIME + 121},
                 {**self.value, "extra": "unexpected"}]
        for value in cases:
            with self.subTest(value=value), self.assertRaises(TunnelError) as caught:
                ConnectionCode.parse(self.encode(value), now=self.now)
            self.assertEqual(caught.exception.code, "invalid_code")
        for text in (None, 123, "", "OSDSS1.!", "OSDSS1." + "x" * 2000):
            with self.subTest(text=text), self.assertRaises(TunnelError):
                ConnectionCode.parse(text, now=self.now)

    def test_expired_code_fails_before_listener_creation(self):
        expired = self.encode({**self.value, "expires": int(self.now) - 1})
        tunnel = TechnicianTunnel()
        with self.assertRaises(TunnelError) as caught:
            tunnel.start(expired)
        self.assertEqual(caught.exception.code, "code_expired")
        self.assertIsNone(tunnel.thread)
        with self.assertRaises(TunnelError):
            tunnel.start(None)


@unittest.skipUnless(HAVE_WEBSOCKETS, "Install the bridge extra for WebSocket integration tests")
class LoopbackBridgeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.echo_writers = set()
        self.echo_received = bytearray()
        self.echo_accepts = 0
        async def echo(reader, writer):
            self.echo_accepts += 1
            self.echo_writers.add(writer)
            try:
                while data := await reader.read(8192):
                    self.echo_received.extend(data)
                    writer.write(data)
                    await writer.drain()
            finally:
                writer.close()
                await writer.wait_closed()
                self.echo_writers.discard(writer)
        self.echo = await asyncio.start_server(echo, "127.0.0.1", 0)
        self.code = ConnectionCode("test-fixture.trycloudflare.com", secrets.token_urlsafe(32), int(time.time()) + 300)
        self.bridge = _BridgeServer(self.code.token, self.code.expires,
                                   target_port=self.echo.sockets[0].getsockname()[1])
        await self.bridge.start()
        self.uri = f"ws://127.0.0.1:{self.bridge.port}/bridge"
        self.forwarder = _LocalForwarder(self.code, test_uri=self.uri)
        self.endpoint = await self.forwarder.start()
        self.clients = []
        # Intentional rejection tests should not fill CI output with HTTP traces.
        self.ws_logger = logging.getLogger("websockets.server")
        self.old_level = self.ws_logger.level
        self.ws_logger.setLevel(logging.CRITICAL)

    async def asyncTearDown(self):
        for writer in self.clients:
            writer.close()
            await writer.wait_closed()
        await self.forwarder.close()
        await self.bridge.close()
        self.echo.close()
        await self.echo.wait_closed()
        for writer in list(self.echo_writers):
            writer.close()
            await writer.wait_closed()
        self.ws_logger.setLevel(self.old_level)

    async def client(self):
        host, port = self.endpoint.split(":")
        reader, writer = await asyncio.open_connection(host, int(port))
        self.clients.append(writer)
        return reader, writer

    async def test_binary_stream_roundtrip_across_many_frames(self):
        reader, writer = await self.client()
        payload = bytes(range(256)) * 2049
        writer.write(payload)
        await writer.drain()
        actual = await asyncio.wait_for(reader.readexactly(len(payload)), 10)
        self.assertEqual(actual, payload)
        self.assertEqual(bytes(self.echo_received), payload)
        self.assertIsNone(self.forwarder.error_code)

    async def test_unauthorized_handshake_never_connects_to_service(self):
        for headers in (None, {"Authorization": "Bearer " + "x" * 43}):
            with self.subTest(headers=headers), self.assertRaises(InvalidStatus) as caught:
                async with connect(self.uri, additional_headers=headers, proxy=None):
                    pass
            self.assertEqual(caught.exception.response.status_code, 401)
        self.assertEqual(self.echo_accepts, 0)

    async def test_expired_and_wrong_path_rejected_without_service_connection(self):
        for uri in (self.uri + "-invalid", self.uri):
            if uri == self.uri:
                self.bridge.expires = time.time() - 1
            with self.assertRaises(InvalidStatus) as caught:
                async with connect(uri, additional_headers={"Authorization": "Bearer " + self.code.token}, proxy=None):
                    pass
            self.assertEqual(caught.exception.response.status_code, 404)
        self.assertEqual(self.echo_accepts, 0)

    async def test_text_frames_do_not_reach_usb_byte_stream(self):
        async with connect(self.uri, additional_headers={"Authorization": "Bearer " + self.code.token}, proxy=None) as websocket:
            await websocket.send("not a USB byte stream")
            with self.assertRaises(ConnectionClosed):
                await websocket.recv()
        self.assertEqual(bytes(self.echo_received), b"")

    async def test_oversize_frame_closes_connection(self):
        async with connect(self.uri, additional_headers={"Authorization": "Bearer " + self.code.token}, proxy=None) as websocket:
            await websocket.send(b"x" * (CHUNK + 1))
            with self.assertRaises(ConnectionClosed):
                await websocket.recv()
        self.assertEqual(bytes(self.echo_received), b"")

    async def test_stopping_forwarder_closes_live_stream_and_listener(self):
        reader, writer = await self.client()
        writer.write(b"before stop")
        await writer.drain()
        self.assertEqual(await asyncio.wait_for(reader.readexactly(11), 5), b"before stop")
        await asyncio.wait_for(self.forwarder.close(), 5)
        self.assertEqual(await asyncio.wait_for(reader.read(), 5), b"")
        self.assertFalse(self.forwarder.tasks)
        host, port = self.endpoint.split(":")
        with self.assertRaises(OSError):
            await asyncio.open_connection(host, int(port))

    async def test_missing_target_service_produces_bounded_eof(self):
        self.echo.close()
        await self.echo.wait_closed()
        reader, writer = await self.client()
        writer.write(b"fixture only")
        await writer.drain()
        self.assertEqual(await asyncio.wait_for(reader.read(), 5), b"")
        self.assertEqual(self.forwarder.error_code, "connection_lost")

    def test_test_uri_cannot_override_to_nonloopback(self):
        with self.assertRaises(ValueError):
            _LocalForwarder(self.code, test_uri="ws://192.0.2.1:1234/bridge")


@unittest.skipUnless(HAVE_WEBSOCKETS, "Install the bridge extra for lifecycle tests")
class TechnicianLifecycleTests(unittest.TestCase):
    def test_listener_lifecycle_and_idempotent_close(self):
        tunnel = TechnicianTunnel()
        code = ConnectionCode("test-fixture.trycloudflare.com", secrets.token_urlsafe(32), int(time.time()) + 30)
        endpoint = tunnel.start(code.encode())
        self.assertTrue(tunnel.active)
        thread = tunnel.thread
        host, port = endpoint.split(":")
        tunnel.close()
        tunnel.close()
        self.assertFalse(thread.is_alive())
        self.assertFalse(tunnel.active)
        with self.assertRaises(OSError):
            socket.create_connection((host, int(port)), timeout=.5)


if __name__ == "__main__":
    unittest.main()
