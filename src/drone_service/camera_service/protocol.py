"""DUML framing and checksums extracted from DJI Service Tool/duml_protokol.py.

Source functions: crc8, crc16, build_packet, parse_packet and their table builders.
Adaptation: English errors and rejection of invalid encoded packet lengths.
This module only encodes/decodes bytes; it does not send commands or open devices.
"""

import struct

SOF = 0x55


def _make_crc8_table(poly=0x8C):
    table = []
    for index in range(256):
        value = index
        for _ in range(8):
            value = (value >> 1) ^ poly if value & 1 else value >> 1
        table.append(value & 0xFF)
    return table


def _make_crc16_table(poly=0x8408):
    table = []
    for index in range(256):
        value = index
        for _ in range(8):
            value = (value >> 1) ^ poly if value & 1 else value >> 1
        table.append(value & 0xFFFF)
    return table


_CRC8 = _make_crc8_table()
_CRC16 = _make_crc16_table()


def crc8(data: bytes, init: int = 0x77) -> int:
    value = init
    for byte in data:
        value = _CRC8[(value ^ byte) & 0xFF]
    return value & 0xFF


def crc16(data: bytes, seed: int = 0x3692) -> int:
    value = seed
    for byte in data:
        value = (value >> 8) ^ _CRC16[(byte ^ value) & 0xFF]
    return value & 0xFFFF


class Dev:
    """Only the host endpoint needed by the extracted read operations."""

    PC = 0x0A


def build_packet(sender: int, receiver: int, cmd_set: int, cmd_id: int,
                 payload: bytes = b"", seq: int = 0, flags: int = 0,
                 version: int = 1, sender_index: int = 0,
                 receiver_index: int = 0) -> bytes:
    """Encode a frame without communicating with a device."""
    payload = bytes(payload)
    total_len = 13 + len(payload)
    if total_len > 0x3FF:
        raise ValueError("Packet exceeds the 10-bit DUML length limit.")
    header = bytearray(11)
    header[0] = SOF
    header[1] = total_len & 0xFF
    header[2] = ((total_len >> 8) & 3) | ((version & 0x3F) << 2)
    header[3] = crc8(header[:3])
    header[4] = (sender & 0x1F) | ((sender_index & 7) << 5)
    header[5] = (receiver & 0x1F) | ((receiver_index & 7) << 5)
    header[6] = seq & 0xFF
    header[7] = (seq >> 8) & 0xFF
    header[8] = flags & 0xFF
    header[9] = cmd_set & 0xFF
    header[10] = cmd_id & 0xFF
    body = bytes(header) + payload
    return body + struct.pack("<H", crc16(body))


def parse_packet(data: bytes) -> dict:
    """Decode a complete frame and verify both checksums."""
    if len(data) < 13 or data[0] != SOF:
        raise ValueError("Invalid DUML frame start or minimum length.")
    total_len = data[1] | ((data[2] & 3) << 8)
    if not 13 <= total_len <= 0x3FF:
        raise ValueError("Invalid DUML encoded length.")
    if data[3] != crc8(data[:3]):
        raise ValueError("DUML header checksum mismatch.")
    if len(data) < total_len:
        raise ValueError("Incomplete DUML frame.")
    body = data[:total_len - 2]
    if crc16(body) != struct.unpack("<H", data[total_len - 2:total_len])[0]:
        raise ValueError("DUML frame checksum mismatch.")
    return {
        "version": data[2] >> 2,
        "sender": data[4] & 0x1F,
        "sender_index": data[4] >> 5,
        "receiver": data[5] & 0x1F,
        "receiver_index": data[5] >> 5,
        "seq": data[6] | (data[7] << 8),
        "flags": data[8],
        "cmd_set": data[9],
        "cmd_id": data[10],
        "payload": bytes(data[11:total_len - 2]),
    }
