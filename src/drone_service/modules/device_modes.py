"""Model-specific operating modes; definitions, not command implementations."""

from ..module import Module, Operation

MODULE = Module("device_modes", "Device modes", (
    Operation("read_mode", "Observe the current device operating mode"),
    Operation("enter_factory", "Enter a supported factory/service mode", changes_device=True),
    Operation("exit_factory", "Return from factory/service mode to normal operation", changes_device=True),
))
