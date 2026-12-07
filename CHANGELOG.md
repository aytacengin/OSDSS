# Changelog

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## Unreleased

## 0.1.0-alpha.21

Browse all model folders and download firmware without a connected aircraft. Flash appears beside the connected model’s packages. The Parameters page opens for every aircraft profile. Read the live table and double-click a supported numeric setting to edit it. OSDSS checks the current value, device bounds, acknowledgement and readback. New model coverage includes the reference editor’s stick response, sensitivity and camera roll settings when the device reports them. Progress reaches 100% after the operation completes.

Firmware now accepts complete model-matched packages for Mavic Mini, Mini 2, Mini 4K (WA1617), Mavic 3 Enterprise/Thermal/Multispectral, Inspire 3, FPV, Avata, Air 3, Air 3S, Mini 5 Pro, Flip, Neo, Neo 2 and Avata 2. The model list covers 26 aircraft profiles. Tests simulate transfer, installation confirmation and device rejection for the 16 additional profiles. Physical installation on those models remains unverified. Mini 2 SE, Mini 3 and Mavic 3 Classic retain their dedicated settings. Mavic 4 Pro has no active flash route.

## 0.1.0-alpha.20

Opening Firmware or selecting Refresh reads the connected aircraft’s model folder in Google Drive. Files are sorted by numeric ARB level, then version. Flash downloads the selected package, checks its SHA-256, embedded model, version and ARB, and starts the supported update. The progress window shows percentages through download, transfer and installation.

The Category column and filter distinguish gimbal calibration packages from standard firmware. Keep `Calibration` anywhere in a calibration file’s name. The catalog reads the model, version and numeric ARB for the active release from the package header. You can upload packages without adding ARB to their names. An unreadable ARB appears as Unknown and the package remains available to download.

## 0.1.0-alpha.19

Firmware Flasher accepts a complete local package or a download from the model catalog. Local files are checked against their embedded model, version and ARB data before transfer. Mini 2 SE and Mini 3 use the legacy Mini update protocol. Mavic 3 Classic has a separate update profile. The three added routes have been exercised with simulated devices. Installation on those three aircraft has not been tested in this release.

Local and catalog packages appear in the Firmware list. Click Flash beside the package to start installation on the connected aircraft. The progress window shows a percentage and closes when you select Done.

## 0.1.0-alpha.18

The connection panel reads the firmware version and ARB level from Spark even when the values arrive on the third page of its reply. Device Modes has been removed from the sidebar. Supported models still have their factory mode controls in the header.

## 0.1.0-alpha.17

Select Standard Gimbal Calibration once to run both stages. The window shows progress as a percentage. When the aircraft confirms completion, select Done to close the window.

Service cards are visible before connection. Clicking a card starts a device operation only after a supported aircraft connects. The connected profile controls the available menus. Three Phantom 3 Professional KiCad layouts cover the central ESC board, flight controller and upper gimbal board. Select a component or a pad to inspect its net. Five original OSDSS connector drawings show the labelled battery contacts from left to right with the battery facing you and the connector at the top.

## 0.1.0-alpha.15

The factory mode buttons appear only when a connected aircraft supports factory mode. Switching modes is unavailable in this release.

## 0.1.0-alpha.14

The fixed top bar shows the aircraft and connection across modules. Click the circular arrow to detect it again. Factory mode controls are visible but inactive in this release. Calibration tools for the vision and ToF sensors are in development.

Open the gimbal menu for your aircraft. Its first card launches Standard Gimbal Calibration or Advanced Gimbal Calibration. The code cards below are model-specific. 40021 applies to all catalog aircraft except Spark, Mavic Pro and Mavic Air. 40011 appears on models with standard calibration. The combined 10016 / 10017 camera card appears on these 15 models — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

## 0.1.0-alpha.13

The top bar keeps the detected aircraft, connection, firmware and serial number visible as you move between modules. To identify the aircraft again, open the ⋯ menu beside its name.

OSDSS enables Gimbal Operations or Advanced Gimbal Operations according to the aircraft profile. Both pages identify error codes 40021 and 10016. The cards explain the codes.

The 34 model photos are at most 384 × 192 pixels and total 361 KiB. The EXE carries one copy of the source archive inside the license package.

The aircraft card shows the connected model’s photo when available. The advanced calibration menu follows the detected model. Operation bars show percentages when progress can be measured. On completion, Done closes the calibration window.

The connection card also shows the anti-rollback level (ARB) read from the aircraft’s firmware record when available.

