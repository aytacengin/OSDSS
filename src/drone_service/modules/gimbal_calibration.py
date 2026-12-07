"""Model-specific gimbal operations."""
from ..module import Module, Operation

MODULE = Module("gimbal_calibration", "Gimbal Operations", (
    Operation("calibrate", "Model-specific gimbal calibration", changes_device=True),
))
