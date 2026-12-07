# Reference interface and experimental services

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

The Python/PySide6 interface has **12 UI languages, 59 aircraft-code profiles for identification and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented.

The default interface automatically probes connected DJI endpoints with read-only identity queries and matches the 59-profile catalog. It starts without an assumed aircraft; multiple or unknown devices need resolution. The detected endpoint is preselected for service controls, and polling pauses during an operation. Detection does not authorize writes or establish hardware compatibility. `--demo` keeps four offline fixtures; screenshots/self-checks disable hardware probing.


A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration.

Use the locally built `OSDSS-Service-Test-0.1.0-alpha.3-windows-x64.zip`: extract the entire folder and open `OSDSS-Service-Test.exe`. Keep `_internal` and every accompanying file together. The package includes DLLs, `LICENSES/`, `application-source.zip` and `build-manifest.json`; `SHA256SUMS.txt` is generated beside the local ZIP. OS device drivers remain separate.

![Light gray and turquoise reference interface](preview-en.png)

The computer name and location in the registration card are fictional example data.

The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for WM231/WM232/WM162/WA140, and center the WM162 gimbal. These operations are experimental; no model/firmware combination is hardware-verified in OSDSS.

Experimental classic Joint/Linear calibration is callable for WM231, WM232, WM162 and WA140 with motion confirmation. Its final result reports completed observation, not verified calibration; no terminal calibration-success evidence is available.

The embedded Firmware panel lists packages for the selected aircraft and ARB level, with Download and Flash actions. The normal transfer engine supports four experimental trial profiles (WM231/WM232/WM162/WA140) and reports transfer, installation and version verification separately. Offline tests do not establish hardware compatibility.

Open service controls for the detected aircraft and explicitly start the desired operation. Parameter writing still requires the current value and write confirmation; gimbal movement requires confirmation. Service engines retain their model-specific limits and close their operation connections. Technical logs retain their source language.

The PCB module provides a model selector, separate PCB and PDF tabs, and an embedded viewer for 48 supplied files (29 PCB, 19 PDF). Model selection filters documents only; it does not change the connected aircraft’s service profile. Local-file opening and PDF paging remain available. Folder labels are source-collection hints; board-revision compatibility is not verified. [Library and files](../../assets/board-library/README.md)

In the application’s PCB module, successfully opening a file hides the file list to give the document more space. Files shows or hides the list; changing the model or PCB/PDF tab shows it again. Expand view hides the main top bar, service menu and general heading. The board model/type controls, Files and Restore view buttons, and coder footer remain visible; Restore view returns to the normal layout. The PCB canvas uses a light gray background with contrasting component, pin and connection highlights.

