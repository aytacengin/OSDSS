"""Gimbal error diagnosis and post-repair clearing."""
from ..module import Module, Operation

MODULE = Module("gimbal_errors", "Gimbal error handling", (
    Operation("read", "Read and explain gimbal error information"),
    Operation("clear_after_repair", "Clear eligible errors after verified repair", changes_device=True),
))
