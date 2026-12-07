"""Remote endpoint selection must never fall through to a local aircraft."""
from dataclasses import replace
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from drone_service.identity import AircraftIdentity
from drone_service.transport import Endpoint
from drone_service.usb_bridge_binding import (
    BindingResult, PnpNode, UsbObservation, detect_imported_device,
    resolve_imported_endpoint,
)


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.attachment = dict(server="paired-server", device="2ca3:0020:REMOTE123",
                               state="attached", port=1, vendor_id=0x2ca3, product_id=0x0020)
        self.controller = PnpNode(r"ROOT\USBIP_WIN2\0000", service="usbip2_ude",
                                  hardware_ids=(r"ROOT\USBIP_WIN2\UDE",))
        self.hub = PnpNode(r"USB\ROOT_HUB30\VIRTUAL", parent=self.controller.instance_id)
        self.remote = PnpNode(r"USB\VID_2CA3&PID_0020\REMOTE123", parent=self.hub.instance_id,
                              location_paths=("ROOT(0)#USBROOT(0)#USB(1)",))
        self.local = PnpNode(r"USB\VID_2CA3&PID_0020\LOCAL456", parent=r"USB\ROOT_HUB30\PHYSICAL",
                             location_paths=("PCIROOT(0)#PCI(1400)#USBROOT(0)#USB(1)",), port_name="COM9")
        self.nodes = [self.controller, self.hub, self.remote, self.local]
        self.remote_endpoint = Endpoint("libusb", "usb:2ca3:0020:2:1:1:0:01:81", "usb-port:2:1")
        self.local_endpoint = Endpoint("libusb", "usb:2ca3:0020:1:5:1:0:01:81", "usb-port:1:5")
        self.local_com = Endpoint("serial", "COM9", "serial-location:1-1")
        self.serial = Mock(baudrate=115200)
        self.serial.discover.return_value = (self.local_com,)
        self.observations = [UsbObservation(self.remote_endpoint, "REMOTE123"),
                             UsbObservation(self.local_endpoint, "LOCAL456")]

    def resolve(self, attachment=None):
        return resolve_imported_endpoint(attachment or self.attachment,
            snapshot_reader=lambda: self.nodes, serial_backend=self.serial,
            usb_inventory_reader=lambda: self.observations)

    def test_local_com_and_local_usb_cannot_override_imported_device(self):
        result = self.resolve()
        self.assertEqual(result.status, "resolved")
        self.assertEqual(result.endpoint, self.remote_endpoint)
        self.assertEqual(result.instance_id, self.remote.instance_id.upper())
        self.serial.open.assert_not_called()

    def test_vid_pid_and_port_without_import_controller_ancestry_are_insufficient(self):
        self.nodes.remove(self.remote)
        self.assertIsNone(self.resolve().endpoint)

    def test_matching_serial_at_another_virtual_port_is_not_selected(self):
        self.nodes[2] = replace(self.remote, location_paths=("ROOT(0)#USBROOT(0)#USB(2)",))
        self.assertIsNone(self.resolve().endpoint)

    def test_nested_usb_hub_does_not_guess_the_root_port(self):
        self.nodes[2] = replace(self.remote, location_paths=("ROOT(0)#USBROOT(0)#USB(1)#USB(1)",))
        self.assertIsNone(self.resolve().endpoint)

    def test_measured_windows_sandbox_address_and_location_info_without_paths(self):
        self.nodes[0] = replace(self.controller, instance_id=r"ROOT\USB\0000")
        self.nodes[1] = replace(self.hub, parent=self.nodes[0].instance_id)
        self.nodes[2] = replace(self.remote, location_paths=(), address=1,
                               location_info="Port_#0001.Hub_#0001")
        self.assertEqual(self.resolve().endpoint, self.remote_endpoint)
        self.nodes[2] = replace(self.nodes[2], address=2)
        self.assertIsNone(self.resolve().endpoint)

    def test_two_virtual_controllers_are_not_resolved_by_enumeration_order(self):
        self.nodes.append(replace(self.controller, instance_id=r"ROOT\USBIP_WIN2\0001"))
        self.assertEqual(self.resolve().status, "unavailable")

    def test_pnp_snapshot_failure_does_not_open_local_endpoint(self):
        reader = Mock(side_effect=OSError("PnP unavailable"))
        result = resolve_imported_endpoint(self.attachment, snapshot_reader=reader,
                                          serial_backend=self.serial)
        self.assertEqual(result.status, "unavailable")
        self.serial.discover.assert_not_called()
        self.serial.open.assert_not_called()

    def test_unreadable_imported_descriptor_cannot_select_same_serial_local_usb(self):
        self.observations = [UsbObservation(self.remote_endpoint, None),
                             UsbObservation(self.local_endpoint, "REMOTE123")]
        self.assertEqual(self.resolve().status, "waiting")
        self.assertIsNone(self.resolve().endpoint)

    def test_duplicate_serial_descriptors_are_ambiguous(self):
        self.observations[1] = UsbObservation(self.local_endpoint, "REMOTE123")
        self.assertEqual(self.resolve().status, "ambiguous")

    def test_serial_less_usb_is_not_guessed_from_vendor_or_topology(self):
        self.nodes[2] = replace(self.remote, instance_id=r"USB\VID_2CA3&PID_0020\6&ABC&0&1")
        self.assertEqual(self.resolve().reason, "usb_serial_unavailable")

    def test_com_child_of_the_imported_device_is_selected_exactly(self):
        self.attachment["product_id"] = 0x001f
        self.remote = replace(self.remote, instance_id=r"USB\VID_2CA3&PID_001F\REMOTE123")
        self.nodes[2] = self.remote
        self.nodes.append(PnpNode(r"USB\VID_2CA3&PID_001F&MI_00\CHILD",
                                  parent=self.remote.instance_id, port_name="COM7"))
        remote_com = Endpoint("serial", "COM7", "serial-location:2-1")
        self.serial.discover.return_value = (self.local_com, remote_com)
        self.assertEqual(self.resolve().endpoint, remote_com)

    def test_reconnecting_and_invalid_port_rows_never_probe_hardware(self):
        for changes in ({"state": "retrying"}, {"port": 0}, {"port": True}, {"vendor_id": 0x1234}):
            with self.subTest(changes=changes):
                self.assertEqual(self.resolve({**self.attachment, **changes}).status, "waiting")
        self.serial.discover.assert_not_called()


