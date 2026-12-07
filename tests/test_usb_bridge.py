"""USB Nexus 1.1.3 API contract and OSDSS sharing lifecycle tests.

The service fixture models pairing, ACLs and asynchronous attachment. It is not
a USB driver simulation and does not establish DJI hardware compatibility.
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from drone_service.usb_bridge import (
    DJI_VENDOR_ID, UsbBridgeClient, UsbBridgeError, find_nexus_executable,
    validate_peer_address,
)


CUSTOMER = "a" * 64
TECHNICIAN = "b" * 64
UNRELATED = "c" * 64
DRONE = "2ca3:0020:drone-fixture"


class NexusContractService:
    """Minimal stateful service using upstream api.rs request/response shapes."""

    def __init__(self):
        self.paired = False
        self.shared = False
        self.allowed = []
        self.attached = False
        self.state = "connecting"
        self.version = "1.1.3"
        self.reboot = False
        self.issues = []
        self.requests = []
        self.timeout_after_share = False
        self.ignore_acl = False
        self.fail_stop = False

    def runner(self, side):
        def run(args, **kwargs):
            if args[1:4] != ["--lang", "en", "api"]:
                raise AssertionError("The upstream raw API command must be used")
            if kwargs["shell"] is not False or kwargs["stdin"] != subprocess.DEVNULL:
                raise AssertionError("No shell or inherited input is allowed")
            request = json.loads(args[4])
            self.requests.append((side, request))
            data = self.handle(side, request)
            if self.timeout_after_share and request.get("shared") is True:
                self.timeout_after_share = False
                raise subprocess.TimeoutExpired(args, kwargs["timeout"])
            if isinstance(data, UsbBridgeError):
                return subprocess.CompletedProcess(args, 1, "", f"{data.code}: {data.message}")
            return subprocess.CompletedProcess(args, 0, json.dumps(data), "")
        return run

    def local(self):
        return [{"id": DRONE, "busid": "1-2", "vendor_id": DJI_VENDOR_ID,
                 "product_id": 0x20, "present": True, "product": "DJI USB fixture",
                 "shared": self.shared, "by_port": False, "used_by_fingerprint": None,
                 "access": {"mode": "open" if self.ignore_acl else "selected", "allowed": self.allowed}},
                {"id": "0781:1234:private-disk", "vendor_id": 0x0781, "present": True, "shared": True}]

    def handle(self, side, r):
        cmd = r["cmd"]
        if cmd == "status":
            return {"name": side, "hostname": side, "version": self.version,
                    "fingerprint": CUSTOMER if side == "customer" else TECHNICIAN,
                    "roles": {"server": side == "customer", "client": side == "technician"},
                    "reboot_required": self.reboot, "setup_issues": self.issues,
                    "listen": "0.0.0.0:3241", "addresses": ["127.0.0.1"],
                    "pair_requests": [] if self.paired else [{"id": 7, "code": "123456", "fingerprint": TECHNICIAN}]}
        if cmd == "peers":
            return {"servers": [{"fingerprint": CUSTOMER, "name": "Customer"}] if self.paired else [],
                    "clients": [{"fingerprint": TECHNICIAN, "name": "Technician"}] if self.paired else []}
        if cmd == "request_pairing":
            return {"id": 7, "code": "123456", "server_name": "Customer", "state": "waiting", "remaining_secs": 120}
        if cmd == "answer_pair_request":
            self.paired = r["answer"] == "accept"
            return None
        if cmd == "pairing_progress":
            return {"id": 7, "code": "123456", "server_name": "Customer", "state": "accepted" if self.paired else "waiting",
                    "peer": {"fingerprint": CUSTOMER, "name": "Customer"}} if self.paired else {"id": 7, "state": "waiting"}
        if cmd == "cancel_pairing":
            return None
        if cmd == "local_devices":
            return self.local()
        if cmd == "set_shared":
            if not r["shared"] and self.fail_stop:
                return UsbBridgeError("permission_denied", "test revocation failure")
            if r["device"] != DRONE:
                raise AssertionError("Must not change an unrelated USB device")
            if self.shared and r["shared"]:
                # USB Nexus backend::SharedExport::share_with returns false
                # without updating the ACL when the share already exists.
                return None
            self.shared, self.allowed = r["shared"], r.get("allowed", [])
            return None
        if cmd == "set_device_access":
            assert self.shared and r["device"] == DRONE and r["mode"] == "selected"
            self.allowed = r["allowed"]
            return None
        if cmd == "remote_devices":
            if not self.paired:
                return UsbBridgeError("not_trusted", "not paired")
            return [{"id": DRONE, "vendor_id": DJI_VENDOR_ID, "product_id": 0x20, "present": True,
                     "allowed": self.shared and TECHNICIAN in self.allowed, "attached_here": self.attached}]
        if cmd == "attach":
            if not self.paired or not self.shared or TECHNICIAN not in self.allowed:
                return UsbBridgeError("access_denied", "no customer grant")
            self.attached = True
            return None
        if cmd == "attachments":
            rows = [{"server": CUSTOMER, "device": DRONE, "vendor_id": DJI_VENDOR_ID,
                     "product_id": 0x20, "state": self.state}]
            return rows if self.attached else []
        if cmd == "detach":
            self.attached = False
            return None
        if cmd == "discover":
            return []
        raise AssertionError(f"Unexpected upstream request: {cmd}")


class UsbBridgeContractTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.executable = Path(self.directory.name) / "usbnexus.exe"
        self.executable.touch()
        self.service = NexusContractService()
        self.customer = UsbBridgeClient(self.executable, runner=self.service.runner("customer"))
        self.technician = UsbBridgeClient(self.executable, runner=self.service.runner("technician"))

    def assert_code(self, code, fn, *args):
        with self.assertRaises(UsbBridgeError) as caught:
            fn(*args)
        self.assertEqual(code, caught.exception.code)
        return caught.exception

    def pair(self):
        request = self.technician.request_pairing("127.0.0.1:45678")
        self.assertEqual(request["code"], self.customer.status()["pair_requests"][0]["code"])
        self.customer.answer_pair_request(request["id"], True)
        self.assertEqual("accepted", self.technician.pairing_progress(request["id"])["state"])

    def test_pair_share_attach_observe_and_cleanup(self):
        self.assertEqual([DRONE, "0781:1234:private-disk"], [item["id"] for item in self.customer.local_devices()])
        self.assertFalse(self.service.shared)
        self.pair()
        self.assert_code("access_denied", self.technician.attach, CUSTOMER, DRONE)
        shared = self.customer.share_device(DRONE, TECHNICIAN)
        self.assertEqual({"mode": "selected", "allowed": [TECHNICIAN]}, shared["access"])
        attachment = self.technician.attach(CUSTOMER, DRONE)
        self.assertEqual("connecting", attachment["state"], "accepted attach must not be reported as connected")
        self.service.state = "attached"
        self.assertEqual("attached", self.technician.attachments()[0]["state"])
        self.assertEqual([], self.technician.close())
        self.assertFalse(self.service.attached)
        self.assertEqual([], self.customer.close())
        self.assertFalse(self.service.shared)

    def test_non_dji_usb_is_listed_shared_and_attached_with_explicit_approval(self):
        with patch(__name__ + ".DJI_VENDOR_ID", 0x0403):
            self.assertEqual(0x0403, self.customer.local_devices()[0]["vendor_id"])
            self.pair()
            self.customer.share_device(DRONE, TECHNICIAN)
            self.assertEqual(0x0403, self.technician.remote_devices(CUSTOMER)[0]["vendor_id"])
            self.technician.attach(CUSTOMER, DRONE)
            self.assertEqual(0x0403, self.technician.attachments()[0]["vendor_id"])
            self.assertEqual([], self.technician.close())
            self.assertEqual([], self.customer.close())

    def test_unpaired_and_unowned_existing_share_refused(self):
        self.assert_code("not_trusted", self.customer.share_device, DRONE, TECHNICIAN)
        self.pair()
        self.assert_code("already_shared", self.customer.share_device, "0781:1234:private-disk", TECHNICIAN)
        self.assert_code("not_found", self.customer.stop_sharing, "0781:1234:private-disk")
        self.assertFalse(any(r["cmd"] == "set_shared" for _, r in self.service.requests))

    def test_installed_service_version_and_roles_checked_before_changes(self):
        self.service.version = "0.1.1"
        self.assert_code("unsupported_version", self.technician.request_pairing, "customer")
        self.service.version = "2.0.0"
        self.assert_code("unsupported_version", self.technician.request_pairing, "customer")
        self.service.version = "1.1.3"
        self.assert_code("role_required", self.customer.request_pairing, "customer")
        self.service.reboot = True
        self.assert_code("restart_required", self.technician.request_pairing, "customer")
        self.service.reboot = False
        self.service.issues = [{"code": "missing_driver"}]
        self.assert_code("setup_required", self.technician.request_pairing, "customer")

    def test_timeout_does_not_abandon_applied_share(self):
        self.pair()
        self.service.timeout_after_share = True
        error = self.assert_code("timeout", self.customer.share_device, DRONE, TECHNICIAN)
        self.assertNotIn(TECHNICIAN, str(error))
        self.assertTrue(self.service.shared, "The timed-out request may have changed the service")
        self.assertEqual([], self.customer.close())
        self.assertFalse(self.service.shared)

    def test_ignored_acl_is_revoked(self):
        self.pair()
        self.service.ignore_acl = True
        self.assert_code("verification_failed", self.customer.share_device, DRONE, TECHNICIAN)
        self.assertFalse(self.service.shared)

    def test_owned_share_refresh_uses_upstream_acl_command(self):
        self.pair()
        self.customer.share_device(DRONE, TECHNICIAN)
        self.service.allowed = []
        self.customer.share_device(DRONE, TECHNICIAN)
        self.assertEqual([TECHNICIAN], self.service.allowed)
        self.assertTrue(any(r["cmd"] == "set_device_access" for _, r in self.service.requests))

    def test_cleanup_failure_remains_actionable_and_retryable(self):
        self.pair()
        self.customer.share_device(DRONE, TECHNICIAN)
        self.service.fail_stop = True
        self.assertEqual(["permission_denied"], [e.code for e in self.customer.close()])
        self.assertTrue(self.service.shared)
        self.service.fail_stop = False
        self.assertEqual([], self.customer.close())
        self.assertFalse(self.service.shared)

    def test_close_does_not_revoke_shares_owned_by_other_apps(self):
        self.service.shared = True
        self.service.allowed = [UNRELATED]
        self.assertEqual([], self.customer.close())
        self.assertTrue(self.service.shared)
        self.assertEqual([UNRELATED], self.service.allowed)

    def test_existing_shares_and_attachments_not_silently_adopted(self):
        self.pair()
        self.service.shared = True
        self.service.allowed = [TECHNICIAN]
        self.assert_code("already_shared", self.customer.share_device, DRONE, TECHNICIAN)
        self.service.attached = True
        self.assert_code("already_attached", self.technician.attach, CUSTOMER, DRONE)
        self.assertEqual([], self.customer.close())
        self.assertEqual([], self.technician.close())
        self.assertTrue(self.service.shared)
        self.assertTrue(self.service.attached)

    def test_readiness_is_read_only(self):
        self.assertTrue(self.customer.readiness("server")["roles"]["server"])
        self.assertEqual([("customer", {"cmd": "status"})], self.service.requests)
        self.assert_code("invalid", self.customer.readiness, "both")

    def test_cli_response_errors_and_missing_executable(self):
        client = UsbBridgeClient(Path(self.directory.name) / "absent.exe")
        self.assert_code("setup_required", client.status)
        bad = UsbBridgeClient(self.executable, runner=lambda *a, **kw: subprocess.CompletedProcess(a, 0, "not JSON", ""))
        self.assert_code("protocol", bad.status)
        malformed = UsbBridgeClient(self.executable, runner=lambda *a, **kw: subprocess.CompletedProcess(a, 0, "[]", ""))
        self.assert_code("protocol", malformed.status)
        failing = UsbBridgeClient(self.executable, runner=lambda *a, **kw: subprocess.CompletedProcess(a, 1, "", "unreachable: private host details"))
        error = self.assert_code("unreachable", failing.status)
        self.assertNotIn("private host", str(error))

    def test_invalid_identifiers_never_enter_subprocess(self):
        self.assert_code("invalid", self.customer.share_device, DRONE, "short-fingerprint")
        self.assert_code("invalid", self.customer.answer_pair_request, True, True)
        self.assert_code("invalid", self.customer.cancel_pairing, -1)
        self.assertEqual([], self.service.requests)

    def test_missing_configured_binary_does_not_fall_back_to_path(self):
        with patch.dict("os.environ", {"OSDSS_USBNEXUS_EXE": str(Path(self.directory.name) / "gone.exe")}):
            self.assertIsNone(find_nexus_executable())


class AddressTests(unittest.TestCase):
    def test_valid_addresses_include_dynamic_loopback_tunnel(self):
        for address in ("customer-pc", "192.168.1.5", "127.0.0.1:45001", "customer.example:3241",
                        "[::1]:45002", "::1"):
            self.assertEqual(address, validate_peer_address(address))

    def test_urls_commands_and_invalid_ports_rejected(self):
        for address in ("https://host", "x;start calc", "host:0", "host:65536", "host:",
                        "a@host", "host/path", "-option", "a..b", "[not-ip]:3241", "host\ncmd"):
            with self.subTest(address=address), self.assertRaises(UsbBridgeError):
                validate_peer_address(address)


class SubprocessBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.script = Path(self.directory.name) / "fixture_cli.py"

    def runner(self, args, **kwargs):
        # A real local subprocess exercises encoding, exit handling and
        # timeout/reaping. Only the test substitutes its fixture for Nexus.
        return subprocess.run([sys.executable, str(self.script), *args[1:]], **kwargs)

    def test_real_process_api_argument_and_unicode_response(self):
        self.script.write_text(
            "import json,sys\n"
            "assert sys.argv[1:4] == ['--lang','en','api']\n"
            "assert json.loads(sys.argv[4]) == {'cmd':'status'}\n"
            "print(json.dumps({'name':'İstanbul 服务','version':'1.1.3'}))\n", encoding="utf-8")
        client = UsbBridgeClient(Path(sys.executable), runner=self.runner)
        self.assertEqual("İstanbul 服务", client.status()["name"])

    def test_real_stalled_child_is_reaped_at_deadline(self):
        self.script.write_text("import time\ntime.sleep(10)\n", encoding="utf-8")
        client = UsbBridgeClient(Path(sys.executable), timeout=0.15, runner=self.runner)
        with self.assertRaises(UsbBridgeError) as caught:
            client.status()
        self.assertEqual("timeout", caught.exception.code)


if __name__ == "__main__":
    unittest.main()
