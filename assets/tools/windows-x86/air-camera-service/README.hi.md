# Windows x86 के लिए Air camera-service reference helpers

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.ar.md)

</div>

इस folder में DJI Air 2 (`WM231`) और Air 2S (`WM232`) के अलग reference helper files हैं। Reference के `fastboot.exe` और `libusbex.exe` अपरिवर्तित हैं, साथ में Windows x86 companion libraries हैं। किसी Mini model को इस bundle से map नहीं किया गया।

## डाउनलोड

| फ़ाइल | बाइट | डाउनलोड |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) |
| `libusbex.exe` | 149,504 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) |
| `libusb0.dll` | 65,592 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) |
| `AdbWinApi.dll` | 97,792 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll) |

पाँचों executable/library files एक folder में रखें। `libusb0.dll` legacy user-space libusb0 interface देता है; यह Python `transport` extra की libusb1 library से अलग है।

## फ़ाइल पहचान और स्रोत

Air reference fastboot के executable section contents और imports Google Platform-Tools 33.0.3 से समान हैं; `SizeOfCode` / `CheckSum` में चार PE-header bytes अलग हैं। दी गई reference file के bytes बदले नहीं गए। Android DLL आधिकारिक Google archive से हैं; manifest libusb0 स्रोत और upstream verification की सीमाएँ दर्ज करता है।

SHA-256:

- `fastboot.exe`: `3b14a75b128a2064c60e866029a6ebc7e973319f851e8c1c3968c2a5b256e4a1`.
- `libusbex.exe`: `ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706`.
- `libusb0.dll`: `fc4d38225ecc729970930d991994fd63623a789551b23a7ed5d2a6c4b6e6d1f7`.
- `AdbWinApi.dll`: `d60103a5e99bc9888f786ee916f5d6e45493c3247972cb053833803de7e95cf9`.
- `AdbWinUsbApi.dll`: `25207c506d29c4e8dceb61b4bd50e8669ba26012988a43fbf26a890b1e60fc97`.

Google का मूल `NOTICE.txt` रखा गया है। `COPYING_LGPL.txt` वर्तमान libusb-win32 स्रोत का अपरिवर्तित LGPLv3 text है; यह 1.2.6.0 release notice से match नहीं किया गया और local DLL को authenticate नहीं करता। `libusbex.exe` दिए गए रूप में है; उसका अलग origin/license स्थापित नहीं है। इन vendor files पर project-wide license लागू नहीं किया गया।

यह प्रकाशन downloadable files देता है, OSDSS execution adapter, automatic USB-driver installer या पूर्ण 10016 repair नहीं। Static file checks hardware/firmware compatibility सिद्ध नहीं करते।

[फ़ाइल manifest](manifest.json) · साथ दिए notices और license text: [COPYING_LGPL.txt](COPYING_LGPL.txt) · [NOTICE.txt](NOTICE.txt) · [LGPLv3 में संदर्भित GPLv3 text](../../../../LICENSE)

मॉडल फ़ाइल पृष्ठ: [Air 2 / WM231](../../../../assets/camera-service/dji-air-2/README.hi.md) · [Air 2S / WM232](../../../../assets/camera-service/dji-air-2s/README.hi.md)
