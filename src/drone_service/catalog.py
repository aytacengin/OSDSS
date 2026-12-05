"""Explicit module registry. Profiles cannot import arbitrary implementations."""
from types import MappingProxyType

from .modules import advanced_gimbal_calibration
from .modules import battery, board_schematics, device_modes, fcc, firmware, gimbal_calibration, gimbal_errors
from .modules import nfz_altitude, parameters, vision_tof

MODULES = MappingProxyType({
    module.MODULE.id: module.MODULE
    for module in (
        gimbal_calibration, advanced_gimbal_calibration, gimbal_errors, parameters,
        nfz_altitude, fcc, vision_tof, firmware, board_schematics, battery, device_modes,
    )
})
