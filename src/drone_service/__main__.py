"""Offline catalog CLI; no USB, serial, networking, or service command dispatch."""

import argparse
import json
import sys
from dataclasses import asdict

from . import MODULES, ProfileError, list_profiles, load_profile
from .localization import SUPPORTED_LANGUAGES, catalog_labels
from .modules.board_schematics import index_documents


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Inspect device profiles and planned service modules (offline).")
    parser.add_argument("--language", choices=SUPPORTED_LANGUAGES, default="en", help="Language for module titles and status labels")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("profiles", help="List registered device profiles")
    commands.add_parser("modules", help="List independent service modules")
    commands.add_parser("check-profiles", help="Validate every device profile")
    boards_parser = commands.add_parser("board-index", help="Index local PDF/PCB filenames; no format decoding")
    boards_parser.add_argument("directory")
    boards_parser.add_argument("--query", default="", help="Case-insensitive filename/path search")
    profile_parser = commands.add_parser("profile", help="Inspect one exact device profile")
    profile_parser.add_argument("id")
    args = parser.parse_args(argv)
    try:
        labels = catalog_labels(args.language)
        if args.command == "modules":
            output = [{**asdict(module), "title": labels["modules"][module.id]} for module in MODULES.values()]
        elif args.command == "profiles":
            output = [{"id": profile.id, "name": profile.name, "model_code": profile.model_code} for profile in list_profiles()]
        elif args.command == "check-profiles":
            output = {"valid_profiles": len(list_profiles()), "scope": "profile schema only; no hardware tests"}
        elif args.command == "board-index":
            output = index_documents(args.directory, args.query)
        else:
            profile = load_profile(args.id)
            output = {
                "id": profile.id, "name": profile.name, "model_code": profile.model_code,
                "module_titles": {key: labels["modules"][key] for key in profile.capabilities},
                "modules": {key: {op: {**asdict(cap), "status_label": labels["statuses"][cap.status]} for op, cap in ops.items()} for key, ops in profile.capabilities.items()},
            }
    except (ValueError, OSError) as error:
        parser.error(str(error))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
