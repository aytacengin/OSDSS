"""NFZ and altitude configuration research; no bypass implementation."""
from ..module import Module, Operation

MODULE = Module("nfz_altitude", "NFZ and altitude configuration", (
    Operation("inspect", "Inspect documented geozone and altitude settings"),
    Operation("configure", "Configure settings through supported authorized interfaces", changes_device=True),
))
