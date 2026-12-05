# Air 2 और Air 2S कैमरा स्रोत कोड और इमेज डाउनलोड

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

यह पृष्ठ मॉडल के अनुसार अलग की गई वास्तविक संदर्भ इमेज फ़ाइलें और केवल पढ़ने वाले Python घटक देता है। यह पूर्ण, चलाने योग्य 10016 मरम्मत प्रक्रिया नहीं है।

## डाउनलोड और मॉडल का अंतर

| ड्रोन | कोड | संदर्भ इमेज | निकालने के बाद आकार | डाउनलोड |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 बाइट | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 बाइट | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2s-wm232-cali.zip) |

हर ZIP में संबंधित मूल इमेज और `manifest.json` है। इमेज के बाइट रखरखावकर्ता के संदर्भ संग्रह की फ़ाइल से अपरिवर्तित हैं। [फ़ाइल सूची](../assets/camera-service/manifest.json) में मॉडल, फ़ाइल नाम, आकार और इमेज/आर्काइव के SHA-256 दर्ज हैं।

Air 2 इमेज में कैमरा कैलिब्रेशन डेटा और बोर्ड पहचान है। Air 2S इमेज में vision, ToF और RF कैलिब्रेशन डेटा भी है। ये अलग फ़ाइल-सिस्टम स्नैपशॉट हैं और एक-दूसरे की जगह इस्तेमाल नहीं किए जा सकते। दोनों में मूल टेम्पलेट कैमरा पहचान रहती है; ये हर कैमरे या firmware के लिए सार्वभौमिक कैलिब्रेशन फ़ाइलें नहीं हैं।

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

ऑफ़लाइन परीक्षण इमेज/आर्काइव की अखंडता और अनुकरण किए गए कनेक्शन से सीरियल-नंबर उत्तर पढ़ने को जाँचते हैं। वे वास्तविक डिवाइस पर सफल मरम्मत सिद्ध नहीं करते। इस बदलाव में boot loader, boot image, partition writing या image personalization प्रक्रिया शामिल नहीं है। प्रोफ़ाइलों में `gimbal_errors.clear_after_repair` की स्थिति `planned` ही है।

[10016 मॉडल रिकॉर्ड](error-10016.hi.md) और [परीक्षण मार्गदर्शिका](testing.hi.md) देखें।
