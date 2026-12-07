"""Firmware identity fixtures are synthetic; never open a real connection."""
import math
from datetime import datetime
import unittest
from unittest.mock import patch

from drone_service.camera_service.protocol import build_packet, parse_packet
from drone_service.firmware_identity import (read_firmware_identity, parse_firmware_block,
                                             endpoint_usb_pid, FIRMWARE_SOURCE)
from drone_service.transport import Endpoint


class Clock:
    now = 0.0
    def __call__(self):
        return self.now


def reply(request, payload, **overrides):
    fields = dict(sender=request['receiver'], sender_index=request['receiver_index'],
                  receiver=request['sender'], receiver_index=request['sender_index'],
                  cmd_set=request['cmd_set'], cmd_id=request['cmd_id'], seq=request['seq'],
                  flags=0x80, payload=payload)
    fields.update(overrides)
    return build_packet(**fields)


class Transport:
    def __init__(self, clock, response=None):
        self.clock, self.response = clock, response
        self.data = bytearray()
        self.writes = []
    def reset_input_buffer(self):
        self.data.clear()
    def write(self, packet):
        request = parse_packet(packet)
        self.writes.append(request)
        if self.response:
            self.data.extend(self.response(request))
        return len(packet)
    def read(self, size):
        if not self.data:
            self.clock.now += .03
        value = bytes(self.data[:size])
        del self.data[:size]
        return value


def document(version='01.07.0200', model='WA140'):
    return f'<dji><device id="{model}"><firmware formal="{version}"></firmware></device></dji>'.encode()


