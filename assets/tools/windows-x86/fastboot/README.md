# Google fastboot 33.0.3 for Windows x86

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.ar.md)

</div>

This folder contains selected, unchanged files from Google's official Android SDK Platform-Tools 33.0.3 Windows archive. It is a standalone generic tool bundle; no OSDSS fastboot runtime adapter or complete 10016 repair workflow is implemented.

## Download the files

| File | Bytes | Download |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/fastboot.exe) |
| `AdbWinApi.dll` | 97,792 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinUsbApi.dll) |
| `NOTICE.txt` | 1,073,883 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/NOTICE.txt) |
| `source.properties` | 38 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/source.properties) |
| `manifest.json` | — | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/manifest.json) |

Keep `fastboot.exe`, `AdbWinApi.dll` and `AdbWinUsbApi.dll` together in the same folder. Both companion DLLs come from the same upstream archive. Preserve `NOTICE.txt` and `source.properties` with the files; `manifest.json` records their provenance and hashes.

The executable and its two companion DLLs are Windows x86 PE files. They still depend on Windows system libraries/UCRT and a suitable device driver. This bundle does not install or bind an operating-system USB driver, change permissions or establish DJI model/firmware compatibility. This official Google bundle does not contain `libusbex`; the separate Air reference bundle includes that file. No OSDSS execution adapter invokes either bundle. [Air helper files and details](../air-camera-service/README.md).

## Source and checks

The `fastboot.exe` inside the supplied reference has a different hash. The files here use the Google archive as their source; source equivalence or drop-in compatibility with the reference is not claimed.

[Original Google archive](https://dl.google.com/android/repository/platform-tools_r33.0.3-windows.zip)

- ZIP SHA-256: `1e59afd40a74c5c0eab0a9fad3f0faf8a674267106e0b19921be9f67081808c2`.
- `fastboot.exe` SHA-256: `0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb`.

Static hashes and PE dependencies were checked. Those checks do not constitute device or repair testing.

[File manifest](manifest.json) · [Original notices](NOTICE.txt) · [Normal Python device services](../../../../docs/normal-services.md)
