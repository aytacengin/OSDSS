# DJI Air 2 फ़ाइलें (WM231)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2/README.ar.md)

</div>

नीचे आवश्यक camera-service reference file चुनें: मॉडल का calibration archive या अलग E1E फ़ाइल।

## डाउनलोड

| फ़ाइल | प्रकार | बाइट | डाउनलोड |
| --- | --- | --- | --- |
| `air2-wm231-factory.zip` | कैलिब्रेशन इमेज आर्काइव | 248,345 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| `e1e-bootarea.img.pro.enc` | अस्थायी boot/recovery संदर्भ | 163,840 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |

ZIP में मूल `factory.img` और `manifest.json` हैं। निकाली गई इमेज **17,563,648 bytes** की है।

Air 2 (`WM231`) में `factory.img` और Air 2S (`WM232`) में `cali.img` है। ये अलग filesystem images हैं: Air 2 में camera calibration और board identity; Air 2S में vision, ToF और RF calibration data भी है।

`e1e-bootarea.img.pro.enc` अलग **163,840-byte** अस्थायी boot/recovery संदर्भ है। दोनों Air folders में E1E के bytes समान हैं; यह ZIP के भीतर की calibration image नहीं है।

## फ़ाइल पहचान और दायरा

SHA-256:

- `air2-wm231-factory.zip`: `3eeb1bfbf14455ab35fd93153bde77dcd1eed81084eb18d15b7fdf4da8ff761c`.
- `factory.img`: `d295992743e40f0788952552e9bb842d1d4da07668d5ae9fd304a0ba88632a27`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

फ़ाइलें reference bytes सुरक्षित रखती हैं और calibration image में template की मूल camera identity बनी रहती है। ये universal camera templates, पूर्ण executable 10016 repair या hardware/firmware compatibility का प्रमाण नहीं हैं; source hashes निर्माता की असली stock file होने की पुष्टि नहीं करते।

[मॉडल metadata](manifest.json) · [सभी camera-service फ़ाइलें](../../../docs/air-camera-files.hi.md)

## साझा Windows x86 reference helpers

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 और Air 2S इन downloadable helper files को साझा करते हैं। Legacy `libusb0.dll` Python libusb1 support से अलग है; ये downloads OS USB driver install नहीं करते।

[Air helper files और विवरण](../../tools/windows-x86/air-camera-service/README.hi.md)
