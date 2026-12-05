"""Air 2 / WM231 camera identification, extracted from the desktop reference.

Source: Moduller/CamHata/air2_direct_factory.py, read_camera_serial and
packaged_camera_serial. The image input for this model is factory.img.
Adaptation: package-local imports, English errors and timeout/write validation.
No recovery, loader, image personalization or partition-writing code is included.
"""

import re
import time
from pathlib import Path

from .protocol import Dev, build_packet, parse_packet
from .transport import CameraReadTransport, read_packet, validate_timeout

MODEL_CODE = "WM231"
IMAGE_NAME = "factory.img"
AIR2_CAMERA_RE = re.compile(rb"(?<![A-Z0-9])(1TCL[A-Z0-9]{10})(?![A-Z0-9])")


def read_camera_serial(transport: CameraReadTransport, timeout: float = 6.0) -> str:
    """Query an already-open Air 2 connection, with up to three attempts.

    timeout applies per attempt, as in the reference. The caller must select and
    verify the aircraft; a serial prefix alone does not authenticate its model.
    The function leaves the supplied connection open.
    """
    timeout = validate_timeout(timeout)
    packet = build_packet(
        sender=Dev.PC, sender_index=1, receiver=0x01, receiver_index=0,
        cmd_set=0x02, cmd_id=0xB5, payload=b"\x00\x00\x00\x00",
        seq=0x66, flags=0x40)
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
            for value in re.findall(rb"1TCL[A-Z0-9]{10}", payload.upper()):
                return value.decode("ascii")
        time.sleep(0.3)
    raise RuntimeError("Air 2 camera serial number was not read.")


def packaged_camera_serial(factory_path: str | Path) -> str:
    """Read the unique reference camera serial value from a local image.

    Does not modify the image or establish firmware/model compatibility.
    Matching serial values may occur more than once, as in the source reader.
    """
    data = Path(factory_path).read_bytes()
    values = {match.group(1) for match in AIR2_CAMERA_RE.finditer(data)}
    if len(values) != 1:
        raise ValueError("Expected one unique Air 2 reference camera serial value.")
    return next(iter(values)).decode("ascii")