On a physical DJI Spark (WM100A) running firmware `01.00.1000`, OSDSS read the aircraft serial number and package version over COM. The gimbal confirmed Joint Coarse in 13 seconds and Linear Hall in 27 seconds. The calibration window shows the current step, elapsed time and reply count.

OSDSS automatically identifies a DJI aircraft over COM or LibUSB and shows its name and port in the fixed header. While it remains connected, OSDSS checks that the endpoint is present without reopening it. The USB device list is on the customer’s USB Bridge screen.

The customer app requests an eight-character code at launch. After the technician enters it, the technician’s PC opens the internet tunnel and the customer connects to it. Compare the pairing code before granting access to the selected USB device.

Classic gimbal calibration is available in all 60 aircraft profiles. The service checks the drone identity and gimbal presence before starting the selected Joint or Linear step. Spark can report WM100A. Completion on individual aircraft and firmware versions requires a device test. Zero-point centering waits for the gimbal to accept entry before starting. A refusal or timeout is reported.

Advanced calibration is available on the 18 models listed in the guide. Open the local controller relay at `127.0.0.1:40007` and follow the orientation prompts. Spark uses classic calibration.

Alpha.8 — The main Windows build now defaults to one `OSDSS-Service-Test.exe` with application DLLs, PCB/PDF assets, sources, license notices and metadata embedded. The customer keeps the separate `customer.exe` connection wizard. Neither single-file package removes the explicit Windows USB driver/service setup requirement; administrator approval or a restart may still be needed.

Alpha.8 — Fix the USB Bridge preparation failure state: a blocked pairing attempt no longer remains falsely active or disables setup and retry. The entered code and error message remain visible. Clarify that both computers need their respective USB support and that a customer waiting screen is not proof of a connected tunnel; customer approval and explicit device attachment remain required.

Alpha.7 — The PCB/PDF workspace hides the aircraft connection selector, connection refresh/connect buttons and Service operations button. Files can be inspected without a connected drone. The model filter, PCB/PDF tabs, expand/restore controls and coder footer remain available; switching back to a service module preserves the selected aircraft connection.

Alpha.6 lists every USB device reported by USB Nexus without a DJI vendor filter. Select the device explicitly, even when only one is listed; Refresh reloads the list. A missing selection never switches to another device. USB serial adapters may appear as their underlying USB device; a COM port alone is not a shareable USB device. Windows devices absent from the USB Nexus inventory cannot be shared through this list. Device listing does not establish DJI service compatibility. Sharing still requires approval of the selected technician.

## Unreleased

<!-- usb-bridge:start -->
- Alpha.5 adds the shared OSDSS drone icon to both Windows executables, window titles and taskbar entries. The original SVG, PNG and multi-resolution ICO live in `assets/branding`; the application still has 12 UI languages and documentation has five.
- The technician download and copy-link buttons use [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). The EXE is served directly by djiservicetool.com, without a GitHub redirect. Send this link to the customer, who downloads and opens the single file. On first use, choose **Prepare and continue** and complete any Windows approval or requested restart.
- Changed the main desktop workspace to manual COM/USB/LibUSB selection: discovery does not probe devices, Connect queries only the selected endpoint, a lost connection never falls back to another device, and remote-origin labels require evidence.
- Increased only the Microsoft Visual C++ setup wait limit from 180 to 600 seconds after its Minimum and Additional components installed successfully in 242 seconds in a clean Windows Sandbox, preventing a premature timeout without changing security checks or terminating the installer.
- Alpha.4 adds a single-file `customer.exe` for the customer connection wizard and links to that version's EXE from the technician panel. The technician keeps the main OSDSS service package and its USB Bridge workspace. Customer approval, 12 interface languages and the `coder: aytacengin` footer remain. USB support preparation is explicit; Windows approval or a restart may be required. [USB Bridge guide](docs/usb-bridge.md)
- Fixed USB Bridge shutdown with active connections on Python 3.13: active streams close before waiting for the listener to finish, preventing a shutdown timeout.
- Software, Sandbox and virtual-device checks are reported separately from real-drone compatibility. No OSDSS model/firmware combination is hardware-verified.
<!-- usb-bridge:end -->


- Added an experimental normal BMS restart for the explicitly selected TI bq40z50 profile. Fresh identity and firmware observations must match the R2 contract, and service access must already be available. Sealed, unknown or unsupported controllers are not reset. The interface requires confirmation and reports command transmission separately from a verified restart; uncertain requests are not retried automatically. Unseal and PF clearing remain unimplemented. Hardware compatibility is unverified. [Battery services](docs/battery-service.md).

