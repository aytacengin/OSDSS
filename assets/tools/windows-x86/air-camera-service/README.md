# Air camera-service reference helpers for Windows x86

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.ar.md)

</div>

This folder groups standalone reference helper files for DJI Air 2 (`WM231`) and Air 2S (`WM232`). The reference `fastboot.exe` and `libusbex.exe` are preserved unchanged, together with their Windows x86 companion libraries. No Mini model is mapped to this bundle.

## Downloads

| File | Bytes | Download |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) |
| `libusbex.exe` | 149,504 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) |
| `libusb0.dll` | 65,592 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) |
| `AdbWinApi.dll` | 97,792 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll) |

Keep the five executable/library files together. `libusb0.dll` provides the legacy user-space libusb0 interface; it is different from the libusb1 library provided by Python's `transport` extra.

## File identity and provenance

The Air reference fastboot has the same executable section contents and imports as Google Platform-Tools 33.0.3; four PE-header bytes differ in `SizeOfCode` / `CheckSum`. The supplied reference bytes were not changed. The Android DLLs come from the official Google archive; the manifest records the libusb0 source and upstream-verification limits.

SHA-256:

- `fastboot.exe`: `3b14a75b128a2064c60e866029a6ebc7e973319f851e8c1c3968c2a5b256e4a1`.
- `libusbex.exe`: `ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706`.
- `libusb0.dll`: `fc4d38225ecc729970930d991994fd63623a789551b23a7ed5d2a6c4b6e6d1f7`.
- `AdbWinApi.dll`: `d60103a5e99bc9888f786ee916f5d6e45493c3247972cb053833803de7e95cf9`.
- `AdbWinUsbApi.dll`: `25207c506d29c4e8dceb61b4bd50e8669ba26012988a43fbf26a890b1e60fc97`.

Google's original `NOTICE.txt` is retained. `COPYING_LGPL.txt` is unchanged LGPLv3 text from the current libusb-win32 source; it has not been matched to the 1.2.6.0 release notice or used to authenticate the local DLL. `libusbex.exe` is supplied as provided; its separate origin/license is not established. No project-wide license is assigned to these vendor files.

This publication adds downloadable files, not an OSDSS execution adapter, automatic USB-driver installer or complete 10016 repair. Static file checks do not establish hardware/firmware compatibility.

[File manifest](manifest.json) · Included notices and license text: [COPYING_LGPL.txt](COPYING_LGPL.txt) · [NOTICE.txt](NOTICE.txt) · [GPLv3 text referenced by LGPLv3](../../../../LICENSE)

Model file pages: [Air 2 / WM231](../../../../assets/camera-service/dji-air-2/README.md) · [Air 2S / WM232](../../../../assets/camera-service/dji-air-2s/README.md)
