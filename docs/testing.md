# Testing

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

## First check: documentation languages

Run `python tools/check_languages.py` before starting work and before publishing. It checks every maintained Markdown page and issue form for five-language coverage, working navigation and current review records. Translation meaning still requires review. This check runs first in GitHub Actions; the package test jobs depend on it.

## Offline tests: everyone can contribute

Install `python -m pip install ".[boards,board-ui,transport]"` for the full suite, then run:

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```

GitHub Actions runs these checks for pushes and pull requests on Windows and Linux with Python 3.11 and 3.13. The workflow tests an installed package so missing package data can be detected.

The suite covers profiles, exact model selection, separate capabilities, immutable catalogs, CLI output, translations, local documents, PDF/SVG, PCB net relationships and offscreen Qt clicks. It also tests normal serial/LibUSB adapters, model checks, camera reads, parameter metadata/write acknowledgments/readback and gimbal-centering state handling using simulated transports. No drone is operated and the user's desktop is not controlled. Passing tests does not establish hardware compatibility; firmware flashing and battery communication are not implemented by these normal services.

## Hardware testing: a separate activity

The [normal-service guide](normal-services.md) describes the implemented experimental entry points. Parameter CLI access is limited to WM231, WM232, WM162 and WA140; gimbal centering is limited to the WM162 reference test context. No model/firmware combination is hardware-verified in OSDSS. Full 10016 repair, general UI/EXE, flashing and battery workflows remain unimplemented; advanced calibration has a separate experimental relay entry point. A hardware test needs a separate model/firmware-specific plan and suitable equipment; contributors run it locally, not on GitHub-hosted test machines. Record preconditions and verify the actual outcome; report a timeout or uncertain result as such.

Record these facts in a test report:

- Code commit, operating system and dependencies.
- Exact aircraft model, hardware revision and firmware.
- Battery/controller model when testing a battery operation.
- Module and operation under test; preconditions and expected outcome.
- What actually happened, including timeouts or inconclusive results.
- Evidence type: synthetic fixture, parsed log, screenshot, USB-header trace or full raw capture.
- The scope and limitations of the evidence.

## USB and reconnect evidence

Rediscover the current USB topology before a capture. Do not reuse an old address or hub number. A physical device may change address, PID, endpoints or COM association during mode transitions.

Track identity using corroborating device information and USB topology. A COM name or generic serial alone is insufficient. Verify that the capture still contains the intended traffic after reconnection. A running capture process or a PCAP header alone proves neither traffic capture nor operation success.

Do not repeatedly perform firmware or patch operations just to validate a recorder. Prefer existing recordings, offline tests and suitable read-only diagnostics. Distinguish a command acknowledgement from actual completion and state any unresolved outcome.

Do not publish raw captures until sensitive data and redistribution rights have been reviewed. Synthetic fixtures must be labeled synthetic and cannot establish hardware compatibility.

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](advanced-gimbal.md).
