# मॉडल के अनुसार कैमरा सेवा फ़ाइलें

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

यह पृष्ठ चार aircraft फ़ोल्डरों में वास्तविक संदर्भ फ़ाइलें और Air 2/Air 2S के read-only Python घटक देता है। Air calibration filesystem images, Air E1E boot/recovery संदर्भ और Mini JSON calibration templates अलग फ़ाइल प्रकार हैं। ये फ़ाइलें पूर्ण executable 10016 repair नहीं देतीं।

## डाउनलोड और मॉडल का अंतर

| ड्रोन | कोड | संदर्भ इमेज | निकालने के बाद आकार | डाउनलोड |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 बाइट | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 बाइट | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |

हर ZIP में संबंधित मूल इमेज और `manifest.json` है। इमेज के bytes रखरखावकर्ता के संदर्भ संग्रह से अपरिवर्तित हैं। [फ़ाइल सूची](../assets/camera-service/manifest.json) model/file metadata और hashes दर्ज करती है; हर device folder का अपना `manifest.json` भी है।

Air 2 इमेज में कैमरा कैलिब्रेशन डेटा और बोर्ड पहचान है। Air 2S इमेज में vision, ToF और RF कैलिब्रेशन डेटा भी है। ये अलग फ़ाइल-सिस्टम स्नैपशॉट हैं और एक-दूसरे की जगह इस्तेमाल नहीं किए जा सकते। दोनों में मूल टेम्पलेट कैमरा पहचान रहती है; ये हर कैमरे या firmware के लिए सार्वभौमिक कैलिब्रेशन फ़ाइलें नहीं हैं।

## डिवाइस फ़ोल्डर और E1E संदर्भ फ़ाइल

`assets/camera-service` में चार device-named फ़ोल्डर हैं: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` और `dji-mini-4-pro/`। हर फ़ोल्डर में वास्तविक संदर्भ फ़ाइलें हैं। ZIP नाम और भीतर के `factory.img` / `cali.img` नहीं बदले; Air डाउनलोड पथों में अब device folder जुड़ा है।

हर Air फ़ोल्डर में संदर्भ परियोजना के अस्थायी camera-service boot/recovery संसाधनों की वही **163,840-बाइट** E1E फ़ाइल `e1e-bootarea.img.pro.enc` भी है। यह अलग boot-संबंधी संदर्भ फ़ाइल है, किसी मॉडल की calibration filesystem image नहीं।

| ड्रोन | फ़ोल्डर | डाउनलोड |
| --- | --- | --- |
| DJI Air 2 / `WM231` | `dji-air-2/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |
| DJI Air 2S / `WM232` | `dji-air-2s/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

दोनों प्रतियों का SHA-256 `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb` है। स्रोत bytes से मिलान केवल फ़ाइल पहचान बताता है; यह निर्माता की असली stock फ़ाइल, firmware compatibility या सफल वास्तविक उपकरण परीक्षण का प्रमाण नहीं। फ़ाइल उपलब्ध होने से bootloader adapter, partition-writing प्रक्रिया या automatic 10016 repair लागू नहीं होता। नीचे के read-only image helpers `factory.img` / `cali.img` के लिए हैं; वे E1E को parse या launch नहीं करते।

## Mini JSON कैलिब्रेशन टेम्पलेट

`mini3p.cali` और `mini4p.cali` में स्थिर JSON camera calibration tables हैं। Model mapping स्रोत के `MINI_CALI_PROFILES` / `cali_hazirlama` constants से जाँची गई है। ये अलग models के templates हैं, Air E1E फ़ाइलें या boot images नहीं। अलग `.sig` firmware downloads नीचे दिए गए हैं। Templates प्रकाशित करने से device writing या automatic repair workflow लागू नहीं होता और model/firmware hardware compatibility सिद्ध नहीं होती। Mini 3 Pro template अपरिवर्तित है और Mini 4 Pro template का मूल `SERIAL_NUMBER` field सुरक्षित है; कोई भी हर कैमरे पर सीधे लिखने योग्य सार्वभौमिक फ़ाइल नहीं है।

| ड्रोन | कोड | फ़ाइल | बाइट | डाउनलोड |
| --- | --- | --- | --- | --- |
| DJI Mini 3 Pro | `WM162` | `mini3p.cali` | 1,282,413 | [Mini 3 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| DJI Mini 4 Pro | `WA140` | `mini4p.cali` | 1,038,948 | [Mini 4 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.

## अलग Mini firmware फ़ाइलें

नीचे दी गई अपरिवर्तित `.sig` files दिखाए गए सटीक models के अलग firmware downloads हैं। ये Mini JSON `.cali` templates और Air E1E reference से अलग हैं। हर model folder में metadata और links हैं; firmware binaries स्वयं GitHub Release assets हैं।

| फ़ाइल | ड्रोन / कोड | बाइट | डाउनलोड |
| --- | --- | --- | --- |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | DJI Mini 3 Pro / `WM162` | 221,913,280 | [Firmware डाउनलोड](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | DJI Mini 4 Pro / `WA140` | 165,668,256 | [Firmware डाउनलोड](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

हर `.sig` file 100 MiB से बड़ी है, इसलिए वह Git checkout के बाहर `camera-service-firmware-v1` release asset है। **`git clone` और GitHub “Code → Download ZIP” में यह फ़ाइल नहीं मिलती।** ऊपर का firmware download link उपयोग करें। हर model folder में उसका `.cali` template, metadata और सीधे download links हैं।

SHA-256:

- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

Firmware को reference v3_4 EXE के CArchive `fw` members से EXE चलाए बिना और bytes बदले बिना निकाला गया। इसके bytes संबंधित reference `cali_fw` copy से भी मिलते हैं। Source EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`।

