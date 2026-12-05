# Changelog

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## Unreleased

### Added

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

- No hardware service operations or live transport adapters are implemented.
- No device/firmware combination is marked verified.
- No stable release or distributable EXE has been published.

- Optional native PySide6 PCB component with clickable pins/components, logical net links and source-layer switches; host application UI/EXE packaging remains future work.
