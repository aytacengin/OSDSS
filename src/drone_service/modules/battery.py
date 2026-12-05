"""Battery diagnostics domain; battery/controller adapters are not implemented."""
from ..module import Module, Operation

MODULE = Module("battery", "Battery management", (
    Operation("read_info", "Read battery identity, cycle count and capacity"),
    Operation("read_cells", "Read cell voltages and temperatures"),
    Operation("read_health", "Read reported health and fault states"),
    Operation("export_report", "Export a battery diagnostic report"),
))
