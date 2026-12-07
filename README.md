# OpenSource Drone Service Software (OSDSS)

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/README.ar.md)

</div>

Alpha.5 adds the shared OSDSS drone icon to both Windows executables, window titles and taskbar entries. The original SVG, PNG and multi-resolution ICO live in `assets/branding`; the application still has 12 UI languages and documentation has five.


<div dir="ltr">

```text
  ___  ____  ____  ____  ____
 / _ \/ ___||  _ \/ ___|/ ___|
| | | \___ \| | | \___ \___ \
| |_| |___) | |_| |___) |___) |
 \___/|____/|____/|____/|____/

 DJI DRONE SERVICE / OPEN SOURCE
```

</div>

**Current focus: DJI drones. Controllers and other brands are outside the current scope.**

**Shared knowledge. Repairable drones. Free tools built together.**


| Aircraft code profiles | Independent modules | Catalog-label languages |
| --- | --- | --- |
| **59** reference records | **11** service modules | **12** languages |

[All model records](docs/model-matrix.md) · [Connection architecture](docs/architecture.md) · [Advanced gimbal reference](docs/advanced-gimbal.md) · [Board reader](docs/board-documents.md)

[Start contributing](CONTRIBUTING.md) · [Device profiles](docs/device-profiles.md) · [Roadmap](ROADMAP.md) · [Ask a question](https://github.com/aytacengin/OSDSS/issues/new/choose)

[![Offline tests](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml/badge.svg)](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml)

An open, community-built **Python library and command-line toolkit** for drone diagnostics and servicing. We want technicians, developers and researchers to share useful knowledge and build tools that everyone can access without a purchase or activation key.

The project grows from the maintainer's existing **DJI Service Tool** work. That project is our primary technical reference. We are organizing the reusable knowledge into independent modules, explicit device profiles and reproducible tests.

The PCB module provides a model selector, separate PCB and PDF tabs, and an embedded viewer for 48 supplied files (29 PCB, 19 PDF). Model selection filters documents only; it does not change the connected aircraft’s service profile. Local-file opening and PDF paging remain available. Folder labels are source-collection hints; board-revision compatibility is not verified. [Library and files](assets/board-library/README.md)


Persistent local operation logs, automatic diagnostic reporting and a GitHub source-revision check are available through Logs and updates. Installed firmware is recorded only when actually read; the central receiver was deployed on 2026-12-06. [Diagnostics and update checks](docs/diagnostics.md). The production desktop client requires registration and automatic reporting to improve the system and investigate service errors. The first screen explains the computer/location and diagnostic fields sent to djiservicetool.com; completing registration accepts the current notice. You can exit instead. Service tools become available after local acceptance, including offline use while reports wait for a connection. Country and city lists work offline. Türkiye lists only its 81 provinces, without districts or neighbourhoods; other countries retain their existing dataset coverage.

The main window’s registration card shows the saved computer name, country/city and local registration status. Edit reopens the form, and saving refreshes the card. Registration complete means the current notice has been accepted locally; it is not confirmation of server delivery.

<!-- usb-bridge:start -->
## USB Bridge

The technician uses USB Bridge inside the main OSDSS service application. The customer downloads and opens the single **`customer.exe`** file to start the compact connection wizard. It includes its required application components and supports 12 interface languages. USB support preparation remains an explicit step; Windows administrator approval or a restart may be required.

The configured customer download address is [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). GitHub Releases hosts the EXE and corresponding source artifacts. See the [USB Bridge guide](docs/usb-bridge.md) for website deployment and validation.

The customer connects the drone, prepares USB support, sends the temporary connection code and approves the matching technician request. All USB devices reported by USB Nexus are listed without a DJI vendor filter. Select a device explicitly even when only one is present; refresh the list after reconnecting. Only the selected device is shared with the approved technician.

OSDSS manages setup of its bundled USB components after an explicit action; Windows administrator approval or a restart may be required. USB Nexus supplies the paired USB transport, and Cloudflare supplies the temporary Internet tunnel. Both OSDSS modes have 12 interface languages; GitHub documentation has five. Connection success does not establish drone-service success or model/firmware compatibility.

[USB Bridge setup and source build](docs/usb-bridge.md) · [Test downloads](https://github.com/aytacengin/OSDSS/releases)
On the technician computer, refresh the service workspace's connections, select the intended COM or USB/LibUSB endpoint and choose **Connect**. Only that selected endpoint is queried. A **Verified remote connection** label requires supporting bridge-origin evidence; manual selection alone is insufficient, and an unverified origin is shown as **Source not verified**. Losing the connection never switches the target to another device.

Advanced calibration still requires the separate existing controller relay at `127.0.0.1:40007`; selecting a COM/LibUSB connection or using USB Bridge does not create that relay. Flashing or a mode change can alter the USB PID, interface or COM locator. Automatic continuation across those changes is not promised: refresh the list, select the returned connection explicitly and check its identity before a further operation. Remote transport availability does not establish that every service module works remotely or that a model/firmware combination is hardware-verified.
<!-- usb-bridge:end -->


## Reference interface

The Python/PySide6 interface has **12 UI languages, 59 aircraft-code profiles for identification and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented.

The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement. `--demo` keeps four offline fixtures; screenshot and self-check modes do not probe hardware.

The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for WM231/WM232/WM162/WA140, and center the WM162 gimbal. These operations are experimental; no model/firmware combination is hardware-verified in OSDSS.

Experimental classic Joint/Linear calibration is callable for WM231, WM232, WM162 and WA140 with motion confirmation. Its final result reports completed observation, not verified calibration; no terminal calibration-success evidence is available.

The embedded Firmware panel lists packages for the selected aircraft and ARB level, with Download and Flash actions. The normal transfer engine supports four experimental trial profiles (WM231/WM232/WM162/WA140) and reports transfer, installation and version verification separately. Offline tests do not establish hardware compatibility. The runtime checks the actual aircraft model before transfer; ARB remains a user declaration, and transfer alone does not count as successful installation.

[![Light gray and turquoise reference interface](examples/reference-ui/preview-en.png)](examples/reference-ui/README.md)

[Interface guide](examples/reference-ui/README.md). A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration.

## Where we are today

**Experimental normal services are implemented:** serial/COM and LibUSB connections, model reading, parameter operations and narrowly scoped gimbal centering. Parameter CLI actions currently cover `WM231`, `WM232`, `WM162` and `WA140`; centering is limited to the `WM162` reference test context. [Service commands and API](docs/normal-services.md).

The `transport` extra now includes `libusb-package` as a fallback after existing PyUSB system backends. A separate Google Platform-Tools 33.0.3 Windows x86 fastboot bundle is available with companion DLLs and original notices. Neither installs OS USB drivers or completes 10016 repair; Air reference files, including `libusbex.exe`, are available separately; an OSDSS execution adapter is not implemented. [Air helper files and details](assets/tools/windows-x86/air-camera-service/README.md). [Fastboot files](assets/tools/windows-x86/fastboot/README.md) · [Normal-service guide](docs/normal-services.md).

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](docs/advanced-gimbal.md).

**Air 2 / Air 2S files and code:** model-specific reference image downloads and read-only camera identification helpers are available. Air 2 (`WM231`) uses the `factory.img` reference; Air 2S (`WM232`) uses `cali.img`. These are not a complete 10016 repair. [Downloads and API](docs/air-camera-files.md).

Camera-service downloads now use four device folders under `assets/camera-service`: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` and `dji-mini-4-pro/`. Air folders contain their separate `factory.img` / `cali.img` archives and the same 163,840-byte `e1e-bootarea.img.pro.enc` boot/recovery reference. Mini folders contain model-specific JSON templates `mini3p.cali` / `mini4p.cali`, not E1E boot images. These are reference assets; no automatic 10016 repair or hardware compatibility is established.

Mini 3 Pro (`WM162`) and Mini 4 Pro (`WA140`) also have separate, unchanged `.sig` firmware downloads in the `camera-service-firmware-v1` release. These files are larger than 100 MiB and are not included by `git clone` or Download ZIP. They are not E1E images or a complete 10016 repair; file identity does not establish manufacturer-signature authenticity or hardware compatibility.

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.md)

The Python package also provides 59 aircraft-code profiles, 11 module definitions, local board tools and offline tests. Module titles and status labels are available in 12 languages. Catalog and board commands work offline; explicit `service` commands can connect to the selected aircraft.

Implemented operations are marked `experimental` within their declared scope; other operations remain `planned` or `unsupported`. None is hardware-verified in OSDSS. A model appearing in the catalog is **not a compatibility claim**, and complete 10016 repair remains unimplemented.

## One module per service area

| Module | Operations being organized | Current implementation |
| --- | --- | --- |
| `gimbal_calibration` | Model-specific gimbal calibration | Experimental WM162 centering and classic Joint/Linear observation for four trial profiles; calibration completion is not verified |
| `advanced_gimbal_calibration` | Multi-stage calibration and progress; stop monitoring | Experimental Android-derived relay workflow for four CLI trial profiles; device abort remains planned |
| `device_modes` | Observe mode; enter factory mode; return to normal | Per-model declarations/exclusions; hardware implementation pending |
| `gimbal_errors` | Read errors; clear eligible errors after repair | Definition only |
| `parameters` | Read parameters; write supported parameters | Experimental indexed reading, bounded backup and typed numeric writes for four declared profiles |
| `nfz_altitude` | Inspect and configure documented geozone/altitude settings | Research definition |
| `fcc` | Inspect and configure documented radio-region settings | Research definition |
| `vision_tof` | Vision calibration; ToF calibration | Definition only |
| `firmware` | Read version; supported original firmware update workflows | Experimental transfer core and embedded firmware panel for four trial profiles; empty catalog and no hardware verification |
| `board_schematics` | Find schematics, board images and PCB references by model/board revision | Local XZZ PCB reading, search, PDF text, PCB SVG and PDF PNG export; verified model mappings pending |
| `battery` | Read-only CP2112/SBS measurements, cell profiles, JSON/CSV reports, pinout gallery and conditional BMS restart | Experimental TI bq40z50-R2 restart; firmware unavailable in generic SBS readings; no hardware compatibility claim |

Configuration work concerns supported, authorized interfaces and applicable operating limits. The current project contains no restriction-bypass, firmware-patching or arbitrary device-command implementation.

## One profile per device

Each model has its own JSON file. Every module and operation is declared explicitly for that model, with its status, exact verified firmware versions and test evidence.

The catalog contains **59 aircraft code profiles** from the primary and Android references, including legacy alternative codes. These are reference records, not 59 verified supported products. See the [complete model matrix and unresolved code differences](docs/model-matrix.md). Each profile remains separate.

```text
src/drone_service/
├── profiles/           # One JSON file for each model
├── modules/            # Independent service modules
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
git clone https://github.com/aytacengin/OSDSS.git
cd OSDSS
python -m venv .venv
```

Activate the environment using `.venv\Scripts\activate` on Windows Command Prompt, or `source .venv/bin/activate` on Linux/macOS. In PowerShell you can call `.venv\Scripts\python.exe` directly in place of `python` below.

```bash
python -m pip install -e ".[boards]"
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
print(reading.status, writing.status)  # experimental experimental
```

## Help build the first useful modules

For board files, use `python -m drone_service board-index "path/to/collection" --query PP003675`. This searches local filenames. Use `board-read` to inspect supported XZZ PCB components/pins/nets or a PDF page, and `board-render` to export a PCB view as SVG or a PDF page as PNG. Reading stays local; model/board mappings still need verification. See [Board documents](docs/board-documents.md).

The reference's 12 languages are preserved for catalog labels. This introduction is available in English, Turkish, Simplified Chinese, Hindi and Arabic. All maintained documentation pages and issue forms now have English, Turkish, Simplified Chinese, Hindi and Arabic versions. CLI help, operation descriptions and errors remain English. See [Languages and translation scope](docs/languages.md).

Useful contributions include Python development, device-specific documentation, test fixtures, translations and reviewing existing repair knowledge. You do not need to own a drone to improve the library or its offline tests.

Start with [CONTRIBUTING.md](CONTRIBUTING.md), then look for [`good first issue`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) or [`help wanted`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22). Propose the scope in an issue before investing time in a large change.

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

[10016 camera-repair references by model](docs/error-10016.md).

The Battery panel now reads a selected CP2112 adapter through standard SBS: 32 fields, with four cell-register reads only under an explicitly selected chip/reference profile. It reports actual values, unavailable fields and read errors, with local JSON/CSV exports and five original battery pinout images. Derived ratios and cell differences are measurements, not health verdicts; firmware remains unavailable in generic SBS readings and hardware compatibility is unverified. [Battery guide](docs/battery-service.md).

A separate experimental restart is available only with `bq40z50`, explicit confirmation, a fresh matching TI bq40z50-R2 identity/firmware check and existing UNSEALED/FULL ACCESS service access. Sealed, unknown or unsupported states receive no restart request. One request is sent without automatic retries; transport acknowledgment does not prove restart (`unverified` or `unknown`). There is no Unseal, PF clearing or key-transfer flow. Testing is simulated, not hardware validation or general DJI battery support; self-reported identity cannot distinguish custom firmware.

The four-tab Battery panel includes status flags, derived measurements, JSON/CSV export, the last 200 manual readings in the current session, five model diagrams and the original CP2112 schematic. Changing adapter/profile clears the history.

The connection guide separates eight variants’ manufacturer voltage specifications from external power-supply settings, which remain unverified.
