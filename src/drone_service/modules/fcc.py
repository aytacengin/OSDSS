"""Radio-region configuration research; no firmware patch implementation."""
from ..module import Module, Operation

MODULE = Module("fcc", "FCC and radio-region configuration", (
    Operation("inspect", "Inspect documented radio-region settings"),
    Operation("configure", "Configure supported radio settings within applicable limits", changes_device=True),
))
