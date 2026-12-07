"""Offline source-flow regression tests; never open a device or network socket."""

from contextlib import ExitStack
import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from drone_service.camera_service.protocol import build_packet, parse_packet
from drone_service.firmware_profiles import firmware_profile_for
from drone_service.firmware_service import FirmwareFlasher, inspect_firmware_package


class Clock:
    def __init__(self):
        self.now = 100.0

    def monotonic(self):
        self.now += 0.01
        return self.now

    def sleep(self, seconds):
        self.now += seconds


class Aircraft:
    """Normal firmware responder with deterministic faults and synthetic data."""

    def __init__(self, *, install=True, reject=None, version="01.02.03.04",
                 wrong_reply=False, partial=False):
        self.pending = bytearray()
        self.writes = []
        self.frames = []
        self.modules = {}
        self.current_name = None
        self.install = install
        self.reject = reject
        self.version = version
        self.wrong_reply = wrong_reply
        self.partial = partial
        self.drains = 0

    def reset_input_buffer(self):
        self.drains += 1
        self.pending.clear()

    def read(self, size):
        result = bytes(self.pending[:size])
        del self.pending[:size]
        return result

    def reply(self, request, payload, *, cmd=None, wrong=False):
        return build_packet(
            sender=request["receiver"], receiver=request["sender"],
            sender_index=request["receiver_index"], receiver_index=request["sender_index"],
            cmd_set=0, cmd_id=request["cmd_id"] if cmd is None else cmd,
            flags=0x80, seq=(request["seq"] + int(wrong)) & 0xFFFF, payload=payload)

    def write(self, data):
        self.writes.append(bytes(data))
        if self.partial:
            return len(data) - 1
        remaining = data
        while remaining:
            length = remaining[1] | ((remaining[2] & 3) << 8)
            frame = parse_packet(remaining[:length])
            remaining = remaining[length:]
            self.frames.append(frame)
            cmd, payload = frame["cmd_id"], frame["payload"]
            if cmd == 0x2A and payload:
                if payload[0] == 1:
                    self.current_name = payload[6:6 + payload[5] - 1].decode("utf-8")
                    self.modules[self.current_name] = bytearray()
                elif payload[0] in (2, 4):
                    self.modules[self.current_name].extend(payload[5:])
            if not frame["flags"] & 0x40 or cmd == 0x0B:
                continue
            response = b"\x00"
            if cmd in (0x08, 0x84):
                response += struct.pack("<H", 128)
            if cmd == 0x01:
                response = b"\x00" * 22 + bytes(int(p) for p in self.version.split("."))[::-1]
            if self.reject and self.reject(frame):
                response = b"\x7f"
            self.pending.extend(self.reply(frame, response, wrong=self.wrong_reply))
            if cmd in (0x0A, 0x85) and self.install:
                self.pending.extend(self.reply(frame, b"\x03\x64", cmd=0x42))
                self.pending.extend(self.reply(frame, b"\x04\x01", cmd=0x42))
        return len(data)


class FirmwareServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.clock = Clock()
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch("drone_service.firmware_service.time", self.clock))
        self.stack.enter_context(patch("drone_service.camera_service.transport.time", self.clock))

    def package(self, model="WA140", *, entries=None, name="package.zip", metadata=True):
        entries = entries or [(f"{model.lower()}_0400.fw.sig", b"synthetic" * 40)]
        path = self.root / name
        with zipfile.ZipFile(path, "w") as archive:
            if metadata:
                nodes = "".join(f'<module id="{FirmwareFlasher._module_id_from_name(n)}">{n}</module>'
                                for n, _ in entries if not n.endswith(".cfg.sig"))
                archive.writestr("manifest.xml", f'<firmware model="{model}">{nodes}</firmware>')
            for filename, data in entries:
                archive.writestr(filename, data)
        return path

    def client(self, aircraft=None, model="WA140", **kwargs):
        return FirmwareFlasher(aircraft or Aircraft(), model, install_timeout=0.5,
                               reconnect_timeout=0.5, version_timeout=0.3, **kwargs)

    def test_exact_update_profiles_not_generic_support(self):
        self.assertEqual("legacy-air2", firmware_profile_for("WM231")["protocol"])
        self.assertEqual("legacy-air2", firmware_profile_for("WM232")["protocol"])
        for code, wire, route in (("WM163", 1, "legacy-mini"), ("WM1615", 1, "legacy-mini"),
                                  ("WM2605", 0x4f, "modern")):
            profile = firmware_profile_for(code)
            self.assertEqual((profile["receiver_wire"], profile["protocol"]), (wire, route))
            self.assertTrue(profile["include_cfg_sig"] and profile["strict_cfg_checksum"])
        for code in ("WM231", "WM232", "WM162", "WA140"):
            self.assertFalse(firmware_profile_for(code)["hardware_verified"])
        with self.assertRaises(ValueError):
            firmware_profile_for("DJI Mini 4 Pro")
        for code in ("WM260", "WM261"):
            self.assertEqual(firmware_profile_for(code)["receiver_wire"], 0x4f)
            self.assertEqual(firmware_profile_for(code)["protocol"], "modern")
        self.assertTrue(firmware_profile_for("WM1605")["include_cfg_sig"])
        with self.assertRaises(ValueError):
            firmware_profile_for("WM2609")
        with self.assertRaises(TypeError):
            firmware_profile_for("WM162")["strict_cfg_checksum"] = False

    def test_package_model_and_signature_claims_are_separate(self):
        path = self.package()
        aircraft = Aircraft()
        result = self.client(aircraft).flash([path], dry_run=True)
        self.assertEqual("planned", result["status"])
        self.assertEqual("package_metadata", result["model_bindings"][0]["model_binding"])
        self.assertFalse(result["certificate_verified"])
        self.assertFalse(result["installation_completed"])
        self.assertEqual([], aircraft.writes)
        self.assertEqual(0, aircraft.drains)
        self.assertTrue(inspect_firmware_package(path)["certificate_present"])

    def test_conflicting_or_mixed_models_reject_before_io(self):
        for model in ("WM162", "WA140 WM162"):
            with self.subTest(model=model):
                aircraft = Aircraft()
                with self.assertRaisesRegex(ValueError, "mixed model"):
                    self.client(aircraft).flash([self.package(model)])
                self.assertEqual([], aircraft.writes)
        path = self.package(entries=[("wa140_0400.fw.sig", b"a"), ("wm162_0802.fw.sig", b"b")])
        with self.assertRaisesRegex(ValueError, "mixed model"):
            self.client().flash([path], dry_run=True)

    def test_archive_filename_alone_does_not_establish_model(self):
        path = self.package(name="wa140.zip", metadata=False)
        with self.assertRaisesRegex(ValueError, "Model proof"):
            self.client().flash([path], dry_run=True)

    def test_raw_module_requires_separate_exact_hash_model_declaration(self):
        path = self.root / "wm232_0400.fw.sig"
        path.write_bytes(b"synthetic raw firmware")
        client = self.client(model="WM232")
        with self.assertRaisesRegex(ValueError, "Model proof"):
            client.flash([path], dry_run=True)
        declaration = {str(path): {"model_code": "WM232", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}
        result = client.flash([path], dry_run=True, raw_model_declarations=declaration)
        self.assertEqual("caller_declared", result["model_bindings"][0]["model_binding"])
        declaration[str(path)]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "Model proof"):
            client.flash([path], dry_run=True, raw_model_declarations=declaration)

    def test_raw_declaration_cannot_override_wrong_model(self):
        path = self.root / "wm231_0400.fw.sig"
        path.write_bytes(b"synthetic")
        declaration = {str(path): {"model_code": "WM232", "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}
        with self.assertRaisesRegex(ValueError, "mixed model"):
            self.client(model="WM232").flash([path], dry_run=True, raw_model_declarations=declaration)

    def test_mini3_manifest_order_config_first_and_known_target_version(self):
        names = ["wm162.cfg.sig", "wm162_0802_v01.02.03.04_test.fw.sig", "wm162_0400.fw.sig"]
        path = self.package("WM162", entries=[(name, b"firmware") for name in names])
        result = self.client(model="WM162").flash([path], dry_run=True)
        self.assertEqual(names, result["files"])
        self.assertEqual("01.02.03.04", result["expected_version"])
        self.assertEqual([0, 8, 16], [item["offset"] for item in result["modules"]])

    def test_mini3_missing_upgrade_center_version_rejects_before_io(self):
        aircraft = Aircraft()
        path = self.package("WM162")
        with self.assertRaisesRegex(ValueError, "target version"):
            self.client(aircraft, "WM162").flash([path])
        self.assertEqual([], aircraft.writes)

    def test_selective_plan_does_not_verify_an_untransferred_module(self):
        path = self.package(entries=[("wa140_0802_v01.02.03.04_test.fw.sig", b"x"),
                                     ("wa140_0400.fw.sig", b"y")])
        result = self.client().flash([path], dry_run=True, module_ids=["0400"])
        self.assertEqual(["wa140_0400.fw.sig"], result["files"])
        self.assertIsNone(result["expected_version"])
        self.assertFalse(result["version_verification_required"])

    def test_duplicate_archive_names_and_no_payload_reject(self):
        path = self.package(entries=[("a/wa140_0400.fw.sig", b"x"), ("b/wa140_0400.fw.sig", b"y")])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.client().flash([path], dry_run=True)
        path = self.package(entries=[("readme.txt", b"not firmware")])
        with self.assertRaisesRegex(ValueError, "no supported"):
            self.client().flash([path], dry_run=True)

    def test_transfer_preserves_module_bytes_both_protocols(self):
        original = bytes(range(256)) * 4
        for model in ("WM232", "WA140", "WM1615", "WM163", "WM2605"):
            with self.subTest(model=model):
                name = f"{model.lower()}_0400.fw.sig"
                path = self.package(model, entries=[(name, original)])
                aircraft = Aircraft()
                result = self.client(aircraft, model).flash([path])
                self.assertTrue(result["ok"])
                self.assertTrue(result["transfer_completed"])
                self.assertTrue(result["installation_completed"])
                self.assertFalse(result["version_verified"])
                self.assertEqual(original, bytes(aircraft.modules[name]))

    def test_negative_ack_stops_before_file_transfer(self):
        for model, rejected_id in (("WA140", 0x83), ("WM232", 0x08), ("WM232", 0x2A)):
            with self.subTest(model=model, command=rejected_id):
                aircraft = Aircraft(reject=lambda packet: packet["cmd_id"] == rejected_id)
                client = self.client(aircraft, model)
                with self.assertRaises(RuntimeError):
                    client.flash([self.package(model)])
                self.assertFalse(client.last_result["transfer_completed"])
                self.assertFalse(any(p["cmd_id"] in (0x0A, 0x85) for p in aircraft.frames))

    def test_additional_aircraft_use_their_own_update_endpoint_and_honor_rejection(self):
        families = (
            (("WM160", "WM161", "WA1617"), 0x2A, 0x01, "legacy-mini"),
            (("WM265E", "WM265T", "WM265M"), 0x2A, 0x4F, "modern"),
            (("WM630",), 0x2A, 0x47, "modern"),
            (("WM170", "WM169"), 0x6A, 0x48, "modern"),
            (("WA233", "WA234", "WA150", "WA141", "WA521", "WA020", "WA520"), 0x2A, 0x48, "modern"),
        )
        for codes, sender, receiver, protocol in families:
            for code in codes:
                with self.subTest(model=code):
                    aircraft = Aircraft()
                    filename = f"{code.lower()}_0400.fw.sig"
                    content = bytes(range(256)) * 4
                    path = self.package(code, entries=[(filename, content)])
                    result = self.client(aircraft, code).flash([path])
                    self.assertEqual(result["protocol"], protocol)
                    self.assertTrue(result["ok"] and result["installation_completed"])
                    self.assertEqual(bytes(aircraft.modules[filename]), content)
                    frame = aircraft.frames[0]
                    self.assertEqual(frame["sender"] | frame["sender_index"] << 5, sender)
                    self.assertEqual(frame["receiver"] | frame["receiver_index"] << 5, receiver)
                    reject_command = 0x83 if protocol == "modern" else 0x08
                    rejected = Aircraft(reject=lambda request: request["cmd_id"] == reject_command)
                    with self.assertRaises(RuntimeError):
                        self.client(rejected, code).flash([path])
                    self.assertFalse(rejected.modules)

    def test_no_general_update_fallback_for_special_or_unmapped_aircraft(self):
        for code in ("WA341", "WM1617", "WM325", "MAT600"):
            with self.subTest(model=code), self.assertRaises(ValueError):
                firmware_profile_for(code)

    def test_additional_model_cannot_use_a_raw_module_or_partial_package(self):
        client = self.client(model="WM161")
        raw = self.root / "wm161_0400.fw.sig"
        raw.write_bytes(b"raw")
        with self.assertRaisesRegex(ValueError, "original firmware archive"):
            client.flash([raw], raw_model_declarations={
                raw: {"model_code": "WM161", "sha256": hashlib.sha256(b"raw").hexdigest()}
            })
        with self.assertRaisesRegex(ValueError, "complete package"):
            client.flash([self.package("WM161")], module_ids=["0400"])
        self.assertFalse(client.transport.writes)

    def test_wm163_pending_reply_requires_terminal_device_confirmation(self):
        class PendingAircraft(Aircraft):
            def reply(self, request, payload, *, cmd=None, wrong=False):
                if cmd is None and request["cmd_id"] == 0x0A:
                    payload = b"\xf7"
                return super().reply(request, payload, cmd=cmd, wrong=wrong)

        entries = [("wm163.cfg.sig", b"cfg"), ("wm163_0500.fw.sig", b"a"),
                   ("wm163_0200.fw.sig", b"b")]
        package = self.package("WM163", entries=entries)
        aircraft = PendingAircraft()
        result = self.client(aircraft, "WM163").flash([package])
        self.assertEqual(list(aircraft.modules), [name for name, _ in entries])
        self.assertTrue(result["installation_completed"])
        client = self.client(PendingAircraft(install=False), "WM163")
        with self.assertRaises(TimeoutError):
            client.flash([package])
        self.assertFalse(client.last_result["ok"])

    def test_wrong_sequence_replies_never_authorize_transfer_and_retries_bounded(self):
        aircraft = Aircraft(wrong_reply=True)
        client = self.client(aircraft)
        with self.assertRaises(TimeoutError):
            client.flash([self.package()])
        self.assertEqual(3, len(aircraft.writes))
        self.assertFalse(client.last_result["transfer_completed"])

    def test_partial_write_is_not_retried_and_preserves_uncertainty(self):
        aircraft = Aircraft(partial=True)
        client = self.client(aircraft)
        with self.assertRaises(ConnectionError):
            client.flash([self.package()])
        self.assertEqual(1, len(aircraft.writes))
        self.assertTrue(client.last_result["command_may_have_been_sent"])
        self.assertFalse(client.last_result["command_sent"])

    def test_transfer_finished_without_install_final_is_failure(self):
        client = self.client(Aircraft(install=False))
        with self.assertRaises(TimeoutError):
            client.flash([self.package()])
        self.assertTrue(client.last_result["transfer_completed"])
        self.assertFalse(client.last_result["installation_completed"])
        self.assertFalse(client.last_result["ok"])

    def test_progress_100_and_unknown_phase_do_not_mean_installed(self):
        self.assertEqual("installing", FirmwareFlasher._decode_upgrade_state(b"\x03\x64")["state"])
        self.assertEqual("unknown", FirmwareFlasher._decode_upgrade_state(b"\x77\x01")["state"])
        self.assertEqual("complete", FirmwareFlasher._decode_upgrade_state(b"\x04\x01")["state"])
        self.assertEqual("failed", FirmwareFlasher._decode_upgrade_state(b"\x04\x02")["state"])

    def test_empty_ack_is_never_success(self):
        for response in (None, {}, {"payload": b""}, {"payload": b"\x7f"}):
            self.assertFalse(FirmwareFlasher._ack_ok(response))

    def test_config_checksum_rejection_is_not_ignored(self):
        aircraft = Aircraft(reject=lambda p: p["cmd_id"] == 0x2A and p["payload"][:1] == b"\x03")
        path = self.package("WM162", entries=[("wm162.cfg.sig", b"cfg"),
                                             ("wm162_0802_v01.02.03.04_test.fw.sig", b"fw")])
        client = self.client(aircraft, "WM162", reconnect=lambda _timeout: aircraft)
        with self.assertRaises(RuntimeError):
            client.flash([path])
        self.assertEqual(["wm162.cfg.sig"], list(aircraft.modules))
        self.assertFalse(client.last_result["transfer_completed"])

    def test_version_gate_requires_reconnect_before_any_write(self):
        aircraft = Aircraft()
        path = self.package(entries=[("wa140_0802_v01.02.03.04_test.fw.sig", b"firmware")])
        with self.assertRaisesRegex(ValueError, "reconnect"):
            self.client(aircraft).flash([path])
        self.assertEqual([], aircraft.writes)

    def test_reconnect_then_matching_version_proves_separate_version_evidence(self):
        initial, replacement = Aircraft(), Aircraft()
        calls = []
        def reconnect(timeout):
            calls.append(timeout)
            return replacement
        path = self.package(entries=[("wa140_0802_v01.02.03.04_test.fw.sig", b"firmware")])
        result = self.client(initial, reconnect=reconnect).flash([path])
        self.assertTrue(result["ok"])
        self.assertTrue(result["version_verified"])
        self.assertTrue(calls)
        self.assertTrue(all(0 < timeout <= 0.5 for timeout in calls))
        self.assertTrue(any(p["cmd_id"] == 1 for p in replacement.frames))

    def test_reconnect_wrong_version_is_bounded_and_never_success(self):
        initial, replacement = Aircraft(), Aircraft(version="09.09.09.09")
        calls = []
        def reconnect(timeout):
            calls.append(timeout)
            return replacement
        path = self.package(entries=[("wa140_0802_v01.02.03.04_test.fw.sig", b"firmware")])
        client = self.client(initial, reconnect=reconnect)
        with self.assertRaisesRegex(RuntimeError, "not verified"):
            client.flash([path])
        self.assertTrue(client.last_result["installation_completed"])
        self.assertFalse(client.last_result["version_verified"])
        self.assertFalse(client.last_result["ok"])
        self.assertLess(len(calls), 10)

    def test_invalid_timeouts_and_nested_run_reject(self):
        for timeout in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                FirmwareFlasher(None, "WM232", install_timeout=timeout)
        client = self.client()
        client._lock.acquire()
        try:
            with self.assertRaisesRegex(RuntimeError, "already running"):
                client.flash([self.package()])
        finally:
            client._lock.release()


if __name__ == "__main__":
    unittest.main()
