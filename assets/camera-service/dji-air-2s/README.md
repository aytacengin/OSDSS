# DJI Air 2S files (WM232)

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.ar.md)

</div>

Choose the camera-service reference file you need below: the model-specific calibration archive or the separate E1E file.

## Downloads

| File | Type | Bytes | Download |
| --- | --- | --- | --- |
| `air2s-wm232-cali.zip` | Calibration image archive | 3,854,069 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |
| `e1e-bootarea.img.pro.enc` | Temporary boot/recovery reference | 163,840 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

The ZIP contains the original `cali.img` and `manifest.json`. The extracted image is **67,108,864 bytes**.

Air 2 (`WM231`) uses `factory.img`; Air 2S (`WM232`) uses `cali.img`. These are different filesystem images: Air 2 contains camera calibration and board identity; Air 2S also contains vision, ToF and RF calibration data.

`e1e-bootarea.img.pro.enc` is a separate **163,840-byte** temporary boot/recovery reference. The same E1E bytes are present in both Air folders; this file is not the calibration image inside the ZIP.

## File identity and scope

SHA-256:

- `air2s-wm232-cali.zip`: `932fcbd34cbf3eacd79483348a22a1eb5d6ece03f837468f170f6b73ee62a8d0`.
- `cali.img`: `d16c82fcd66ee9302fd6ee6df4fa07bd3fce5d94748fbfb759a92edbb4bb89de`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

The files preserve the reference bytes; the calibration image retains the original template camera identity. They are not universal camera templates, a complete executable 10016 repair or evidence of hardware/firmware compatibility; source hashes do not establish manufacturer stock authenticity.

[Model metadata](manifest.json) · [All camera-service files](../../../docs/air-camera-files.md)

## Shared Windows x86 reference helpers

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 and Air 2S share these downloadable helper files. The legacy `libusb0.dll` is separate from Python's libusb1 support; these file downloads do not install an OS USB driver.

[Air helper files and details](../../tools/windows-x86/air-camera-service/README.md)
