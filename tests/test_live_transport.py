"""Offline driver doubles; never enumerate or open real ports/devices."""

import importlib
import importlib.util
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from drone_service import identity
from drone_service.camera_service import transport as framing
from drone_service.camera_service.protocol import build_packet, parse_packet
from drone_service.live_transport import (
    LegacyTransportAdapter, LibUSBBackend, SelectionError, SerialBackend,
    select_endpoint,
)
from drone_service.transport import Endpoint


class FakeSerial:
    def __init__(self, **kwargs):
        self.settings = kwargs
        self.timeout = kwargs["timeout"]
        self.write_timeout = kwargs["write_timeout"]
        self.data = bytearray(b"serial-data")
        self.closed = 0
        self.reset_count = 0
        self.write_count = None
        self.error = None

    def read(self, size):
        if self.error:
            raise self.error
        result = bytes(self.data[:size])
        del self.data[:size]
        return result

    def write(self, data):
        if self.error:
            raise self.error
        return len(data) if self.write_count is None else self.write_count

    def reset_input_buffer(self):
        self.reset_count += 1

    def close(self):
        self.closed += 1


class FakeUSBTimeout(OSError):
    pass


class FakeInterface(list):
    def __init__(self, number=4, *, extra_in=False, alternate=0):
        super().__init__([
            SimpleNamespace(bEndpointAddress=4, bmAttributes=2, wMaxPacketSize=64),
            SimpleNamespace(bEndpointAddress=0x85, bmAttributes=2, wMaxPacketSize=64),
        ])
        if extra_in:
            self.append(SimpleNamespace(bEndpointAddress=0x86, bmAttributes=2, wMaxPacketSize=64))
        self.bInterfaceNumber = number
        self.bAlternateSetting = alternate


class FakeConfiguration(list):
    bConfigurationValue = 1


class FakeDevice(list):
    def __init__(self, address, interfaces=None):
        self.config = FakeConfiguration([FakeInterface()] if interfaces is None else interfaces)
        super().__init__([self.config])
        self.idVendor, self.idProduct = 0x2CA3, 0x1234
        self.bus, self.address, self.port_numbers = 1, address, (2, address)
        self.responses = []
        self.read_calls, self.write_calls = [], []
        self.write_count = None
        self.write_error = None
        self.active_configuration = 1

    def get_active_configuration(self):
        return SimpleNamespace(bConfigurationValue=self.active_configuration)

    def read(self, endpoint, size, *, timeout):
        self.read_calls.append((endpoint, size, timeout))
        item = self.responses.pop(0) if self.responses else FakeUSBTimeout()
        if isinstance(item, Exception):
            raise item
        return item

    def write(self, endpoint, data, *, timeout):
        self.write_calls.append((endpoint, bytes(data), timeout))
        if self.write_error:
            raise self.write_error
        return len(data) if self.write_count is None else self.write_count


class FakeCore:
    USBTimeoutError = FakeUSBTimeout

    def __init__(self, devices):
        self.devices, self.find_calls = devices, []

    def find(self, **kwargs):
        self.find_calls.append(kwargs)
        return self.devices


class FakeUtil:
    def __init__(self):
        self.claimed, self.released, self.disposed = [], [], []
        self.claim_error = None

    def claim_interface(self, device, interface):
        if self.claim_error:
            raise self.claim_error
        self.claimed.append((device, interface))

    def release_interface(self, device, interface):
        self.released.append((device, interface))

    def dispose_resources(self, device):
        self.disposed.append(device)