class BoundDetectionTests(unittest.TestCase):
    def setUp(self):
        self.remote = Endpoint("libusb", "usb:2ca3:0020:2:1:1:0:01:81", "usb-port:2:1")
        self.local = Endpoint("serial", "COM9", "serial-location:1-1")
        self.binding = BindingResult("resolved", self.remote, instance_id="REMOTE-PNP",
                                     server="server", device="device", port=1)
        self.resolver = Mock(return_value=self.binding)
        self.serial = Mock(baudrate=115200)
        self.serial.discover.return_value = (self.local,)
        self.usb = Mock()
        self.usb.discover.return_value = (self.remote,)
        self.connection = Mock()
        self.connection.__enter__ = Mock(return_value=self.connection)
        self.connection.__exit__ = Mock(return_value=False)
        self.usb.open.return_value = self.connection
        self.query = Mock(return_value=AircraftIdentity("WM232", b"", b""))
        self.firmware_query = Mock(return_value={"firmware_version": "01.02.0300"})

    def detect(self, **kwargs):
        return detect_imported_device({}, resolver=self.resolver,
            serial_backend=self.serial, usb_backend=self.usb, query=self.query,
            firmware_query=self.firmware_query, **kwargs)

    def test_detection_queries_only_the_bound_endpoint_and_preserves_firmware(self):
        result = self.detect()
        self.assertEqual(result["status"], "detected")
        self.assertEqual(result["profile_id"], "air-2s")
        self.assertEqual(result["firmware_version"], "01.02.0300")
        self.assertEqual(result["bridge_binding"], self.binding)
        self.usb.open.assert_called_once_with(self.remote, timeout=.5)
        self.serial.open.assert_not_called()

    def test_disappeared_import_does_not_fall_back_to_local_com(self):
        self.usb.discover.return_value = ()
        self.assertEqual(self.detect()["status"], "waiting")
        self.serial.open.assert_not_called()
        self.usb.open.assert_not_called()
        self.query.assert_not_called()

    def test_binding_change_before_open_stops_the_read(self):
        self.resolver.side_effect = [self.binding, BindingResult("waiting"), BindingResult("waiting")]
        self.assertEqual(self.detect()["status"], "waiting")
        self.usb.open.assert_not_called()
        self.query.assert_not_called()

    def test_binding_change_during_read_discards_the_stale_detection(self):
        self.resolver.side_effect = [self.binding, self.binding, replace(self.binding, port=2)]
        result = self.detect()
        self.assertEqual(result["status"], "waiting")
        self.assertNotIn("model_code", result)

    def test_previous_session_binding_cannot_be_reused(self):
        result = self.detect(expected_binding=replace(self.binding, server="another-customer"))
        self.assertEqual(result["status"], "waiting")
        self.query.assert_not_called()
        self.usb.open.assert_not_called()


if __name__ == "__main__":
    unittest.main()
