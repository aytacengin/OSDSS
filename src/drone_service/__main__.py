"""Offline catalog tools and explicitly selected normal device services."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from . import MODULES, ProfileError, list_profiles, load_profile
from .localization import SUPPORTED_LANGUAGES, catalog_labels
from .modules.board_schematics import index_documents
from .profiles import reference_catalog
from .board_documents import read_document
from .pdf_reader import render_pdf
from .board_preview import render_board
from .service_cli import add_parser as add_service_parser, dispatch as service_dispatch, json_value


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Inspect DJI aircraft profiles, local files and normal service tools.")
    parser.add_argument("--language", choices=SUPPORTED_LANGUAGES, default="en", help="Language for module titles and status labels")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("profiles", help="List registered device profiles")
    commands.add_parser("modules", help="List independent service modules")
    commands.add_parser("check-profiles", help="Validate every device profile")
    commands.add_parser("references", help="Inspect reference provenance; no hardware support claim")
    matrix_parser = commands.add_parser("matrix", help="Compare operation and reference status across models")
    matrix_parser.add_argument("module", choices=MODULES)
    boards_parser = commands.add_parser("board-index", help="Index local PDF/PCB filenames; no format decoding")
    boards_parser.add_argument("directory")
    boards_parser.add_argument("--query", default="", help="Case-insensitive filename/path search")
    reader_parser = commands.add_parser("board-read", help="Read local XZZ or KiCad v4 PCB records, or one PDF page")
    reader_parser.add_argument("path")
    reader_parser.add_argument("--page", type=int, default=1, help="PDF page number, starting at 1")
    reader_parser.add_argument("--query", default="", help="Search component/net/pin names or PDF text")
    reader_parser.add_argument("--geometry", action="store_true", help="Include decoded PCB geometry records")
    render_parser = commands.add_parser("board-render", help="Export a local PCB to SVG or a PDF page to PNG")
    render_parser.add_argument("path")
    render_parser.add_argument("output")
    render_parser.add_argument("--page", type=int, default=1)
    render_parser.add_argument("--scale", type=float, default=2.0, help="PDF raster scale")
    render_parser.add_argument("--query", default="", help="Highlight PCB components or nets")
    profile_parser = commands.add_parser("profile", help="Inspect one exact device profile")
    profile_parser.add_argument("id")
    add_service_parser(commands)
    args = parser.parse_args(argv)
    exit_code = 0
    try:
        labels = catalog_labels(args.language)
        if args.command == "service":
            output, exit_code = service_dispatch(args)
        elif args.command == "modules":
            output = [{**asdict(module), "title": labels["modules"][module.id]} for module in MODULES.values()]
        elif args.command == "profiles":
            output = [{"id": profile.id, "name": profile.name, "model_code": profile.model_code,
                       "manufacturer": profile.manufacturer, "device_kind": profile.device_kind} for profile in list_profiles()]
        elif args.command == "check-profiles":
            output = {"valid_profiles": len(list_profiles()), "scope": "profile schema only; no hardware tests"}
        elif args.command == "board-index":
            output = index_documents(args.directory, args.query)
        elif args.command == "board-read":
            output = read_document(args.path, page=args.page, query=args.query, include_geometry=args.geometry)
        elif args.command == "board-render":
            suffix = Path(args.path).suffix.lower()
            if suffix in {".pcb", ".kicad_pcb"}:
                if args.page != 1 or args.scale != 2.0:
                    raise ValueError("Page and scale options apply only to PDF rendering")
                output = render_board(args.path, args.output, query=args.query)
            elif suffix == ".pdf":
                if args.query:
                    raise ValueError("Render query highlights apply only to PCB files")
                output = render_pdf(args.path, args.output, page=args.page, scale=args.scale)
            else:
                raise ValueError("Rendering supports .pcb or .kicad_pcb to .svg and .pdf to .png")
        elif args.command == "references":
            output = reference_catalog()
        elif args.command == "matrix":
            output = [
                {"profile": profile.id, "model_code": profile.model_code, "module": args.module,
                 "operation": operation, "status": cap.status,
                 "status_label": labels["statuses"][cap.status],
                 "reference_state": cap.reference.state, "required_mode": cap.required_mode}
                for profile in list_profiles()
                for operation, cap in profile.capabilities[args.module].items()
            ]
        else:
            profile = load_profile(args.id)
            output = {
                "id": profile.id, "name": profile.name, "model_code": profile.model_code,
                "manufacturer": profile.manufacturer, "device_kind": profile.device_kind,
                "reference_source_ids": profile.reference_source_ids,
                "transport_hints": profile.transport_hints,
                "module_titles": {key: labels["modules"][key] for key in profile.capabilities},
                "modules": {key: {op: {**asdict(cap), "status_label": labels["statuses"][cap.status]} for op, cap in ops.items()} for key, ops in profile.capabilities.items()},
            }
    except (ValueError, OSError, RuntimeError, ImportError) as error:
        parser.error(str(error))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(output, indent=2, ensure_ascii=False, default=json_value))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
