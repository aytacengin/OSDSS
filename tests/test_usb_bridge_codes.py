import time
import unittest

from drone_service.usb_bridge_codes import publish, resolve
from drone_service.usb_bridge_tunnel import TunnelError


class ShortCodes(unittest.TestCase):
    def test_both_ends_agree_without_exposing_the_code_or_token_to_the_directory(self):
        stored = {}
        def directory(q):
            if q["action"] == "publish":
                stored.update(q)
                return {"ok": True}
            self.assertEqual(q, {"action": "resolve", "lookup": stored["lookup"]})
            return stored
        short, token = publish("test-board.trycloudflare.com", int(time.time()) + 120, post=directory)
        self.assertRegex(short, r"^[2-9A-HJ-NP-Z]{8}$")
        self.assertNotIn(short, stored.values())
        self.assertNotIn(token, stored.values())
        self.assertEqual(resolve(short.lower(), post=directory).token, token)
        stored["host"] = "another-board.trycloudflare.com"
        with self.assertRaises(TunnelError):
            resolve(short, post=directory)

    def test_expiry_and_collision(self):
        attempts = []
        def directory(q):
            attempts.append(q)
            return {"ok": True} if len(attempts) == 2 else {"collision": True}
        short, _ = publish("test-board.trycloudflare.com", int(time.time()) - 10, post=directory)
        self.assertNotEqual(attempts[0]["lookup"], attempts[1]["lookup"])
        with self.assertRaises(TunnelError) as caught:
            resolve(short, post=lambda q: attempts[-1])
        self.assertEqual(caught.exception.code, "code_expired")