- Audited the supplied June 13/26, 2021 Battery Killer service handlers. Unseal, Clear PF and Reset Chip contain device-write logic; the separate Reset action resets the CP2112 bridge. Documented the missing chip/firmware matching and device-state verification in the inspected handlers. These are static findings, not newly implemented OSDSS services or hardware support. [Reference comparison](docs/battery-service.md#battery-killer-service-review).

- The Battery panel now reads a selected CP2112 adapter through standard SBS: 32 fields, with four cell-register reads only under an explicitly selected chip/reference profile. It reports actual values, unavailable fields and read errors, with local JSON/CSV exports and five original battery pinout images. Derived ratios and cell differences are measurements, not health verdicts; firmware remains unavailable and hardware compatibility is unverified. [Battery guide](docs/battery-service.md).

- PCB viewing now defaults to Assembly, drawing source component-body lines/arcs, supported round/rectangular pads with their recorded size/rotation, and a closed layer-28 board outline where present. Routing shows the numeric source-layer paths. Unsupported pad shapes retain a small screen marker. Original coordinates and dashed logical net links remain; photos, component values/BOM and front/back identities are not inferred. Viewer controls remain English/Turkish.

- PCB viewing now uses a light gray canvas. A successful file open hides the file list; Files restores it, and model/type changes show it again. Expand view hides general navigation while keeping board controls, Restore view and the coder footer visible.

- Identified the original DJI 4P IMU PCB/PDF pair as DJI Phantom 4 Pro — IMU (P02073.05), based on the maintainer’s confirmation. Readable model names were standardized; source paths, filenames and file hashes remain unchanged.

The board library now requires a model selection and separates PCB/PDF files into tabs. All manifest collections remain selectable, including those without a service profile. The selection filters documents independently of the connected aircraft’s service profile; changing model/type clears the old document without opening another automatically. Text and spacing are more compact, with scrollable PCB controls for smaller windows.


Persistent local operation logs, automatic diagnostic reporting and a GitHub source-revision check are available through Logs and updates. Installed firmware is recorded only when actually read; the central receiver was deployed on 2026-12-06. [Diagnostics and update checks](docs/diagnostics.md). The production desktop client requires registration and automatic reporting to improve the system and investigate service errors. The first screen explains the computer/location and diagnostic fields sent to djiservicetool.com; completing registration accepts the current notice. You can exit instead. Service tools become available after local acceptance, including offline use while reports wait for a connection.

The main window’s registration card shows the saved computer name, country/city and local registration status. Edit reopens the form, and saving refreshes the card. Registration complete means the current notice has been accepted locally; it is not confirmation of server delivery.

Earlier consent or a skipped registration does not count as acceptance of the new notice. Existing details are retained, but the current notice must be accepted once before service tools are available. During initial registration, Exit, X or Escape closes the application without accepting. Cancelling a later edit preserves the saved details.

Usage registration includes offline searchable lists for 250 countries/territories and 155,262 location records, with country names in all 12 interface languages. Türkiye now offers only its 81 provinces, without districts or neighbourhoods; the other 249 countries/territories are unchanged. 26 countries/territories have no city records; computer name and country are required, plus a city where listed; older values remain available for review.

The Python/PySide6 interface has **12 UI languages, 60 aircraft-code profiles for identification and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented. The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for WM231/WM232/WM162/WA140, and center the WM162 gimbal. These operations are experimental; verification is recorded per operation and firmware in each aircraft profile. The calibration-firmware catalog is initially empty, so there are no package rows to download or flash yet. Refreshing the catalog and downloading files are explicit actions. Downloads verify exact size and SHA-256; Flash also requires explicit device selection and confirmation that the model and ARB match. ARB is not read automatically. A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration. [Interface guide](examples/reference-ui/README.md).

The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement. `--demo` keeps four offline fixtures; screenshot and self-check modes do not probe hardware.

Experimental classic Joint/Linear calibration is callable for WM231, WM232, WM162 and WA140 with motion confirmation. Its final result reports completed observation, not verified calibration; no terminal calibration-success evidence is available.


Added a separate Windows x86 Air reference helper bundle with `fastboot.exe`, `libusbex.exe`, `libusb0.dll` and both Android companion DLLs. Air 2 and Air 2S pages now provide direct downloads. This is file publication, without a device workflow or Mini association.

The `transport` extra now includes `libusb-package` as a fallback after existing PyUSB system backends. A separate Google Platform-Tools 33.0.3 Windows x86 fastboot bundle is available with companion DLLs and original notices. Neither installs OS USB drivers or completes 10016 repair; Air reference files, including `libusbex.exe`, are available separately; an OSDSS execution adapter is not implemented. [Air helper files and details](assets/tools/windows-x86/air-camera-service/README.md). [Fastboot files](assets/tools/windows-x86/fastboot/README.md) · [Normal-service guide](docs/normal-services.md).

The language checker now also requires five-language registration for Markdown documents under `assets/`; a regression test checks unregistered asset README files.

Mini 3 Pro (`WM162`) and Mini 4 Pro (`WA140`) also have separate, unchanged `.sig` firmware downloads in the `camera-service-firmware-v1` release. These files are larger than 100 MiB and are not included by `git clone` or Download ZIP. They are not E1E images or a complete 10016 repair; file identity does not establish manufacturer-signature authenticity or hardware compatibility.

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.md)

