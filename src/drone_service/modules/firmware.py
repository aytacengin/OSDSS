"""Firmware information and documented update workflows."""
from ..module import Module, Operation

MODULE = Module("firmware", "Firmware servicing", (
    Operation("read_version", "Read installed firmware version"),
    Operation("update", "Install a supported original firmware package", changes_device=True),
))
