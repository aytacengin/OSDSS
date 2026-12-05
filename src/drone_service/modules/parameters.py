"""Parameter reading and writing have separate device capabilities."""
from ..module import Module, Operation

MODULE = Module("parameters", "Parameter access", (
    Operation("read", "Read documented parameters"),
    Operation("write", "Update explicitly supported parameters", changes_device=True),
))