ये hashes दी गई फ़ाइलों की पहचान बताते हैं; manufacturer signature की प्रामाणिकता या hardware/firmware compatibility सत्यापित नहीं करते। इस प्रकाशन में अलग फ़ाइलें हैं, executable access या पूर्ण 10016 repair workflow नहीं।

[DJI Mini 3 Pro (WM162)](../assets/camera-service/dji-mini-3-pro/README.hi.md) · [DJI Mini 4 Pro (WA140)](../assets/camera-service/dji-mini-4-pro/README.hi.md)

## केवल पढ़ने वाला स्रोत कोड

[Python स्रोत](../src/drone_service/camera_service/__init__.py) में संदर्भ परियोजना से लिए गए अलग `air2` और `air2s` मॉड्यूल हैं। हर मॉड्यूल देता है:

- अपने मॉडल के `MODEL_CODE` और `IMAGE_NAME`।
- स्थानीय इमेज में कैमरा पहचान पढ़ने के लिए `packaged_camera_serial(path)`।
- मौजूदा कनेक्शन से कैमरा पहचान पूछने के लिए `read_camera_serial(transport, timeout=6.0)`।

लाइब्रेरी स्थापित करके इमेज आर्काइव स्थानीय रूप से निकालने के बाद यह उदाहरण केवल फ़ाइलें पढ़ता है:

```python
from pathlib import Path
from drone_service.camera_service import air2, air2s

print(air2.MODEL_CODE, air2.IMAGE_NAME)
print(air2.packaged_camera_serial(Path("factory.img")))
print(air2s.MODEL_CODE, air2s.IMAGE_NAME)
print(air2s.packaged_camera_serial(Path("cali.img")))
```

लौटी हुई पहचान इमेज मेटाडेटा है, संगतता का प्रमाण नहीं। ये फ़ंक्शन इमेज नहीं बदलते।

डिवाइस क्वेरी के लिए पहले से खुला कनेक्शन चाहिए, जिसमें `read(size)`, `write(bytes)` और वैकल्पिक `reset_input_buffer()` हों। असली ड्रोन चुनना और सत्यापित करना कॉल करने वाले अनुप्रयोग की ज़िम्मेदारी है; यह घटक ड्राइवर नहीं खोलता और डिवाइस नहीं चुनता। टाइमआउट हर प्रयास पर लागू होता है; अधिकतम तीन प्रयास होते हैं। पहचान का उपसर्ग प्रमाणीकरण नहीं है।

## दायरा और सत्यापन

ऑफ़लाइन परीक्षण इमेज/आर्काइव की अखंडता और अनुकरण किए गए कनेक्शन से सीरियल-नंबर उत्तर पढ़ने को जाँचते हैं। वे वास्तविक डिवाइस पर सफल मरम्मत सिद्ध नहीं करते। ऊपर बताई E1E boot-संबंधी संदर्भ फ़ाइल शामिल है। Bootloader driver, partition writing या image personalization प्रक्रिया लागू नहीं है। प्रोफ़ाइलों में `gimbal_errors.clear_after_repair` की स्थिति `planned` ही है।

[10016 मॉडल रिकॉर्ड](error-10016.hi.md) और [परीक्षण मार्गदर्शिका](testing.hi.md) देखें।
