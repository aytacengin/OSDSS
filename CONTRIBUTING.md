# Contributing

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.ar.md)

</div>

Thank you for helping make drone service knowledge accessible. English and Turkish issues and pull requests are welcome.

**The current project focuses on DJI drones. Controllers and other brands are outside the current scope.** Future brand expansion can be discussed separately; no support for other brands is advertised today.

## Start with one useful change

1. Read the current status in [README.md](README.md).
2. Find an issue marked `good first issue` or `help wanted`, or open a proposal.
3. Comment on that issue to coordinate the scope; no contribution is reserved until maintainers acknowledge it.
4. Fork the repository, clone your fork and create a branch for the change.
5. Follow the installation instructions and run `python -m unittest discover -s tests -v`.
6. Open a pull request explaining the problem, change and validation. Link the issue.

A pull request proposes a change; it does not overwrite the main project automatically. A maintainer reviews it, and may ask for revisions before merging.

## Project structure

Each service area lives under `src/drone_service/modules/`. Each device has its own JSON file under `src/drone_service/profiles/`. An optional native PCB widget can be embedded in a future host application; a complete application UI and EXE packaging are not implemented.

Keep model-specific information in profiles or future model-specific adapters. Share a path between models only when evidence supports it. Never infer support from a similar product name, a shared USB PID or an available menu label in another tool.

## Profile and capability changes

- Declare every module and operation explicitly, even if its status is `planned` or `unsupported`.
- Treat reading, writing, Vision calibration and ToF calibration as distinct capabilities.
- Include exact firmware versions and an evidence reference before marking an operation `verified`.
- A profile status records evidence; it is not an implementation or permission to run a command.
- Keep reference recognition/declarations separate from implementation status; preserve conflicting model codes.
- Standard and advanced gimbal calibration are separate modules. Leave unresolved mode prerequisites `unknown`.
- Use the common transport/session architecture; do not open competing USB/COM connections in each module.
- **Check languages first on every change:** run `python tools/check_languages.py` before editing and again before publishing. Update each affected document in English, Turkish, Simplified Chinese, Hindi and Arabic, including its navigation and review record. See [the language policy](docs/languages.md).
- Add a regression test for the failure or behavior your change addresses.

See [Device profiles](docs/device-profiles.md) and [Testing](docs/testing.md).

## Bringing in existing knowledge

The maintainer's DJI Service Tool is the primary reference. Extract one understandable component at a time, document its origin and test it independently. Do not copy a whole application tree into a pull request. External code must retain its license and attribution, and be compatible with the project license.

Use synthetic or reviewed anonymized fixtures. Remove credentials, device serial numbers, account information and unrelated captures before sharing evidence. See [Reference migration](docs/reference-migration.md).

## Review and communication

Discuss large architectural changes first. Keep pull requests focused and explain any unknowns. Maintainers review correctness, evidence, licensing and documentation. Be constructive when suggesting improvements; no response-time commitment is implied.

By submitting your own contribution, you agree that it is provided under this project's GPLv3 license. This does not transfer ownership of your work. Do not submit code you do not have permission to share.

Türkçe başlayabilirsin: bir issue açıp hangi model, modül ve konuda katkı vereceğini yaz. Kurulum veya test aşamasında takılırsan aynı kayıtta sorabilirsin.
