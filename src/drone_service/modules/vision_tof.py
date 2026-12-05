"""Vision and ToF calibrations are separate operations in one module."""
from ..module import Module, Operation

MODULE = Module("vision_tof", "Vision and ToF calibration", (
    Operation("calibrate_vision", "Model-specific vision sensor calibration", changes_device=True),
    Operation("calibrate_tof", "Model-specific time-of-flight sensor calibration", changes_device=True),
))
