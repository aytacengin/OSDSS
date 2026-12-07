"""Board-document service definitions and local document discovery."""

import re
from pathlib import Path

from ..module import Module, Operation

MODULE = Module("board_schematics", "Board schematics and PCB references", (
    Operation("find_documents", "Find documents mapped to a model and board revision"),
    Operation("inspect_metadata", "Inspect document type and board metadata"),
    Operation("read_document", "Read supported local PCB records or PDF page text"),
    Operation("search_components", "Search decoded component, pin and net names"),
    Operation("export_preview", "Export a local PCB preview to SVG or a PDF page to PNG"),
))


def index_documents(root: str | Path, query: str = "") -> list[dict]:
    """List local PDF/PCB files; board codes are filename hints, not verified mappings."""
    directory = Path(root).resolve(strict=True)
    if not directory.is_dir():
        raise ValueError("The document root must be a directory")
    records = []
    for path in sorted(directory.rglob("*")):
        if path.is_symlink() or path.suffix.lower() not in {".pdf", ".pcb", ".kicad_pcb"} or not path.is_file():
            continue
        if not path.resolve().is_relative_to(directory):
            continue
        relative = path.relative_to(directory).as_posix()
        if query.casefold() not in relative.casefold():
            continue
        match = re.search(r"\b(PP?\d{5,6})(?:\.(\d{2}))?\b", path.stem, re.IGNORECASE)
        records.append({
            "path": relative,
            "format_hint": path.suffix.lower()[1:],
            "size_bytes": path.stat().st_size,
            "board_code_hint": match.group(1).upper() if match else None,
            "revision_hint": match.group(2) if match else None,
            "mapping_status": "unverified",
        })
    return records
