# Roadmap

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

This is a sequence of goals, not a delivery-date promise. Device support will grow with reviewed evidence and contributor availability.

## Foundation

- [x] Public repository and GPLv3 license.
- [x] Independent definitions for eleven service modules, including device modes and advanced gimbal calibration.
- [x] Separate profiles for 59 aircraft reference codes; controllers excluded.
- [x] Offline profile validation, CLI and unit tests.
- [x] Five-language documentation, issue forms and page navigation, with a required language check before package tests; ASCII project identity.
- [x] Local PDF/PCB indexing and filename search, without bundling third-party documents.
- [x] Initial module/status labels in the reference project's 12 languages.
- [x] First GitHub Actions run passed: [run #1](https://github.com/aytacengin/OSDSS/actions/runs/47543513334).

## First useful integration

- [x] Review and port selected normal service components from the primary DJI Service Tool reference, with source/dependency records.
- [x] Introduce transport contracts and a synthetic identity/reconnect state model without GUI dependencies.
- [x] Implement serial/COM and LibUSB backends with explicit endpoint selection, bounded I/O and model queries; test them with simulated drivers.
- [x] Port read-only Air 2/Air 2S camera identification and publish separate reference image archives: WM231 `factory.img`, WM232 `cali.img`.
- [x] Implement indexed parameter count/read/list/backup and single numeric writes with metadata checks, acknowledgment and readback. CLI trial profiles: WM231, WM232, WM162 and WA140.
- [x] Implement normal zero-point gimbal centering within the WM162 reference test context; keep it separate from general and advanced calibration.
- [x] Document the implemented APIs, selection, timeouts and disconnect behavior, and publish reproducible offline tests. See [normal services](docs/normal-services.md) and [Air reference files](docs/air-camera-files.md).
- [ ] Collect separate hardware validation reports for exact model/firmware combinations; none is hardware-verified in OSDSS.
- [ ] Implement and verify any future automatic reconnect/mode-transition runtime separately from the existing offline session model.
- [ ] Review the source, dependencies and distribution conditions of each additional component before migration.

## Service modules

- [ ] General gimbal calibration: model-specific implementation and completion evidence; the separate experimental WM162 centering routine is already implemented.
- [ ] Advanced gimbal calibration: validate exact model/firmware and mode prerequisites for the implemented relay workflow; establish a device-side abort separately from monitoring cancellation.
- [ ] Device modes: per-model entry/exit adapters and independent post-transition verification.
- [ ] Gimbal errors: diagnosis and post-repair clearing as separate capabilities; complete 10016 repair remains unimplemented.
- [ ] Parameters: exact model/firmware hardware validation and broader metadata coverage for the existing read and single numeric write implementation.
- [ ] Vision/ToF: independent procedures and test reports for each sensor operation.
- [ ] Firmware: version reporting before any original-package update workflow.
- [ ] NFZ/altitude and FCC: document the supported settings and authorized configuration interfaces before deciding implementation scope.
- [ ] Board documents: review model/board/revision mappings, document formats and distribution permissions.
- [x] Battery diagnostics: CP2112/SBS read-only backend, three reading profiles (`sbs`, `bq40z50`, `battery-killer-reference`), cell-voltage reads in the latter two, status interpretation and local JSON/CSV reports. These profiles do not identify the battery/BMS model or firmware and do not establish hardware compatibility. See [battery services](docs/battery-service.md).
- [x] Conditional BMS restart: only `bq40z50`, explicit confirmation, a fresh TI bq40z50-R2 identity/firmware match and existing UNSEALED/FULL ACCESS service access. Sealed/unknown/unsupported states send no request. One request, no automatic retries; transport acknowledgment remains `unverified`, uncertain results are `unknown`. Tests are simulated; no hardware or general DJI battery support is established, and self-reported identity cannot distinguish custom firmware.
- [ ] Battery management: exact battery/BMS/firmware mappings and hardware validation for model-specific service operations. Battery parameter writes, Unseal and PF clearing remain unimplemented.
- [ ] Language review and translation of additional messages/documentation.

## First library release

- [ ] Tested installation from a clean environment.
- [ ] Explicit API and model/firmware compatibility documentation.
- [ ] Changelog, known limitations and linked evidence.
- [ ] Source/library release with an optional embeddable PCB component.
- [ ] Design the complete application interface and test EXE packaging in a later stage.

The current package version `0.1.0.dev0` identifies development work. It is not a published stable service release.

## PCB interaction

- [x] Native Python component: click selection, exact net highlighting, logical links, source-layer controls, pan/zoom and search.
- [ ] Verify side/mirroring interpretation and broaden board-format coverage.

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](docs/advanced-gimbal.md).
