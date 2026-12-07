"""Address- and sequence-matched DUML reads on an already open connection."""
import time

from .camera_service.protocol import build_packet, parse_packet
from .camera_service.transport import read_packet


def send_common_query(transport, route, command, sequence, payload):
    sender, sender_index, receiver, receiver_index = route
    frame = build_packet(sender=sender, sender_index=sender_index,
                         receiver=receiver, receiver_index=receiver_index,
                         cmd_set=0, cmd_id=command, seq=sequence,
                         flags=0x40, payload=payload)
    written = transport.write(frame)
    if written is not None and written != len(frame):
        raise OSError("Incomplete device query write")


def read_common_reply(transport, route, command, sequence, deadline):
    sender, sender_index, receiver, receiver_index = route
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            decoded = parse_packet(read_packet(transport, timeout=min(.15, remaining)))
        except (ValueError, TimeoutError):
            continue
        if ((decoded["cmd_set"], decoded["cmd_id"], decoded["seq"]) != (0, command, sequence)
                or (decoded["sender"], decoded["sender_index"]) != (receiver, receiver_index)
                or (decoded["receiver"], decoded["receiver_index"]) != (sender, sender_index)):
            continue
        return decoded["payload"]
    return None
