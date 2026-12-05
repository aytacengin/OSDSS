# DJI Mini 4 Pro फ़ाइलें (WA140)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.ar.md)

</div>

नीचे से आवश्यक फ़ाइल चुनें। `.cali` इस folder में मौजूद static JSON camera-calibration template है। अलग `.sig` firmware file GitHub Releases से डाउनलोड होती है; यह E1E boot image नहीं है।

## डाउनलोड

| फ़ाइल | प्रकार | बाइट | डाउनलोड |
| --- | --- | --- | --- |
| `mini4p.cali` | JSON कैलिब्रेशन टेम्पलेट | 1,038,948 | [टेम्पलेट डाउनलोड](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | अलग firmware फ़ाइल | 165,668,256 | [Firmware डाउनलोड](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

हर `.sig` file 100 MiB से बड़ी है, इसलिए वह Git checkout के बाहर `camera-service-firmware-v1` release asset है। **`git clone` और GitHub “Code → Download ZIP” में यह फ़ाइल नहीं मिलती।** ऊपर का firmware download link उपयोग करें। इस model folder में `.cali` template, metadata और सीधे download links हैं।

## फ़ाइल पहचान और दायरा

Firmware को reference v3_4 EXE के CArchive `fw` members से EXE चलाए बिना और bytes बदले बिना निकाला गया। इसके bytes संबंधित reference `cali_fw` copy से भी मिलते हैं। Source EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`।

SHA-256:

- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

ये hashes दी गई फ़ाइलों की पहचान बताते हैं; manufacturer signature की प्रामाणिकता या hardware/firmware compatibility सत्यापित नहीं करते। इस प्रकाशन में अलग फ़ाइलें हैं, executable access या पूर्ण 10016 repair workflow नहीं।

Mini 4 Pro template अपना मूल `SERIAL_NUMBER` field रखता है; यह हर camera पर सीधे लिखने योग्य सार्वभौमिक template नहीं है।

[मॉडल metadata](manifest.json) · [सभी camera-service फ़ाइलें](../../../docs/air-camera-files.hi.md)
