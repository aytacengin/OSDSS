# Project instructions

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

On a physical DJI Spark (WM100A) running firmware `01.00.1000`, OSDSS read the aircraft serial number and package version over COM. The gimbal confirmed Joint Coarse in 13 seconds and Linear Hall in 27 seconds. The calibration window shows the current step, elapsed time and reply count.

Language consistency is the user's highest project priority. Before any task, read `docs/languages.md` and run `python tools/check_languages.py`. If it fails, identify and repair missing or stale translations as part of the task before publication.


After reviewing all five texts, update their source/content hashes using `python tools/record_translation_review.py PAGE_ID`. This records a completed review; it does not translate. Never refresh hashes merely to hide stale content. Run the language check again, then relevant tests, before committing or publishing. Explain any outstanding language gap honestly.

Keep API identifiers, model codes and executable commands stable. Preserve original license notices. Documentation has five languages; catalog labels have twelve; PCB controls currently have two. Do not claim broader runtime translation or hardware support.

Current product scope is DJI aircraft. A native PCB component and experimental normal serial/LibUSB service runtime exist. Selected parameter operations and WM162 gimbal centering are callable; verification is recorded per operation and firmware in each aircraft profile. Complete 10016 repair and full coverage of all service modules remain future work; the Windows package is an experimental alpha. Keep implementation availability separate from hardware compatibility. Do not modify another contributor's work unnecessarily.

The Android-derived advanced calibration workflow is available for the 23 aircraft codes recognized by the Android app. Open Advanced gimbal calibration with the authorized local controller relay running at `127.0.0.1:40007`. Follow the position prompts. Spark is absent from that Android table. Physical model and firmware validation is still pending. [Advanced calibration guide](docs/advanced-gimbal.md)

The reference interface and catalog labels have 12 languages: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub documents/forms have five languages; existing PCB controls support English/Turkish. CLI help remains English; technical logs retain their source language. OSDSS automatically identifies a DJI aircraft over COM or LibUSB and shows its name and port in the fixed header. While it remains connected, OSDSS checks that the endpoint is present without reopening it. The USB device list is on the customer’s USB Bridge screen. `--demo` stays offline with four fixtures; screenshot/self-check modes do not probe hardware. A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration. [Interface guide](examples/reference-ui/README.md).
