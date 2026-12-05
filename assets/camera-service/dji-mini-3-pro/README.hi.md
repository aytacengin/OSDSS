# DJI Mini 3 Pro फ़ाइलें (WM162)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.ar.md)

</div>

नीचे से आवश्यक फ़ाइल चुनें। `.cali` इस folder में मौजूद static JSON camera-calibration template है। अलग `.sig` firmware file GitHub Releases से डाउनलोड होती है; यह E1E boot image नहीं है।

## डाउनलोड

| फ़ाइल | प्रकार | बाइट | डाउनलोड |
| --- | --- | --- | --- |
| `mini3p.cali` | JSON कैलिब्रेशन टेम्पलेट | 1,282,413 | [टेम्पलेट डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | अलग firmware फ़ाइल | 221,913,280 | [Firmware डाउनलोड](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |

हर `.sig` file 100 MiB से बड़ी है, इसलिए वह Git checkout के बाहर `camera-service-firmware-v1` release asset है। **`git clone` और GitHub “Code → Download ZIP” में यह फ़ाइल नहीं मिलती।** ऊपर का firmware download link उपयोग करें। इस model folder में `.cali` template, metadata और सीधे download links हैं।

## फ़ाइल पहचान और दायरा

Firmware को reference v3_4 EXE के CArchive `fw` members से EXE चलाए बिना और bytes बदले बिना निकाला गया। इसके bytes संबंधित reference `cali_fw` copy से भी मिलते हैं। Source EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`।

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.

ये hashes दी गई फ़ाइलों की पहचान बताते हैं; manufacturer signature की प्रामाणिकता या hardware/firmware compatibility सत्यापित नहीं करते। इस प्रकाशन में अलग फ़ाइलें हैं, executable access या पूर्ण 10016 repair workflow नहीं।

Mini 3 Pro calibration template अपरिवर्तित है; यह हर camera पर सीधे लिखने योग्य सार्वभौमिक template नहीं है।

[मॉडल metadata](manifest.json) · [सभी camera-service फ़ाइलें](../../../docs/air-camera-files.hi.md)