Camera-service downloads now use four device folders under `assets/camera-service`: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` and `dji-mini-4-pro/`. Air folders contain their separate `factory.img` / `cali.img` archives and the same 163,840-byte `e1e-bootarea.img.pro.enc` boot/recovery reference. Mini folders contain model-specific JSON templates `mini3p.cali` / `mini4p.cali`, not E1E boot images. These are reference assets; no automatic 10016 repair or hardware compatibility is established. [File guide](docs/air-camera-files.md).

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](docs/advanced-gimbal.md).

### Added

- Experimental serial/COM and LibUSB backends, explicit endpoint/model checks and normal-service CLI.
- Indexed parameter read/backup and checked numeric writes for four declared profiles; separate experimental WM162 zero-point centering with fresh-state completion, cancellation and cleanup outcomes. [Service guide](docs/normal-services.md).

- Downloadable original Air 2 `factory.img` and Air 2S `cali.img` reference archives, separate model records and SHA-256 manifests.
- Read-only camera identity queries and local image identity inspection in separate `camera_service.air2` / `camera_service.air2s` Python modules; [five-language file guide](docs/air-camera-files.md). These components do not implement 10016 repair.

- Five-language coverage and same-page language navigation for all maintained documents and issue forms.
- A language-first contribution policy and CI checks for missing pages, navigation and stale translation-review records.

- Initial Python package with an offline module and device-profile catalog.
- Eleven independent service module definitions and 59 aircraft reference-code profiles.
- Explicit per-operation status, firmware and evidence fields.
- Unit tests, GitHub Actions workflow and contribution templates.
- Five-language project introduction, ASCII logo, explicit DJI aircraft scope and beginner maintainer documentation.
- Local PDF/PCB metadata indexing and filename search.
- Module/status label catalogs for 12 languages.
- Board-reference and battery-management module definitions.
- Standard/advanced gimbal separation and per-model device-mode declarations.
- Reference provenance, unresolved Android/primary code differences and capability matrix CLI.
- Common transport contracts and tested offline identity/reconnect state model.
- Local XZZPCB component/pin/net decoding and search, PCB SVG previews, PDF page text and PNG export using optional `boards` dependencies.
- Synthetic reader tests, real local archive validation and retained OpenBoardView MIT attribution.

### Changed

- Profile schema 2 separates source declarations from implementation status and adds explicit mode prerequisites. Schema 1 external profiles require migration.

### Limitations

- Complete 10016 repair, device-side advanced-calibration abort and factory-mode automation remain unimplemented; normal firmware operations are experimental.
- No device/firmware combination is marked verified.
- No stable OSDSS service-application release has been published on GitHub; a local test package is available.

- The reference interface opens the native PySide6 PCB component with clickable pins/components, logical net links and source-layer switches; the test package is built locally.

The four-tab Battery panel includes status flags, derived measurements, JSON/CSV export, the last 200 manual readings in the current session, five model diagrams and the original CP2112 schematic. Changing adapter/profile clears the history.

The connection guide separates eight variants’ manufacturer voltage specifications from external power-supply settings, which remain unverified.

Rotate left/right turns the PCB view by 90° and fits it; Fit preserves the chosen angle. Source coordinates and net relationships do not change. Assembly/Routing switches preserve rotation; successfully opening a new PCB resets it to 0°.