class LiveTransportTests(unittest.TestCase):
    def make_serial(self):
        ports = [SimpleNamespace(device="COM7", location="1-2"),
                 SimpleNamespace(device="COM8", location="1-3")]
        opened = []

        def factory(**kwargs):
            port = FakeSerial(**kwargs)
            opened.append(port)
            return port

        return SerialBackend(serial_factory=factory, port_enumerator=lambda: ports), ports, opened

    def make_usb(self, devices):
        core, util = FakeCore(devices), FakeUtil()
        return LibUSBBackend(usb_core=core, usb_util=util), core, util

    def test_module_imports_without_optional_drivers(self):
        with patch.dict(sys.modules, {"serial": None, "usb": None,
                                      "usb.core": None, "usb.util": None}):
            source = importlib.import_module("drone_service.live_transport").__file__
            spec = importlib.util.spec_from_file_location("drone_service._offline_driver_probe", source)
            probe = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(probe)
            # Construction still does not import drivers or touch a device.
            probe.SerialBackend()
            probe.LibUSBBackend()

    def test_usb_default_backend_is_resolved_once_and_passed_to_pyusb(self):
        core, util, native = FakeCore([]), FakeUtil(), object()
        modules = {"usb": SimpleNamespace(core=core, util=util),
                   "usb.core": core, "usb.util": util}
        with patch.dict(sys.modules, modules), patch(
                "drone_service.live_transport.get_usb_backend", return_value=native) as resolve:
            backend = LibUSBBackend()
            resolve.assert_not_called()  # Construction stays lazy.
            self.assertEqual(backend.discover(), ())
            self.assertEqual(backend.discover(), ())
        resolve.assert_called_once_with()
        self.assertEqual(core.find_calls, [
            {"find_all": True, "idVendor": 0x2CA3, "backend": native},
            {"find_all": True, "idVendor": 0x2CA3, "backend": native},
        ])
        self.assertEqual(util.claimed, [])

    def test_usb_injected_core_or_backend_does_not_resolve_native_libraries(self):
        core, util, native = FakeCore([]), FakeUtil(), object()
        modules = {"usb": SimpleNamespace(core=core, util=util),
                   "usb.core": core, "usb.util": util}
        with patch.dict(sys.modules, modules), patch(
                "drone_service.live_transport.get_usb_backend") as resolve:
            self.assertEqual(LibUSBBackend(usb_core=core, usb_util=util).discover(), ())
            self.assertEqual(LibUSBBackend(backend=native).discover(), ())
            resolve.assert_not_called()
        self.assertNotIn("backend", core.find_calls[0])
        self.assertIs(core.find_calls[1]["backend"], native)

    def test_usb_discovery_error_does_not_retry_with_another_backend(self):
        core, util, native = FakeCore([]), FakeUtil(), object()
        modules = {"usb": SimpleNamespace(core=core, util=util),
                   "usb.core": core, "usb.util": util}
        with patch.dict(sys.modules, modules), patch(
                "drone_service.live_transport.get_usb_backend", return_value=native) as resolve, patch.object(
                core, "find", side_effect=PermissionError("USB access denied")) as find:
            with self.assertRaisesRegex(PermissionError, "USB access denied"):
                LibUSBBackend().discover()
        resolve.assert_called_once_with()
        find.assert_called_once()

    def test_serial_exact_selection_and_bounded_legacy_adapter(self):
        backend, ports, opened = self.make_serial()
        endpoints = backend.discover()
        self.assertEqual(opened, [])
        endpoint = select_endpoint(endpoints, "COM8")
        with backend.open(endpoint, timeout=0.7) as connection:
            legacy = LegacyTransportAdapter(connection, timeout=0.2)
            self.assertEqual(legacy.read(3), b"ser")
            self.assertEqual(legacy.write(b"abc"), 3)
            legacy.reset_input_buffer()
            self.assertEqual(opened[0].settings["port"], "COM8")
            self.assertEqual(opened[0].settings["write_timeout"], 0.7)
            self.assertEqual(opened[0].timeout, 0.2)
            self.assertEqual(opened[0].write_timeout, 0.2)
            self.assertEqual(opened[0].reset_count, 1)
        self.assertEqual(opened[0].closed, 1)
        connection.close()
        self.assertEqual(opened[0].closed, 1)
        with self.assertRaises(ConnectionError):
            connection.read(1, timeout=0.1)

    def test_serial_stale_or_duplicate_selection_does_not_open(self):
        backend, ports, opened = self.make_serial()
        selected = backend.discover()[0]
        ports[0].location = "different-port"
        with self.assertRaises(SelectionError):
            backend.open(selected, timeout=0.2)
        ports.append(ports[0])
        with self.assertRaises(SelectionError):
            select_endpoint(backend.discover(), "COM7")
        self.assertEqual(opened, [])

    def test_serial_partial_write_and_disconnect_are_not_hidden(self):
        backend, _, opened = self.make_serial()
        connection = backend.open(backend.discover()[0], timeout=0.1)
        opened[0].write_count = 1
        self.assertEqual(connection.write(b"abcd", timeout=0.2), 1)
        opened[0].error = OSError("disconnected")
        with self.assertRaisesRegex(OSError, "disconnected"):
            connection.read(1, timeout=0.1)
        with self.assertRaises(ConnectionError):
            connection.write(b"x", timeout=0.1)
        connection.close()

    def test_invalid_deadlines_fail_before_a_driver_is_opened(self):
        backend, _, opened = self.make_serial()
        endpoint = backend.discover()[0]
        for value in (0, -1, float("nan"), float("inf")):
            with self.subTest(timeout=value), self.assertRaises(ValueError):
                backend.open(endpoint, timeout=value)
        self.assertEqual(opened, [])

    def test_usb_selection_claims_only_requested_interface_and_cleans_up(self):
        first, second = FakeDevice(2), FakeDevice(3, [FakeInterface(7)])
        backend, core, util = self.make_usb([first, second])
        endpoints = backend.discover()
        self.assertEqual(util.claimed, [])
        self.assertEqual(len(util.disposed), 2)
        with backend.open(endpoints[1], timeout=0.1) as connection:
            self.assertEqual(util.claimed, [(second, 7)])
            self.assertEqual(connection.endpoint, endpoints[1])
            self.assertEqual(connection.write(b"a", timeout=0.012), 1)
            self.assertEqual(second.write_calls, [(4, b"a", 12)])
            self.assertEqual(first.write_calls, [])
        self.assertEqual(util.released, [(second, 7)])
        self.assertIs(util.disposed[-1], second)

    def test_usb_ambiguous_device_and_missing_interface_do_not_fallback(self):
        first, duplicate = FakeDevice(2), FakeDevice(2)
        backend, _, util = self.make_usb([first, duplicate])
        selected = backend.discover()[0]
        with self.assertRaises(SelectionError):
            backend.open(selected, timeout=0.1)
        self.assertEqual(util.claimed, [])
        backend, _, util = self.make_usb([FakeDevice(4, [FakeInterface(extra_in=True)])])
        self.assertEqual(backend.discover(), ())
        self.assertEqual(len(util.disposed), 1)
        with self.assertRaises(SelectionError):
            backend.open(selected, timeout=0.1)
        self.assertEqual(util.claimed, [])

    def test_usb_changed_topology_configuration_and_claim_failure_are_rejected(self):
        device = FakeDevice(2)
        backend, _, util = self.make_usb([device])
        selected = backend.discover()[0]
        device.port_numbers = (9, 9)
        with self.assertRaises(SelectionError):
            backend.open(selected, timeout=0.1)
        selected = backend.discover()[0]
        device.active_configuration = 2
        with self.assertRaises(SelectionError):
            backend.open(selected, timeout=0.1)
        device.active_configuration = 1
        util.claim_error = OSError("busy")
        with self.assertRaisesRegex(OSError, "busy"):
            backend.open(selected, timeout=0.1)
        self.assertEqual(util.claimed, [])
        self.assertIs(util.disposed[-1], device)

    def test_usb_timeout_partial_buffer_and_disconnect(self):
        device = FakeDevice(2)
        backend, _, _ = self.make_usb([device])
        with backend.open(backend.discover()[0], timeout=0.1) as connection:
            device.responses = [b"abcd", FakeUSBTimeout()]
            self.assertEqual(connection.read(2, timeout=0.1), b"ab")
            self.assertEqual(connection.read(4, timeout=0.1), b"cd")
            self.assertEqual(connection.read(1, timeout=0.1), b"")
            device.responses = [OSError("unplugged")]
            with self.assertRaisesRegex(OSError, "unplugged"):
                connection.read(1, timeout=0.1)
            with self.assertRaises(ConnectionError):
                connection.read(1, timeout=0.1)

    def test_usb_partial_write_and_unknown_timeout_completion(self):
        device = FakeDevice(2)
        backend, _, _ = self.make_usb([device])
        with backend.open(backend.discover()[0], timeout=0.1) as connection:
            device.write_count = 1
            self.assertEqual(connection.write(b"abc", timeout=0.1), 1)
            device.write_error = FakeUSBTimeout()
            with self.assertRaises(TimeoutError):
                connection.write(b"abc", timeout=0.1)
            with self.assertRaises(ConnectionError):
                connection.write(b"abc", timeout=0.1)

    def test_usb_drain_requires_quiet_and_rejects_a_continuous_stream(self):
        device = FakeDevice(2)
        backend, _, _ = self.make_usb([device])
        with backend.open(backend.discover()[0], timeout=0.1) as connection:
            device.responses = [b"stale", b"old", FakeUSBTimeout()]
            legacy = LegacyTransportAdapter(connection, timeout=0.2)
            legacy.drain_input()
            self.assertEqual(len(device.read_calls), 3)
            self.assertEqual(device.write_calls, [])
            device.responses = [b"x" * 64, b"y" * 64, b"z" * 64]
            with self.assertRaises(TimeoutError):
                connection.drain_input(timeout=1, max_bytes=128)
            self.assertEqual(device.write_calls, [])

    def test_legacy_adapter_never_silently_fakes_input_drain(self):
        legacy = LegacyTransportAdapter(SimpleNamespace(), timeout=0.1)
        with self.assertRaises(NotImplementedError):
            legacy.drain_input()