Clone or download the repository and run from its root; the example is not included in the Python wheel:

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language en
```

The default language is `tr`. Add `--demo` to disable device service actions and use the sample session. The window and `--language` support `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`.

Save a preview with the same Qt widgets and code. Fonts, operating system and DPI may cause small differences:

```bash
python examples/reference-ui/main.py --screenshot reference-ui-en.png --language en
```

<!-- usb-bridge:start -->
## USB Bridge

The same OSDSS application provides the technician workspace and a compact customer connection mode. Open `OSDSS Customer Mode.cmd` on the customer computer; it starts the same executable with `--customer`. The technician opens USB Bridge in the main workspace. There is no separate `customer.exe` or USB Nexus desktop application to operate.

The customer connects the drone, prepares USB support, sends the temporary connection code and approves the matching technician request. A single DJI USB device is selected automatically; multiple devices require a choice. Only the selected device is shared with the approved technician.

OSDSS manages setup of its bundled USB components after an explicit action; Windows administrator approval or a restart may be required. USB Nexus supplies the paired USB transport, and Cloudflare supplies the temporary Internet tunnel. Both OSDSS modes have 12 interface languages; GitHub documentation has five. Connection success does not establish drone-service success or model/firmware compatibility.

[USB Bridge setup and source build](../../docs/usb-bridge.md) · [Test downloads](https://github.com/aytacengin/OSDSS/releases)
<!-- usb-bridge:end -->

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

The calibration-firmware catalog is initially empty, so there are no package rows to download or flash yet. Refreshing the catalog and downloading files are explicit actions. Downloads verify exact size and SHA-256; Flash also requires explicit device selection and confirmation that the model and ARB match. ARB is not read automatically. [Calibration firmware catalog](../../assets/gimbal-calibration-firmware/README.md).

Before transfer, the runtime reads and checks the actual aircraft model. Transfer completion alone is not success: transfer, installation and version-verification evidence remain separate. In `--demo`, Firmware shows local operation metadata instead of this panel and performs no network/device action.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

Build the same Windows x64 test package from the repository root with Python 3.11:

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

Output: `.test-output/windows-release/OSDSS-Service-Test-0.1.0-alpha.3-windows-x64.zip`. `--prepare-only` prepares metadata/licenses; it does not produce an EXE.

Persistent local operation logs, automatic diagnostic reporting and a GitHub source-revision check are available through Logs and updates. Installed firmware is recorded only when actually read; the central receiver was deployed on 2026-12-06. [Diagnostics and update checks](../../docs/diagnostics.md).
The production desktop client requires registration and automatic reporting to improve the system and investigate service errors. The first screen explains the computer/location and diagnostic fields sent to djiservicetool.com; completing registration accepts the current notice. You can exit instead. Service tools become available after local acceptance, including offline use while reports wait for a connection. Country and city lists work offline. Türkiye lists only its 81 provinces, without districts or neighbourhoods; other countries retain their existing dataset coverage.

The main window’s registration card shows the saved computer name, country/city and local registration status. Edit reopens the form, and saving refreshes the card. Registration complete means the current notice has been accepted locally; it is not confirmation of server delivery.

The Battery panel now reads a selected CP2112 adapter through standard SBS: 32 fields, with four cell-register reads only under an explicitly selected chip/reference profile. It reports actual values, unavailable fields and read errors, with local JSON/CSV exports and five original battery pinout images. Derived ratios and cell differences are measurements, not health verdicts; firmware remains unavailable in generic SBS readings and hardware compatibility is unverified. [Battery guide](../../docs/battery-service.md).

A separate experimental restart is available only with `bq40z50`, explicit confirmation, a fresh matching TI bq40z50-R2 identity/firmware check and existing UNSEALED/FULL ACCESS service access. Sealed, unknown or unsupported states receive no restart request. One request is sent without automatic retries; transport acknowledgment does not prove restart (`unverified` or `unknown`). There is no Unseal, PF clearing or key-transfer flow. Testing is simulated, not hardware validation or general DJI battery support; self-reported identity cannot distinguish custom firmware.

The **Restart BMS chip** button appears only for `bq40z50`; confirmation defaults to **No**, and a worker handles the operation. The restart identity check records the actual firmware response separately from the generic SBS reading.

PCB viewing now defaults to Assembly, drawing source component-body lines/arcs, supported round/rectangular pads with their recorded size/rotation, and a closed layer-28 board outline where present. Routing shows the numeric source-layer paths. Unsupported pad shapes retain a small screen marker. Original coordinates and dashed logical net links remain; photos, component values/BOM and front/back identities are not inferred. Viewer controls remain English/Turkish.

The panel has four tabs: Measurements, Reading history, Battery connections and CP2112 connection guide. History keeps the last 200 manually requested readings in the current session and can be cleared; changing the adapter or read profile clears it. A disconnected battery may have been replaced, so this is not a persistent battery identity/history database. The current snapshot can be saved with the JSON or CSV buttons.

The connection guide separates eight variants’ manufacturer voltage specifications from external power-supply settings, which remain unverified.

Rotate left/right turns the PCB view by 90° and fits it; Fit preserves the chosen angle. Source coordinates and net relationships do not change. Assembly/Routing switches preserve rotation; successfully opening a new PCB resets it to 0°.
