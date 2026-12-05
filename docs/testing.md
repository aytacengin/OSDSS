# Testing

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

## First check: documentation languages

Run `python tools/check_languages.py` before starting work and before publishing. It checks every maintained Markdown page and issue form for five-language coverage, working navigation and current review records. Translation meaning still requires review. This check runs first in GitHub Actions; the package test jobs depend on it.

## Offline tests: everyone can contribute

Install `python -m pip install ".[boards,board-ui]"` for the full suite, then run:

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```

GitHub Actions runs these checks for pushes and pull requests on Windows and Linux with Python 3.11 and 3.13. The workflow tests an installed package so missing package data can be detected.

The suite currently covers profile validation, exact model selection, separate capabilities, immutable catalog data, command output, translations local document decoding, PDF/SVG output, exact PCB net relationships and offscreen native widget clicks. Widget tests use Qt's offscreen platform and do not control the user's desktop. It does not test calibration, flashing, parameter writes or battery communication.

## Hardware testing: a separate activity

No hardware test procedure is available yet because no device-operation adapter has been released. When an adapter is proposed, its pull request must include a model-specific test plan. Contributors run approved procedures locally using their own appropriate equipment; GitHub's hosted test machines do not have their drone attached.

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
