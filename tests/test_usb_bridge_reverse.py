import asyncio
import time
import unittest
from unittest.mock import patch

try:
    from websockets.asyncio.client import connect
    from websockets.exceptions import InvalidStatus
    from drone_service.usb_bridge_reverse import ReverseRelay, public_tunnel_address
except ImportError:
    connect = None


@unittest.skipUnless(connect, "Install the USB Bridge dependencies")
class ReverseRelayTests(unittest.IsolatedAsyncioTestCase):
    async def test_authenticated_lane_pairs_one_stream_and_forwards_bytes(self):
        relay = ReverseRelay(time.time() + 60)
        await relay.start()
        self.addAsyncCleanup(relay.close)
        relay.token = "fixture"
        uri = "ws://127.0.0.1:" + str(relay.web.sockets[0].getsockname()[1])
        async with connect(uri + relay.health, proxy=None) as health:
            self.assertEqual(await health.recv(), "OSDSS reverse ready")
        with self.assertRaises(InvalidStatus) as rejected:
            async with connect(uri + "/customer", proxy=None):
                self.fail("Unauthorized lane accepted")
        self.assertEqual(rejected.exception.response.status_code, 401)
        async with connect(uri + "/customer", proxy=None, additional_headers={"Authorization": "Bearer fixture"}) as ws:
            reader, writer = await asyncio.open_connection("127.0.0.1", relay.tcp.sockets[0].getsockname()[1])
            try:
                async with asyncio.timeout(3):
                    self.assertEqual(await ws.recv(), "open")
                    await ws.send("ready")
                    writer.write(b"request")
                    await writer.drain()
                    self.assertEqual(await ws.recv(), b"request")
                    await ws.send(b"reply")
                    self.assertEqual(await reader.readexactly(5), b"reply")
            finally:
                writer.close()
                await writer.wait_closed()

    def test_lan_dns_answer_is_never_used_as_a_tunnel_address(self):
        import io
        from unittest.mock import Mock
        host = "test-fixture.trycloudflare.com"
        opener = Mock()
        opener.open.return_value = io.BytesIO(
            b'{"Answer":[{"type":1,"name":"test-fixture.trycloudflare.com.","data":"192.168.1.1"}]}')
        with patch("socket.getaddrinfo", return_value=[(None,None,None,None,("192.168.1.1",443))]), \
             patch("drone_service.usb_bridge_reverse.build_opener", return_value=opener):
            with self.assertRaises(OSError):
                public_tunnel_address(host)
