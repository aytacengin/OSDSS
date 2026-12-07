# Project instructions

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

Language consistency is the user's highest project priority. Before any task, read `docs/languages.md` and run `python tools/check_languages.py`. If it fails, identify and repair missing or stale translations as part of the task before publication.


After reviewing all five texts, update their source/content hashes using `python tools/record_translation_review.py PAGE_ID`. This records a completed review; it does not translate. Never refresh hashes merely to hide stale content. Run the language check again, then relevant tests, before committing or publishing. Explain any outstanding language gap honestly.

Keep API identifiers, model codes and executable commands stable. Preserve original license notices. Documentation has five languages; catalog labels have twelve; PCB controls currently have two. Do not claim broader runtime translation or hardware support.

Current product scope is DJI aircraft. A native PCB component and experimental normal serial/LibUSB service runtime exist. Selected parameter operations and WM162 gimbal centering are callable; no model/firmware combination is hardware-verified in OSDSS. Complete 10016 repair and full coverage of all service modules remain future work; the Windows package is an experimental alpha. Keep implementation availability separate from hardware compatibility. Do not modify another contributor's work unnecessarily.

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](docs/advanced-gimbal.md).

The reference interface and catalog labels have 12 languages: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub documents/forms have five languages; existing PCB controls support English/Turkish. CLI help remains English; technical logs retain their source language. The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement. `--demo` stays offline with four fixtures; screenshot/self-check modes do not probe hardware. A local Windows x64 alpha test build is available. No stable OSDSS service-application EXE release has been published on GitHub. This alpha includes implemented services; the complete 11-module application still requires additional backends and integration. [Interface guide](examples/reference-ui/README.md).
