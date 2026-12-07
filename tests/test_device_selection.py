"""Manual selection remains exact even with both local and imported devices."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from drone_service.device_selection import (
    AllUSBBackend, detect_selected_device, discover_device_endpoints, endpoint_present,
)
from drone_service.identity import AircraftIdentity
from drone_service.transport import Endpoint


class InventoryTests(unittest.TestCase):
    def test_every_com_is_listed_even_without_dji_metadata_and_usb_without_bulk_is_visible(self):
        ports = [SimpleNamespace(device="COM7", description="Local adapter", location="1-1", vid=0x1234, pid=1),
                 SimpleNamespace(device="COM12", description="Remote drone", location="2-1", vid=0x2ca3, pid=0x001f)]
        endpoint = Endpoint("libusb", "usb:2ca3:0020:2:1:1:0:01:81", "usb-port:2:1")
        drone = SimpleNamespace(idVendor=0x2ca3, idProduct=0x0020, bus=2, address=1)
        other = SimpleNamespace(idVendor=0x1234, idProduct=0x5678, bus=1, address=8)
        backend = Mock()
        backend._candidates.return_value = ([(endpoint, drone)], [drone, other])
        rows = discover_device_endpoints(port_enumerator=lambda: ports, usb_backend=backend)
        self.assertEqual([r.endpoint.locator for r in rows if r.endpoint], ["COM7", "COM12", endpoint.locator])
        self.assertFalse(rows[-1].can_connect)
        self.assertEqual(rows[-1].vendor_id, 0x1234)
        self.assertEqual(rows[-1].reason, "no_bulk_endpoint")
        backend.open.assert_not_called()
        self.assertEqual(backend._util.dispose_resources.call_count, 2)

    def test_all_usb_enumeration_does_not_filter_to_dji_vendor(self):
        core, util, native = Mock(), Mock(), object()
        core.find.return_value = ()
        backend = AllUSBBackend(backend=native, usb_core=core, usb_util=util)
        self.assertEqual(backend.discover(), ())
        core.find.assert_called_once_with(find_all=True, backend=native)

    def test_missing_usb_driver_does_not_hide_available_com_ports(self):
        backend = Mock()
        backend._candidates.side_effect = OSError("No USB backend")
        port = SimpleNamespace(device="COM7", description="adapter", location=None)
        rows = discover_device_endpoints(port_enumerator=lambda: [port], usb_backend=backend)
        self.assertEqual(rows[0].endpoint.locator, "COM7")
        self.assertEqual(rows[1].reason, "usb_unavailable")
        self.assertFalse(rows[1].can_connect)

    def test_com_enumerator_failure_does_not_hide_usb_devices(self):
        device = SimpleNamespace(idVendor=0x1234, idProduct=0x5678, product="Standard product name")
        backend = Mock()
        backend._candidates.return_value = ([], [device])
        rows = discover_device_endpoints(port_enumerator=Mock(side_effect=OSError("COM unavailable")),
                                         usb_backend=backend)
        self.assertEqual(rows[0].reason, "serial_unavailable")
        self.assertIn("Standard product name", rows[1].label)
        self.assertEqual(rows[1].vendor_id, 0x1234)


class ManualDetectionTests(unittest.TestCase):
    def setUp(self):
        self.local = Endpoint("serial", "COM7", "serial-location:physical-1")
        self.remote = Endpoint("libusb", "usb:2ca3:0020:2:1:1:0:01:81", "usb-port:2:1")
        self.serial = Mock(baudrate=115200)
        self.serial.discover.return_value = (self.local,)
        self.usb = Mock()
        self.usb.discover.return_value = (self.remote,)
        self.connection = Mock()
        self.connection.__enter__ = Mock(return_value=self.connection)
        self.connection.__exit__ = Mock(return_value=False)
        self.serial.open.return_value = self.connection
        self.usb.open.return_value = self.connection
        self.query = Mock(return_value=AircraftIdentity("WM232", b"", b""))
        self.firmware_query = Mock(return_value={"firmware_version": "01.02.0300"})

    def detect(self, endpoint, **kwargs):
        return detect_selected_device(endpoint, serial_backend=self.serial, usb_backend=self.usb,
            query=self.query, firmware_query=self.firmware_query, **kwargs)

    def test_selected_remote_usb_wins_over_local_com_without_automatic_preference(self):
        result = self.detect(self.remote)
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["endpoint"], self.remote)
        self.usb.open.assert_called_once_with(self.remote, timeout=.5)
        self.serial.open.assert_not_called()

    def test_user_can_choose_local_com_instead_of_attached_remote_usb(self):
        result = self.detect(self.local)
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["endpoint"], self.local)
        self.serial.open.assert_called_once_with(self.local, timeout=.5)
        self.usb.open.assert_not_called()

    def test_missing_selected_usb_never_falls_back_to_local_com(self):
        self.usb.discover.return_value = ()
        self.assertEqual(self.detect(self.remote)["status"], "waiting")
        self.usb.open.assert_not_called()
        self.serial.open.assert_not_called()
        self.query.assert_not_called()

    def test_recycled_com_with_changed_location_is_rejected(self):
        self.serial.discover.return_value = (Endpoint("serial", "COM7", "serial-location:other"),)
        self.assertFalse(endpoint_present(self.local, serial_backend=self.serial))
        self.assertEqual(self.detect(self.local)["status"], "waiting")
        self.serial.open.assert_not_called()

    def test_disconnect_between_discovery_and_open_is_rejected(self):
        self.usb.discover.side_effect = [(self.remote,), ()]
        self.assertEqual(self.detect(self.remote)["status"], "waiting")
        self.usb.open.assert_not_called()

    def test_known_model_and_serial_must_match_before_service_action(self):
        for identity in ({"model_code": "WM231"}, {"serial_number": "previously-known-serial"}):
            with self.subTest(identity=identity):
                result = self.detect(self.remote, expected_identity=identity)
                self.assertEqual(result["status"], "identity_changed")
                self.assertEqual(result["endpoint"], self.remote)
        self.serial.open.assert_not_called()

    def test_matching_previous_identity_keeps_the_explicit_selection(self):
        result = self.detect(self.remote, expected_identity={"model_code": "WM232", "firmware_version": "01.02.0300"})
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["endpoint"], self.remote)

    def test_firmware_change_after_flash_does_not_change_device_identity(self):
        result = self.detect(self.remote, expected_identity={"model_code": "WM232", "firmware_version": "00.00.0001"})
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["firmware_version"], "01.02.0300")

    def test_real_transport_serial_is_distinct_from_aircraft_serial_and_pinned(self):
        result = self.detect(self.remote, transport_serial_reader=lambda endpoint: "USB-SERIAL-A")
        self.assertEqual(result["transport_serial_number"], "USB-SERIAL-A")
        self.assertEqual(result["transport_serial_source"], "usb_descriptor")
        self.assertNotIn("serial_number", result)
        changed = self.detect(self.remote, expected_identity=result,
                              transport_serial_reader=lambda endpoint: "USB-SERIAL-B")
        self.assertEqual(changed["status"], "identity_changed")
        missing = self.detect(self.remote, expected_identity=result, transport_serial_reader=lambda endpoint: None)
        self.assertEqual(missing["status"], "identity_changed")


if __name__ == "__main__":
    unittest.main()
