"""Gimbal calibration domain. Hardware implementation pending."""
from ..module import Module, Operation

MODULE = Module("gimbal_calibration", "Gimbal calibration", (
    Operation("calibrate", "Model-specific gimbal calibration", changes_device=True),
))
