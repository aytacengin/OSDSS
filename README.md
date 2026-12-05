# OpenSource Drone Service Software

**Shared knowledge. Repairable drones. Free tools built together.**

[Türkçe](README.tr.md) · [Start contributing](CONTRIBUTING.md) · [Device profiles](docs/device-profiles.md) · [Roadmap](ROADMAP.md) · [Ask a question](https://github.com/aytacengin/opensource-drone-service-software/issues/new/choose)

[![Offline tests](https://github.com/aytacengin/opensource-drone-service-software/actions/workflows/tests.yml/badge.svg)](https://github.com/aytacengin/opensource-drone-service-software/actions/workflows/tests.yml)

An open, community-built **Python library and command-line toolkit** for drone diagnostics and servicing. We want technicians, developers and researchers to share useful knowledge and build tools that everyone can access without a purchase or activation key.

The project grows from the maintainer's existing **DJI Service Tool** work. That project is our primary technical reference. We are organizing the reusable knowledge into independent modules, explicit device profiles and reproducible tests.

## Where we are today

**Foundation stage — no hardware service operation is implemented in this repository yet.**

You can install the Python package, inspect eight model profiles, browse nine module definitions, index local board documents and run offline tests. Module titles and status labels are available in 12 languages. The current commands do not connect to a drone or battery.

Every device operation currently says `planned`. A model appearing in the catalog is **not a compatibility claim**. Existing reference code and historical test results must be reviewed separately before a capability becomes available here.

## One module per service area

| Module | Operations being organized | Current implementation |
| --- | --- | --- |
| `gimbal_calibration` | Model-specific gimbal calibration | Definition only |
| `gimbal_errors` | Read errors; clear eligible errors after repair | Definition only |
| `parameters` | Read parameters; write supported parameters | Definition only |
| `nfz_altitude` | Inspect and configure documented geozone/altitude settings | Research definition |
| `fcc` | Inspect and configure documented radio-region settings | Research definition |
| `vision_tof` | Vision calibration; ToF calibration | Definition only |
| `firmware` | Read version; supported original firmware update workflows | Definition only |
| `board_schematics` | Find schematics, board images and PCB references by model/board revision | Local indexing and filename search available; verified model mappings pending |
| `battery` | Read identity, cell voltages, temperatures, cycles, capacity and health; export reports | Definition only; battery/controller profiles pending |

Configuration work concerns supported, authorized interfaces and applicable operating limits. The current project contains no restriction-bypass, firmware-patching or arbitrary device-command implementation.

## One profile per device

Each model has its own JSON file. Every module and operation is declared explicitly for that model, with its status, exact verified firmware versions and test evidence.

Initial profiles: **Mavic Air 2, Air 2S, Air 3, Air 3S, Mini 3, Mini 3 Pro, Mini 4 Pro and Mavic 3.** Model names and internal codes are reference metadata, not a substitute for identifying a physical device.

```text
src/drone_service/
├── profiles/           # One JSON file for each model
├── modules/            # Independent service domains
├── locales/            # Module/status labels in 12 languages
├── catalog.py          # Module registry
├── profiles.py         # Profile loading and validation
└── __main__.py         # Offline catalog commands
tests/                  # Tests that run without a drone
docs/                   # Testing, architecture and contributor guides
```

Reading a parameter does not establish support for writing it. Vision calibration does not establish ToF calibration support. A result on one firmware or model does not automatically apply to another.

## Try the foundation

Requirements: **Python 3.11 or newer and Git**. No drone, USB driver or external service is required for the current catalog.

```bash
git clone https://github.com/aytacengin/opensource-drone-service-software.git
cd opensource-drone-service-software
python -m venv .venv
```

Activate the environment using `.venv\Scripts\activate` on Windows Command Prompt, or `source .venv/bin/activate` on Linux/macOS. In PowerShell you can call `.venv\Scripts\python.exe` directly in place of `python` below.

```bash
python -m pip install -e .
python -m drone_service profiles
python -m drone_service modules
python -m drone_service profile mini-3-pro
python -m drone_service check-profiles
python -m drone_service --language tr modules
python -m unittest discover -s tests -v
```

Use it from Python:

```python
from drone_service import load_profile

device = load_profile("mini-3-pro")
reading = device.capability("parameters", "read")
writing = device.capability("parameters", "write")
print(device.name)
print(reading.status, writing.status)  # planned planned
```

## Help build the first useful modules

For board files, use `python -m drone_service board-index "path/to/collection" --query PP003675`. This searches local filenames and records metadata; it does not decode PCB formats, render PDFs or upload documents. See [Board documents](docs/board-documents.md).

The reference's 12 languages are preserved for catalog labels. Documentation is currently English/Turkish; help, operation descriptions and errors remain English. See [Languages and translation scope](docs/languages.md).

Useful contributions include Python development, device-specific documentation, test fixtures, translations and reviewing existing repair knowledge. You do not need to own a drone to improve the library or its offline tests.

Start with [CONTRIBUTING.md](CONTRIBUTING.md), then look for [`good first issue`](https://github.com/aytacengin/opensource-drone-service-software/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) or [`help wanted`](https://github.com/aytacengin/opensource-drone-service-software/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22). Propose the scope in an issue before investing time in a large change.

**A good first contribution:** improve one model's documentation, add a focused regression test, or help map an existing reference module into the library. Include what you checked and what remains unknown.

## Testing and trust

- GitHub Actions runs the offline suite on Windows and Linux, with Python 3.11 and 3.13.
- Hardware testing is performed by contributors on their own devices, using a documented procedure once an implementation exists.
- Test reports identify the model, firmware, code revision, operation and actual result.
- A passing offline check does not certify a hardware operation. See [Testing](docs/testing.md).

## Community and licensing

The project is offered free of charge under **[GNU GPL v3](LICENSE)**. Commercial use is allowed under its terms; distribution of modified covered code carries source-sharing obligations. Contributions are voluntary. No guaranteed completion dates or response times are promised.

English and Turkish contributions are welcome. See our [Code of Conduct](CODE_OF_CONDUCT.md), [Support guide](SUPPORT.md) and [Security policy](SECURITY.md).

This is an independent community project and is not affiliated with or endorsed by DJI. Product names identify compatibility targets.
