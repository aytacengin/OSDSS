# DJI Air 2S फ़ाइलें (WM232)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.ar.md)

</div>

नीचे आवश्यक camera-service reference file चुनें: मॉडल का calibration archive या अलग E1E फ़ाइल।

## डाउनलोड

| फ़ाइल | प्रकार | बाइट | डाउनलोड |
| --- | --- | --- | --- |
| `air2s-wm232-cali.zip` | कैलिब्रेशन इमेज आर्काइव | 3,854,069 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |
| `e1e-bootarea.img.pro.enc` | अस्थायी boot/recovery संदर्भ | 163,840 | [डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

ZIP में मूल `cali.img` और `manifest.json` हैं। निकाली गई इमेज **67,108,864 bytes** की है।

Air 2 (`WM231`) में `factory.img` और Air 2S (`WM232`) में `cali.img` है। ये अलग filesystem images हैं: Air 2 में camera calibration और board identity; Air 2S में vision, ToF और RF calibration data भी है।

`e1e-bootarea.img.pro.enc` अलग **163,840-byte** अस्थायी boot/recovery संदर्भ है। दोनों Air folders में E1E के bytes समान हैं; यह ZIP के भीतर की calibration image नहीं है।

## फ़ाइल पहचान और दायरा

SHA-256:

- `air2s-wm232-cali.zip`: `932fcbd34cbf3eacd79483348a22a1eb5d6ece03f837468f170f6b73ee62a8d0`.
- `cali.img`: `d16c82fcd66ee9302fd6ee6df4fa07bd3fce5d94748fbfb759a92edbb4bb89de`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

फ़ाइलें reference bytes सुरक्षित रखती हैं और calibration image में template की मूल camera identity बनी रहती है। ये universal camera templates, पूर्ण executable 10016 repair या hardware/firmware compatibility का प्रमाण नहीं हैं; source hashes निर्माता की असली stock file होने की पुष्टि नहीं करते।

[मॉडल metadata](manifest.json) · [सभी camera-service फ़ाइलें](../../../docs/air-camera-files.hi.md)

## साझा Windows x86 reference helpers

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 और Air 2S इन downloadable helper files को साझा करते हैं। Legacy `libusb0.dll` Python libusb1 support से अलग है; ये downloads OS USB driver install नहीं करते।

[Air helper files और विवरण](../../tools/windows-x86/air-camera-service/README.hi.md)