class FirmwareIdentityTests(unittest.TestCase):
    def test_spark_single_reply_pages_contain_identity_after_binary_preamble(self):
        xml = (b'<device id="wm100"><firmware formal="01.00.1000">'
               b'<release version="01.00.1000" antirollback="1" antirollback_ext="cn:3"/>')
        data = bytes(480) + xml + bytes(256)
        def response(request):
            if request["cmd_id"] != 0x4f or request["receiver_index"] != 2:
                return b""
            offset = int.from_bytes(request["payload"][1:5], "little")
            page = data[offset:offset + 256]
            header = b"\x00" + len(page).to_bytes(4, "little") + (len(data)-offset-len(page)).to_bytes(4, "little")
            return reply(request, header + page)
        t = Transport(self.clock, response)
        result = read_firmware_identity(t, expected_model="WM100A", timeout=1.2)
        self.assertEqual((result["firmware_version"], result["arb_version"]), ("01.00.1000", 1))
        self.assertEqual([r["payload"][1:5] for r in t.writes if r["cmd_id"] == 0x4f],
                         [offset.to_bytes(4, "little") for offset in (0, 256, 512)])

    def test_release_arb_after_version_and_zero_are_preserved(self):
        for attr, expected in ((b'antirollback="0"', 0), (b'antirollback_ext="cn:3"', 3)):
            def response(request):
                if request["cmd_id"] != 0x4f:
                    return b""
                part = b'<device id="WA140"><firmware formal="01.02.0001">'
                end = b'<release version="01.02.0001" ' + attr + b'/></firmware></device>'
                return reply(request, part) + reply(request, end)
            result, _ = self.run_query(response)
            self.assertEqual(result["arb_version"], expected)
            self.assertEqual(result["firmware_version"], "01.02.0001")

    def test_split_release_tag_reads_only_a_complete_matching_arb_attribute(self):
        for tag, level in ((b'<release version="01.02.0001" antirollback="1" ', 1),
                           (b'<release version="01.02.0001" antirollback="1', None),
                           (b'<release version="01.02.9999" antirollback="1" ', None),
                           (b'<release version="01.02.0001" antirollback_ext="cn:3" ', None)):
            def response(request):
                if request["cmd_id"] != 0x4f:
                    return b""
                return reply(request, b'<device id="WA140"><firmware formal="01.02.0001">' + tag)
            with self.subTest(tag=tag):
                result, _ = self.run_query(response)
                self.assertEqual(result.get("arb_version"), level)

    def test_spark_xml_and_detected_model_use_the_same_profile(self):
        self.assertEqual(parse_firmware_block(document("01.00.1000", "wm100"), expected_model="WM100A"), "01.00.1000")
        with self.assertRaises(ValueError):
            parse_firmware_block(document("01.00.1000", "wm100"), expected_model="WM162")

    def test_aircraft_serial_uses_flight_controller_fallback(self):
        from drone_service.identity import read_aircraft_serial
        def response(request):
            if request["cmd_id"] == 1:
                foreign = reply(request, b"\x00\x00WRONGCOMPONENT00", sender=4)
                return foreign + reply(request, b"\x00\x00FC123456789012" + bytes(15))
            return reply(request, b"\xe0")
        t = Transport(self.clock, response)
        self.assertEqual(read_aircraft_serial(t, timeout=3), "FC123456789012")
        self.assertEqual(t.writes[-1]["receiver"], 3)

    def setUp(self):
        self.clock = Clock()
        self.clock_patch = patch('drone_service.firmware_identity.time.monotonic', self.clock)
        self.clock_patch.start()
        self.addCleanup(self.clock_patch.stop)

    def run_query(self, response, **kwargs):
        transport = Transport(self.clock, response)
        result = read_firmware_identity(transport, expected_model='WA140', usb_pid=0x0020, **kwargs)
        return result, transport

    def test_package_version_is_read_from_formal_and_only_read_commands_are_sent(self):
        result, transport = self.run_query(lambda r: reply(r, document()) if r['cmd_id'] == 0x4f else reply(r, b'WA140 AC Ver.06'))
        self.assertEqual(result['firmware_version'], '01.07.0200')
        self.assertEqual(result['firmware_status'], 'read')
        self.assertEqual(result['firmware_source'], FIRMWARE_SOURCE)
        self.assertEqual(result['firmware_components'], [])
        self.assertIsNotNone(datetime.fromisoformat(result['firmware_observed_at']).tzinfo)
        self.assertEqual([r['cmd_id'] for r in transport.writes], [1, 0x4f])
        self.assertTrue(all((r['cmd_set'], r['receiver'], r['receiver_index']) == (0, 8, 2) for r in transport.writes))

    def test_component_reply_is_never_presented_as_aggregate_firmware(self):
        result, _ = self.run_query(lambda r: reply(r, b'WA140 AC Ver.06 01.02.03.04') if r['cmd_id'] == 1 else b'')
        self.assertEqual(result['firmware_status'], 'unavailable')
        self.assertIsNone(result['firmware_version'])
        self.assertIsNone(result['firmware_source'])

    def test_out_of_order_source_chunks_are_joined_without_losing_formal_attribute(self):
        content = document()
        cut = content.index(b'01.07') + 4
        def response(r):
            if r['cmd_id'] != 0x4f:
                return b''
            chunks = [(1, content[cut:]), (0, content[:cut])]
            return b''.join(reply(r, b'\x00\x00\x01\x00\x00\x80' + bytes([i, 0, 0]) + data) for i, data in chunks)
        result, _ = self.run_query(response)
        self.assertEqual(result['firmware_version'], '01.07.0200')

    def test_missing_chunk_is_not_joined_to_fabricate_a_version(self):
        def response(r):
            if r['cmd_id'] != 0x4f:
                return b''
            chunks = [(0, b'<firmware formal="01.'), (2, b'07.0200"></firmware>')]
            return b''.join(reply(r, b'\x00\x00\x01\x00\x00\x80' + bytes([i, 0, 0]) + data) for i, data in chunks)
        result, _ = self.run_query(response)
        self.assertIsNone(result['firmware_version'])

    def test_unrelated_sequence_addresses_and_bad_crc_are_ignored(self):
        def response(r):
            if r['cmd_id'] != 0x4f:
                return b''
            corrupt = bytearray(reply(r, document('99.99.9999')))
            corrupt[-1] ^= 1
            return (reply(r, document('88.88.8888'), seq=r['seq'] + 1)
                    + reply(r, document('77.77.7777'), sender_index=7)
                    + bytes(corrupt) + reply(r, document()))
        result, _ = self.run_query(response)
        self.assertEqual(result['firmware_version'], '01.07.0200')

    def test_different_device_id_is_explicit_error_not_a_version(self):
        result, _ = self.run_query(lambda r: reply(r, document(model='WM162')) if r['cmd_id'] == 0x4f else b'')
        self.assertEqual(result['firmware_status'], 'error')
        self.assertIsNone(result['firmware_version'])
        self.assertIn('different', result['firmware_diagnostics'][-1])

    def test_conflicting_chunks_are_rejected(self):
        def response(r):
            if r['cmd_id'] != 0x4f:
                return b''
            prefix = b'\x00\x00\x01\x00\x00\x80\x00\x00\x00'
            return reply(r, prefix + b'<firmware formal="01.') + reply(r, prefix + b'<firmware formal="02.')
        result, _ = self.run_query(response)
        self.assertEqual(result['firmware_status'], 'error')
        self.assertIn('Conflicting', result['firmware_diagnostics'][-1])

    def test_no_response_has_bounded_total_deadline_across_all_source_routes(self):
        transport = Transport(self.clock)
        result = read_firmware_identity(transport, expected_model='WM231', timeout=1.2)
        self.assertEqual(result['firmware_status'], 'unavailable')
        self.assertLessEqual(self.clock.now, 1.3)
        self.assertTrue(all(r['cmd_id'] in {1, 0x4f} for r in transport.writes))

    def test_short_write_or_disconnect_is_reported_without_firmware(self):
        for replacement in (lambda data: 1, lambda data: (_ for _ in ()).throw(OSError('disconnected'))):
            with self.subTest(replacement=replacement):
                transport = Transport(self.clock)
                transport.write = replacement
                result = read_firmware_identity(transport)
                self.assertEqual(result['firmware_status'], 'error')
                self.assertIsNone(result['firmware_version'])

    def test_oversized_stream_is_bounded(self):
        result, _ = self.run_query(lambda r: b''.join(reply(r, b'x' * 900) for _ in range(80)) if r['cmd_id'] == 0x4f else b'')
        self.assertEqual(result['firmware_status'], 'error')
        self.assertIn('limit', result['firmware_diagnostics'][-1])

    def test_parser_does_not_infer_release_or_filename_versions(self):
        self.assertIsNone(parse_firmware_block(b'<release version="01.02.0300"/> wm162_01.00.0100.sig'))
        with self.assertRaisesRegex(ValueError, 'conflicting'):
            parse_firmware_block(document('01.02.0300') + document('01.02.0400'))
        with self.assertRaises(ValueError):
            parse_firmware_block(b'<firmware formal="&entity;"/>')

    def test_invalid_timeout_rejects_before_io_and_pid_is_not_model_inference(self):
        for timeout in (0, -1, math.nan, math.inf):
            transport = Transport(self.clock)
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                read_firmware_identity(transport, timeout=timeout)
            self.assertFalse(transport.writes)
        self.assertIsNone(endpoint_usb_pid(Endpoint('serial', 'COM1', 'test')))
        self.assertEqual(endpoint_usb_pid(Endpoint('libusb', 'usb:2ca3:0020:1:2:1:0:01:81', 'test')), 0x0020)


if __name__ == '__main__':
    unittest.main()
