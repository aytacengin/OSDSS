"""Local document reader dispatch and component/net search."""

from pathlib import Path

from .pdf_reader import read_pdf


def select_linked_records(board: dict, query: str) -> dict:
    """Select matching components/nets/pins and preserve their linked records."""
    wanted = query.casefold().strip()
    if not wanted:
        return board
    component_ids = {item["id"] for item in board["components"] if wanted in str(item.get("reference", "")).casefold()}
    net_ids = {item["id"] for item in board["nets"] if wanted in str(item.get("name", "")).casefold()}
    pins = [item for item in board["pins"]
            if item.get("component_id") in component_ids or item.get("net_id") in net_ids
            or wanted in str(item.get("name", "")).casefold()]
    component_ids.update(item.get("component_id") for item in pins)
    net_ids.update(item.get("net_id") for item in pins)
    return {**board, "components": [item for item in board["components"] if item["id"] in component_ids],
            "pins": pins, "nets": [item for item in board["nets"] if item["id"] in net_ids],
            "selection": {"query": query, "scope": "Matching names and linked records; coverage describes the full source file"}}


def read_document(path: str | Path, *, page: int = 1, query: str = "", include_geometry: bool = False) -> dict:
    source = Path(path)
    if source.suffix.lower() == ".pdf":
        if include_geometry:
            raise ValueError("PCB geometry option does not apply to PDF documents")
        result = read_pdf(source, page=page)
        if query:
            result["text_matches"] = [line for line in result["text"].splitlines() if query.casefold() in line.casefold()]
        return result
    if source.suffix.lower() in {".pcb", ".kicad_pcb"}:
        if page != 1:
            raise ValueError("Page selection applies only to PDFs")
        from .board_reader import read_board
        return select_linked_records(read_board(source, include_geometry=include_geometry), query)
    raise ValueError("Supported local document extensions: .pcb, .kicad_pcb and .pdf")
