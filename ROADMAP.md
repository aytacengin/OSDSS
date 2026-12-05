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

- [ ] Review one read-only component from the primary DJI Service Tool reference.
- [ ] Record its source, dependencies and redistribution rights.
- [x] Introduce transport contracts and a synthetic identity/reconnect state model without GUI dependencies.
- [ ] Implement and verify real LibUSB and serial/COM drivers against those contracts.
- [ ] Select one model and one exact firmware combination for the first supported operation.
- [ ] Document identification, timeouts, disconnection and reconnection behavior.
- [ ] Publish reproducible offline tests and a separate hardware validation report.

## Service modules

- [ ] Gimbal calibration: model-specific implementation and completion evidence.
- [ ] Advanced gimbal calibration: review the Android workflow, mode prerequisites, progress and cancellation.
- [ ] Device modes: per-model entry/exit adapters and independent post-transition verification.
- [ ] Gimbal errors: diagnosis and post-repair clearing as separate capabilities.
- [ ] Parameters: first documented reads, then individually validated writes.
- [ ] Vision/ToF: independent procedures and test reports for each sensor operation.
- [ ] Firmware: version reporting before any original-package update workflow.
- [ ] NFZ/altitude and FCC: document the supported settings and authorized configuration interfaces before deciding implementation scope.
- [ ] Board documents: review model/board/revision mappings, document formats and distribution permissions.
- [ ] Battery management: define battery/controller profiles and read-only diagnostic adapters.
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
