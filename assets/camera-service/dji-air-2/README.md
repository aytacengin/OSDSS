# DJI Air 2 files (WM231)

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.ar.md)

</div>

Choose the camera-service reference file you need below: the model-specific calibration archive or the separate E1E file.

## Downloads

| File | Type | Bytes | Download |
| --- | --- | --- | --- |
| `air2-wm231-factory.zip` | Calibration image archive | 248,345 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| `e1e-bootarea.img.pro.enc` | Temporary boot/recovery reference | 163,840 | [Download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |

The ZIP contains the original `factory.img` and `manifest.json`. The extracted image is **17,563,648 bytes**.

Air 2 (`WM231`) uses `factory.img`; Air 2S (`WM232`) uses `cali.img`. These are different filesystem images: Air 2 contains camera calibration and board identity; Air 2S also contains vision, ToF and RF calibration data.

`e1e-bootarea.img.pro.enc` is a separate **163,840-byte** temporary boot/recovery reference. The same E1E bytes are present in both Air folders; this file is not the calibration image inside the ZIP.

## File identity and scope

SHA-256:

- `air2-wm231-factory.zip`: `3eeb1bfbf14455ab35fd93153bde77dcd1eed81084eb18d15b7fdf4da8ff761c`.
- `factory.img`: `d295992743e40f0788952552e9bb842d1d4da07668d5ae9fd304a0ba88632a27`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

The files preserve the reference bytes; the calibration image retains the original template camera identity. They are not universal camera templates, a complete executable 10016 repair or evidence of hardware/firmware compatibility; source hashes do not establish manufacturer stock authenticity.

[Model metadata](manifest.json) · [All camera-service files](../../../docs/air-camera-files.md)

## Shared Windows x86 reference helpers

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 and Air 2S share these downloadable helper files. The legacy `libusb0.dll` is separate from Python's libusb1 support; these file downloads do not install an OS USB driver.

[Air helper files and details](../../tools/windows-x86/air-camera-service/README.md)