class FakeClock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        self.value += 0.001
        return self.value


class IdentityTransport:
    def __init__(self, frames):
        self.response = bytearray(frames)
        self.writes = []
        self.error = None

    def read(self, size):
        if self.error:
            raise self.error
        size = min(size, 2)
        result = bytes(self.response[:size])
        del self.response[:size]
        return result

    def write(self, data):
        self.writes.append(bytes(data))
        return len(data)


def model_frame(payload, *, cmd_id=1, receiver_index=1):
    return build_packet(sender=8, receiver=0x0A, receiver_index=receiver_index,
                        cmd_set=0, cmd_id=cmd_id, payload=payload, seq=1)


class AircraftIdentityTests(unittest.TestCase):
    def setUp(self):
        clock = FakeClock()
        self.clock_patch = patch.object(identity, "time", clock)
        self.frame_patch = patch.object(framing, "time", clock)
        self.clock_patch.start()
        self.frame_patch.start()
        self.addCleanup(self.clock_patch.stop)
        self.addCleanup(self.frame_patch.stop)

    def test_exact_model_query_returns_diagnostic_bytes(self):
        frame = model_frame(b"WM231 AC Ver.A\x00")
        connection = IdentityTransport(b"noise" + frame)
        result = identity.read_aircraft_identity(connection, expected_model="wm231", timeout=1)
        self.assertEqual(result.model_code, "WM231")
        self.assertEqual(result.raw_frame, frame)
        self.assertEqual(result.to_dict()["raw_payload_hex"], result.raw_payload.hex())
        self.assertEqual(len(connection.writes), 1)
        query = parse_packet(connection.writes[0])
        self.assertEqual((query["cmd_set"], query["cmd_id"]), (0, 1))
        self.assertEqual(query["payload"], b"\x00")

    def test_wrong_or_ambiguous_model_fails(self):
        for payload in (b"WM232 AC Ver.A", b"WM231 WM232"):
            with self.subTest(payload=payload), self.assertRaises(identity.IdentityError):
                identity.read_aircraft_identity(IdentityTransport(model_frame(payload)),
                                                expected_model="WM231", timeout=1)

    def test_invalid_request_does_not_touch_connection(self):
        connection = IdentityTransport(b"")
        for expected in ("", "Mini 4 Pro", "WM231 WM232", "WM231;run", None):
            with self.subTest(model=expected), self.assertRaises(ValueError):
                identity.read_aircraft_identity(connection, expected_model=expected)
        self.assertEqual(connection.writes, [])

    def test_unrelated_corrupt_and_misdirected_frames_are_ignored(self):
        valid = model_frame(b"WM231 AC Ver.A")
        corrupt = valid[:-1] + bytes([valid[-1] ^ 0xFF])
        frames = model_frame(b"WM232", cmd_id=2) + corrupt
        frames += model_frame(b"WM232", receiver_index=0) + valid
        result = identity.read_aircraft_identity(IdentityTransport(frames), expected_model="WM231", timeout=2)
        self.assertEqual(result.raw_frame, valid)

    def test_absent_response_and_disconnection_fail(self):
        connection = IdentityTransport(b"")
        with self.assertRaises(identity.IdentityError):
            identity.read_aircraft_identity(connection, expected_model="WM231", timeout=0.1)
        connection.error = OSError("disconnected")
        with self.assertRaisesRegex(OSError, "disconnected"):
            identity.read_aircraft_identity(connection, expected_model="WM231", timeout=1)


if __name__ == "__main__":
    unittest.main()
