"""Advanced multi-stage gimbal calibration, separate from standard calibration.

An experimental Python engine is adapted from the Android reference workflow.
Position changes are procedure stages, not independent model capabilities.
"""

from ..module import Module, Operation

MODULE = Module("advanced_gimbal_calibration", "Advanced gimbal calibration", (
    Operation("calibrate", "Run a reviewed model-specific multi-stage calibration", changes_device=True),
    Operation("observe_progress", "Observe calibration stages and terminal outcome"),
    Operation("cancel", "Request cancellation; independently confirm whether the device stopped", changes_device=True),
))
