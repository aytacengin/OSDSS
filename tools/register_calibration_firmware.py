"""Register a supplied calibration firmware file without flashing or uploading."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from drone_service.calibration_firmware import FirmwareCatalogError, register_firmware


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--profile", required=True, help="Exact aircraft profile; never inferred from a filename")
    parser.add_argument("--arb", type=int, required=True, help="Maintainer-declared nonnegative ARB value")
    parser.add_argument("--version", required=True)
    parser.add_argument("--catalog", type=Path, default=ROOT / "assets/gimbal-calibration-firmware/catalog.json")
    parser.add_argument("--download-url", help="Existing project release asset URL; required for files >=100 MiB")
    parser.add_argument("--compatibility-source", help="Optional description of the model/ARB declaration source")
    options = parser.parse_args(argv)
    try:
        record = register_firmware(
            options.file, profile_id=options.profile, arb=options.arb, version=options.version,
            catalog_path=options.catalog, download_url=options.download_url,
            compatibility_source=options.compatibility_source,
        )
    except (FirmwareCatalogError, OSError, ValueError) as error:
        parser.exit(1, f"Registration failed: {error}\n")
    print(json.dumps(record.to_dict(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
