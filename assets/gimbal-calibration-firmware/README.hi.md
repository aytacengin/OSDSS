# कैलिब्रेशन फ़र्मवेयर कैटलॉग

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

शुरुआती कैटलॉग खाली है: यहाँ अभी कैलिब्रेशन फ़र्मवेयर नहीं जोड़ा गया है। हर ड्रोन प्रोफ़ाइल के रिकॉर्ड अलग रहते हैं; क्रम संख्यात्मक ARB स्तर और फिर प्राकृतिक संस्करण क्रम से है।

मॉडल और ARB की जानकारी रखरखावकर्ता देता है; सॉफ़्टवेयर उपकरण से ARB नहीं पढ़ता और फ़ाइल नाम से अनुमान नहीं लगाता। SHA-256 और सटीक आकार जाँच फ़ाइल की पहचान सत्यापित करती है, निर्माता हस्ताक्षर या हार्डवेयर संगतता नहीं।

मूल कैटलॉग में `schema_version: 1` और `firmware` सूची है। प्रत्येक रिकॉर्ड में:

```json
{"schema_version": 1, "firmware": []}
```

- `id`, `profile_id`, `model_code`: अद्वितीय रिकॉर्ड और सटीक ड्रोन प्रोफ़ाइल/कोड
- `arb`: शून्य या धनात्मक पूर्णांक ARB घोषणा
- `version`, `filename`: संस्करण और अपरिवर्तित फ़ाइल नाम
- `size_bytes`, `sha256`: बाइट संख्या और SHA-256
- `download_url`: परियोजना डाउनलोड पता
- `purpose`: हमेशा `gimbal_calibration`
- `model_arb_basis`, `vendor_signature_verified`: हमेशा `user_declared` और `false`
- `compatibility_source`: घोषणा स्रोत का वैकल्पिक विवरण

रिपॉज़िटरी के मूल फ़ोल्डर में वास्तविक प्रोफ़ाइल, ARB स्तर और संस्करण के साथ मौजूदा फ़ाइल पंजीकृत करें:

```bash
python tools/register_calibration_firmware.py --file FILE --profile PROFILE --arb LEVEL --version VERSION
```

100 MiB से छोटी फ़ाइलें बिना बदलाव `PROFILE/arb-N/VERSION/FILENAME` में कॉपी होती हैं। 100 MiB या बड़ी फ़ाइलों के लिए `--download-url EXISTING_RELEASE_URL` आवश्यक है; वे Git में कॉपी नहीं होतीं। पंजीकरण फ़ाइल अपलोड या निष्पादित नहीं करता। डाउनलोड केवल इस परियोजना के raw assets/releases से होते हैं और सटीक आकार तथा SHA-256 जाँचे जाते हैं।

कैलिब्रेशन फ़र्मवेयर कैटलॉग और पंजीकरण/डाउनलोड इंजन उपलब्ध हैं; शुरुआती कैटलॉग खाली है। यह अपडेट अंतर्निहित फ़्लैशिंग प्रक्रिया तैयार होने का दावा नहीं करता।

[catalog.json](catalog.json) · [इंटरफ़ेस गाइड](../../examples/reference-ui/README.hi.md)
