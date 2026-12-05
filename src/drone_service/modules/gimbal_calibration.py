"""Separate model-specific calibration and zero-point centering operations."""
from ..module import Module, Operation

MODULE = Module("gimbal_calibration", "Gimbal calibration", (
    Operation("calibrate", "Model-specific gimbal calibration", changes_device=True),
    Operation("center", "Zero-point gimbal centering; separate from full calibration", changes_device=True),
))
