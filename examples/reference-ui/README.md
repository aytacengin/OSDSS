# Reference interface and experimental services

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Browse all model folders and download firmware without a connected aircraft. Flash appears beside the connected model’s packages. The Parameters page opens for every aircraft profile. Read the live table and double-click a supported numeric setting to edit it. OSDSS checks the current value, device bounds, acknowledgement and readback. New model coverage includes the reference editor’s stick response, sensitivity and camera roll settings when the device reports them. Progress reaches 100% after the operation completes.

Firmware Flasher accepts a complete local package or a download from the model catalog. Local files are checked against their embedded model, version and ARB data before transfer. Mini 2 SE and Mini 3 use the legacy Mini update protocol. Mavic 3 Classic has a separate update profile. The three added routes have been exercised with simulated devices. Installation on those three aircraft has not been tested in this release.

Local and catalog packages appear in the Firmware list. Click Flash beside the package to start installation on the connected aircraft. The progress window shows a percentage and closes when you select Done.

The connection panel reads the firmware version and ARB level from Spark even when the values arrive on the third page of its reply. Device Modes has been removed from the sidebar. Supported models still have their factory mode controls in the header.

Service cards are visible before connection. Clicking a card starts a device operation only after a supported aircraft connects. The connected profile controls the available menus.

The fixed top bar shows the aircraft and connection across modules. Click the circular arrow to detect it again. The factory mode buttons appear only when a connected aircraft supports factory mode. Switching modes is unavailable in this release. Calibration tools for the vision and ToF sensors are in development.

On a physical DJI Spark (WM100A) running firmware `01.00.1000`, OSDSS read the aircraft serial number and package version over COM. The gimbal confirmed Joint Coarse in 13 seconds and Linear Hall in 27 seconds. Select Standard Gimbal Calibration once to run both stages. The window shows progress as a percentage. When the aircraft confirms completion, select Done to close the window.

Open the gimbal menu for your aircraft. Its first card launches Standard Gimbal Calibration or Advanced Gimbal Calibration. The code cards below are model-specific. 40021 applies to all catalog aircraft except Spark, Mavic Pro and Mavic Air. 40011 (except on Spark) appears on models with standard calibration. The combined 10016 / 10017 camera card appears on these 15 models — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

The PCB/PDF workspace hides the aircraft connection selector, connection refresh/connect buttons and Service operations button. Files can be inspected without a connected drone. The model filter, PCB/PDF tabs, expand/restore controls and coder footer remain available; switching back to a service module preserves the selected aircraft connection.

![PCB / PDF](pcb-preview/preview-en.png)

Alpha.5 adds the shared OSDSS drone icon to both Windows executables, window titles and taskbar entries. The original SVG, PNG and multi-resolution ICO live in `assets/branding`; the application still has 12 UI languages and documentation has five.


The Python/PySide6 interface has **12 UI languages, 60 aircraft-code profiles for identification and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented.

OSDSS automatically identifies a DJI aircraft over COM or LibUSB and shows its name and port in the fixed header. While it remains connected, OSDSS checks that the endpoint is present without reopening it. The USB device list is on the customer’s USB Bridge screen. `--demo` lists the aircraft in the profile catalog; screenshot and self-check modes do not probe hardware.


A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration.

Alpha.8 builds the main service application as one **`OSDSS-Service-Test.exe`**. Python/Qt DLLs, PCB/PDF assets, application sources, license notices and build metadata are embedded; no separate `_internal` folder is needed for this build. The customer still uses the separate **`customer.exe`** connection wizard. Windows USB drivers remain an explicit setup step and may require administrator approval or a restart. Earlier folder builds, including alpha.7, still need their accompanying files; copying only their EXE does not convert them into a single-file build.

![Light gray and turquoise reference interface](preview-en.png)

The computer name and location in the registration card are fictional example data.

The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for all aircraft profiles. These operations are experimental; verification is recorded per operation and firmware in each aircraft profile.



Open service controls for the detected aircraft and explicitly start the desired operation. Parameter writing still requires the current value and write confirmation; gimbal movement requires confirmation. Service engines retain their model-specific limits and close their operation connections. Technical logs retain their source language.

The PCB module provides a model selector, separate PCB and PDF tabs, and an embedded viewer for 51 supplied files (32 PCB, 19 PDF). Model selection filters documents only; it does not change the connected aircraft’s service profile. Local-file opening and PDF paging remain available. Folder labels are source-collection hints; board-revision compatibility is not verified. [Library and files](../../assets/board-library/README.md)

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

The technician uses USB Bridge inside the main OSDSS service application. The customer downloads and opens the single **`customer.exe`** file to start the compact connection wizard. It includes its required application components and supports 12 interface languages. USB support preparation remains an explicit step; Windows administrator approval or a restart may be required.

The configured customer download address is [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). GitHub Releases hosts the EXE and corresponding source artifacts. See the [USB Bridge guide](../../docs/usb-bridge.md) for website deployment and validation.

The customer connects the drone, prepares USB support, sends the temporary connection code and approves the matching technician request. All USB devices reported by USB Nexus are listed without a DJI vendor filter. Select a device explicitly even when only one is present; refresh the list after reconnecting. Only the selected device is shared with the approved technician.

OSDSS manages setup of its bundled USB components after an explicit action; Windows administrator approval or a restart may be required. USB Nexus supplies the paired USB transport, and Cloudflare supplies the temporary Internet tunnel. Both OSDSS modes have 12 interface languages; GitHub documentation has five. Connection success does not establish drone-service success or model/firmware compatibility.

[USB Bridge setup and source build](../../docs/usb-bridge.md) · [Test downloads](https://github.com/aytacengin/OSDSS/releases)
Return to the service module. OSDSS identifies the attached aircraft automatically. If the USB identity changes, check the new connection before continuing.

Advanced calibration uses the separate controller relay at `127.0.0.1:40007`. Physical service operations require their usual confirmations.
<!-- usb-bridge:end -->

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

Opening Firmware or selecting Refresh reads the connected aircraft’s model folder in Google Drive. Files are sorted by numeric ARB level, then version. Flash downloads the selected package, checks its SHA-256, embedded model, version and ARB, and starts the supported update. The progress window shows percentages through download, transfer and installation.

The Category column and filter distinguish gimbal calibration packages from standard firmware. Keep `Calibration` anywhere in a calibration file’s name. The catalog reads the model, version and numeric ARB for the active release from the package header. You can upload packages without adding ARB to their names. An unreadable ARB appears as Unknown and the package remains available to download. [Calibration firmware catalog](../../assets/gimbal-calibration-firmware/README.md).

Before transfer, the runtime reads and checks the actual aircraft model. Transfer completion alone is not success: transfer, installation and version-verification evidence remain separate. In `--demo`, Firmware shows local operation metadata instead of this panel and performs no network/device action.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

Build the same Windows x64 test package from the repository root with Python 3.11:

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

Default executable output: `.test-output/windows-release/dist/OSDSS-Service-Test.exe`. The main build defaults to single-file packaging. `--prepare-only` prepares metadata/licenses; it does not produce an EXE.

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
