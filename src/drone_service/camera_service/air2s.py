"""Air 2S / WM232 camera identification, extracted from the desktop reference.

Source: Moduller/CamHata/air2s_direct_cali.py, read_camera_serial and
packaged_camera_serial. The image input for this model is cali.img.
Adaptation: package-local imports, English errors and timeout/write validation.
No recovery, loader, image personalization or partition-writing code is included.
"""

import re
import time
from pathlib import Path

from .protocol import Dev, build_packet, parse_packet
from .transport import CameraReadTransport, read_packet, validate_timeout

MODEL_CODE = "WM232"
IMAGE_NAME = "cali.img"
SERIAL_RE = re.compile(rb"(?<![A-Z0-9])(42UQ[A-Z0-9]{10})(?![A-Z0-9])")


def read_camera_serial(transport: CameraReadTransport, timeout: float = 6.0) -> str:
    """Query an already-open Air 2S connection, with up to three attempts.

    timeout applies per attempt, as in the reference. The caller must select and
    verify the aircraft; a serial prefix alone does not authenticate its model.
    The function leaves the supplied connection open.
    """
    timeout = validate_timeout(timeout)
    packet = build_packet(
        sender=Dev.PC, sender_index=1, receiver=0x01, receiver_index=0,
        cmd_set=0x02, cmd_id=0xB5, payload=b"\x00\x00\x00\x00",
        seq=1, flags=0x40)
    for _attempt in range(3):
        deadline = time.monotonic() + timeout
        try:
            transport.reset_input_buffer()
        except (AttributeError, NotImplementedError):
            pass
        written = transport.write(packet)
        if written is not None and written != len(packet):
            raise OSError("Incomplete camera-identification request write.")
        while time.monotonic() < deadline:
            try:
                info = parse_packet(read_packet(
                    transport, timeout=min(0.8, max(0.1, deadline - time.monotonic()))))
            except (TimeoutError, ValueError):
                continue
            if (info.get("cmd_set"), info.get("cmd_id")) != (0x02, 0xB5):
                continue
            payload = info.get("payload", b"") or b""
            candidates = re.findall(rb"[A-Z0-9]{14}", payload[3:].upper())
            if candidates:
                serial = candidates[0].decode("ascii")
                if serial.startswith("42UQ"):
                    return serial
        time.sleep(0.3)
    raise RuntimeError("Air 2S camera serial number was not read.")


def packaged_camera_serial(cali_path: str | Path) -> str:
    """Read the first reference camera serial from a local image without edits.

    Preserves the reference's streaming scan and does not verify compatibility.
    """
    overlap = b""
    with Path(cali_path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            data = overlap + chunk
            match = SERIAL_RE.search(data)
            if match:
                return match.group(1).decode("ascii")
            overlap = data[-32:]
    raise ValueError("No Air 2S reference camera serial value found.")
