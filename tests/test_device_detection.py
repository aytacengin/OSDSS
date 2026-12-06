"""Automatic detection with explicit local substitutes; never query hardware."""
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from drone_service.device_detection import detect_device
from drone_service.identity import AircraftIdentity, detect_aircraft_identity, read_aircraft_identity, IdentityError
from drone_service.profiles import list_profiles
from drone_service.transport import Endpoint
from drone_service.camera_service.protocol import Dev, build_packet, parse_packet


class Connection:
    def __init__(self):
        self.closed = False
    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.closed = True


class DeviceDetectionTests(unittest.TestCase):
    def setUp(self):
        self.serial = Mock(baudrate=115200)
        self.usb = Mock()
        self.serial.discover.return_value = ()
        self.usb.discover.return_value = ()
        self.serial.open.side_effect = lambda *args, **kwargs: Connection()
        self.usb.open.side_effect = lambda *args, **kwargs: Connection()
        self.ports = []
        self.query = Mock(return_value=AircraftIdentity('WA150', b'', b''))
        self.firmware_query = Mock(return_value={
            'firmware_version': '01.02.0300', 'firmware_status': 'read',
            'firmware_source': 'duml:00/4f:firmware@formal',
            'firmware_components': [], 'firmware_diagnostics': []})

    def run_detection(self):
        return detect_device(port_enumerator=lambda: self.ports, serial_backend=self.serial,
                             usb_backend=self.usb, query=self.query, firmware_query=self.firmware_query)

    def test_firmware_is_read_on_same_connection_before_close(self):
        connection = Connection()
        self.usb.open.side_effect = None
        self.usb.open.return_value = connection
        self.usb.discover.return_value = (self.usb_endpoint(),)
        result = self.run_detection()
        self.assertEqual(result['firmware_version'], '01.02.0300')
        self.assertIs(self.firmware_query.call_args.args[0].transport, connection)
        self.assertEqual(self.firmware_query.call_args.kwargs['expected_model'], 'WA150')
        self.assertEqual(self.firmware_query.call_args.kwargs['usb_pid'], 0x0020)
        self.assertTrue(connection.closed)

    def test_firmware_failure_does_not_discard_successful_model_detection(self):
        self.usb.discover.return_value = (self.usb_endpoint(),)
        self.firmware_query.side_effect = OSError('version unavailable')
        result = self.run_detection()
        self.assertEqual(result['status'], 'detected')
        self.assertEqual(result['firmware_status'], 'error')
        self.assertIsNone(result['firmware_version'])

    def usb_endpoint(self, pid='0020', location='usb-port:1:2'):
        return Endpoint('libusb', f'usb:2ca3:{pid}:1:2:1:0:01:81', location)

    def add_serial(self, *, vid=0x2ca3, description='DJI Virtual COM'):
        self.ports.append(SimpleNamespace(device='COM_TEST', vid=vid, description=description, hwid=''))
        self.serial.discover.return_value = (Endpoint('serial', 'COM_TEST', 'serial-location:2'),)

    def test_unrelated_serial_devices_are_never_opened(self):
        self.add_serial(vid=0x1234, description='Other manufacturer')
        self.assertEqual(self.run_detection()['status'], 'waiting')
        self.serial.open.assert_not_called()
        self.query.assert_not_called()

    def test_shared_usb_product_id_does_not_choose_the_model(self):
        self.usb.discover.return_value = (self.usb_endpoint(),)
        result = self.run_detection()
        self.assertEqual(result['profile_id'], 'mini-5-pro')
        self.assertEqual(result['model_code'], 'WA150')
        self.assertEqual(result['endpoint'].kind, 'libusb')

    def test_reference_prefers_official_com_for_older_usb_product(self):
        self.add_serial()
        self.usb.discover.return_value = (self.usb_endpoint('001f'),)
        self.query.return_value = AircraftIdentity('WM232', b'', b'')
        self.assertEqual(self.run_detection()['profile_id'], 'air-2s')
        self.serial.open.assert_called_once()
        self.usb.open.assert_not_called()

    def test_reference_forces_known_modern_bulk_route(self):
        self.add_serial()
        self.usb.discover.return_value = (self.usb_endpoint('0020'),)
        self.run_detection()
        self.serial.open.assert_not_called()
        self.usb.open.assert_called_once()

    def test_multiple_physical_devices_are_not_chosen_by_list_order(self):
        self.usb.discover.return_value = (self.usb_endpoint(location='usb-port:1:2'), self.usb_endpoint(location='usb-port:1:3'))
        self.assertEqual(self.run_detection()['status'], 'multiple')
        self.usb.open.assert_not_called()

    def test_unrecognized_model_is_reported_without_a_fallback_profile(self):
        self.usb.discover.return_value = (self.usb_endpoint(),)
        self.query.return_value = AircraftIdentity('WM999', b'', b'')
        result = self.run_detection()
        self.assertEqual(result['status'], 'unknown')
        self.assertIsNone(result['profile_id'])

    def test_failed_query_closes_connection_and_driver_errors_do_not_crash(self):
        connection = Connection()
        self.usb.open.side_effect = None
        self.usb.open.return_value = connection
        self.usb.discover.return_value = (self.usb_endpoint(),)
        self.query.side_effect = IdentityError('No model response')
        self.assertEqual(self.run_detection()['status'], 'waiting')
        self.assertTrue(connection.closed)
        self.usb.discover.side_effect = OSError('Driver unavailable')
        self.assertIn('Driver unavailable', self.run_detection()['errors'])

    def test_every_aircraft_catalog_code_can_be_matched(self):
        self.usb.discover.return_value = (self.usb_endpoint(),)
        profiles = list_profiles()
        self.assertGreater(len(profiles), 4)
        for profile in profiles:
            with self.subTest(profile=profile.id):
                self.query.return_value = AircraftIdentity(profile.model_code, b'', b'')
                self.assertEqual(self.run_detection()['profile_id'], profile.id)


class FrameTransport:
    def __init__(self, payload):
        self.data = bytearray(build_packet(sender=8, receiver=Dev.PC, receiver_index=1,
                                          cmd_set=0, cmd_id=1, seq=1, payload=payload, flags=0x80))
        self.writes = []
    def reset_input_buffer(self):
        pass
    def read(self, size):
        value = bytes(self.data[:size])
        del self.data[:size]
        return value
    def write(self, value):
        self.writes.append(bytes(value))
        return len(value)


class ModelQueryTests(unittest.TestCase):
    def test_all_catalog_formats_use_one_read_only_model_request(self):
        for profile in list_profiles():
            with self.subTest(code=profile.model_code):
                transport = FrameTransport((profile.model_code + ' AC Ver.06').encode('ascii'))
                self.assertEqual(detect_aircraft_identity(transport).model_code, profile.model_code)
                self.assertEqual(len(transport.writes), 1)
                frame = parse_packet(transport.writes[0])
                self.assertEqual((frame['cmd_set'], frame['cmd_id'], frame['payload']), (0, 1, b'\x00'))

    def test_writing_services_still_require_matching_expected_model(self):
        with self.assertRaises(IdentityError):
            read_aircraft_identity(FrameTransport(b'WA150 AC Ver.06'), expected_model='WA140')
        with self.assertRaises(ValueError):
            read_aircraft_identity(FrameTransport(b'WA150'), expected_model=None)
        with self.assertRaises(IdentityError):
            detect_aircraft_identity(FrameTransport(b'WA140 WA150'))
