# Windows x86 के लिए Google fastboot 33.0.3

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.ar.md)

</div>

इस folder में Google के आधिकारिक Android SDK Platform-Tools 33.0.3 Windows archive की चुनी हुई अपरिवर्तित files हैं। यह अलग सामान्य tool bundle है; OSDSS fastboot runtime adapter या पूर्ण 10016 repair workflow लागू नहीं है।

## फ़ाइलें डाउनलोड करें

| फ़ाइल | बाइट | डाउनलोड |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/fastboot.exe) |
| `AdbWinApi.dll` | 97,792 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinUsbApi.dll) |
| `NOTICE.txt` | 1,073,883 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/NOTICE.txt) |
| `source.properties` | 38 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/source.properties) |
| `manifest.json` | — | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/manifest.json) |

`fastboot.exe`, `AdbWinApi.dll` और `AdbWinUsbApi.dll` को एक ही folder में रखें। दोनों companion DLL उसी upstream archive से हैं। `NOTICE.txt` और `source.properties` सुरक्षित रखें; `manifest.json` स्रोत और file hashes दर्ज करता है।

Executable और दोनों companion DLL Windows x86 PE files हैं। Windows system libraries/UCRT और उचित device driver फिर भी आवश्यक हैं। यह bundle OS USB device driver install या bind नहीं करता, permissions नहीं बदलता और DJI model/firmware compatibility सिद्ध नहीं करता। इस आधिकारिक Google bundle में `libusbex` नहीं है; अलग Air reference bundle में यह file है। किसी bundle को invoke करने वाला OSDSS execution adapter नहीं है। [Air helper files और विवरण](../air-camera-service/README.hi.md).

## स्रोत और जाँच

दिए गए reference के `fastboot.exe` का hash अलग है। यहाँ files का स्रोत Google archive है; reference से समानता या उसके सीधे विकल्प की compatibility का दावा नहीं है।

[मूल Google archive](https://dl.google.com/android/repository/platform-tools_r33.0.3-windows.zip)

- ZIP SHA-256: `1e59afd40a74c5c0eab0a9fad3f0faf8a674267106e0b19921be9f67081808c2`.
- `fastboot.exe` SHA-256: `0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb`.

Static hashes और PE dependencies जाँचे गए हैं। यह device या repair testing नहीं है।

[फ़ाइल manifest](manifest.json) · [मूल notices](NOTICE.txt) · [सामान्य Python device services](../../../../docs/normal-services.hi.md)
