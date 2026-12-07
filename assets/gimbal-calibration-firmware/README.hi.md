# कैलिब्रेशन फ़र्मवेयर कैटलॉग

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

फ़र्मवेयर फ़्लैशर कंप्यूटर पर मौजूद पूरा पैकेज या मॉडल कैटलॉग से डाउनलोड की गई फ़ाइल लेता है। स्थानांतरण से पहले स्थानीय पैकेज में दर्ज मॉडल, संस्करण और ARB स्तर की जाँच होती है। Mini 2 SE और Mini 3 पुराने Mini अपडेट प्रोटोकॉल का उपयोग करते हैं। Mavic 3 Classic की अलग प्रोफ़ाइल है। तीनों नए स्थानांतरण पथ सिम्युलेटेड उपकरणों पर जाँचे गए हैं। इस रिलीज़ में इन तीन वास्तविक ड्रोन पर इंस्टॉलेशन नहीं परखा गया है।

कंप्यूटर से चुने गए पैकेज और कैटलॉग के पैकेज फ़र्मवेयर सूची में दिखते हैं। जुड़े हुए ड्रोन पर इंस्टॉलेशन शुरू करने के लिए पैकेज की पंक्ति में फ़्लैश बटन दबाएँ। प्रगति प्रतिशत में दिखती है। इंस्टॉलेशन पूरा होने पर पूर्ण बटन से विंडो बंद करें।

फ़र्मवेयर पृष्ठ खोलने या रीफ़्रेश करने पर जुड़े ड्रोन के मॉडल का Google Drive फ़ोल्डर पढ़ा जाता है। फ़ाइलें पहले ARB के संख्यात्मक स्तर और फिर संस्करण के क्रम में दिखती हैं। फ़्लैश दबाने पर चुना हुआ पैकेज डाउनलोड होता है। SHA-256 और पैकेज में दर्ज मॉडल, संस्करण व ARB की जाँच के बाद समर्थित ड्रोन पर अपडेट शुरू होता है। डाउनलोड, स्थानांतरण और इंस्टॉलेशन की प्रगति प्रतिशत में दिखती है।

साझा Drive फ़ोल्डर में हर मॉडल के लिए उसके पूरे नाम या मॉडल कोड वाला अलग फ़ोल्डर रखें। उदाहरण के लिए, Mini 3 की फ़ाइलें `Mini3` में और Mini 3 Pro की फ़ाइलें `Mini 3 Pro` में रखें। एक ही नाम वाले अलग प्रोफ़ाइल के लिए मॉडल कोड इस्तेमाल करें। पूरे `.bin` पैकेज के नाम की शुरुआत संस्करण से करें और उसमें केवल एक ARB स्तर लिखें, जैसे `V20.00.0400_Calibration-wm2605_ARB1.bin`। अगली बार रीफ़्रेश करने पर बदलाव दिखाई देंगे।

## अपने कैटलॉग के साथ बिल्ड बनाना

अपने Google Cloud प्रोजेक्ट में Google Drive API v3 चालू करें और केवल इसी API के लिए अपनी कुंजी बनाएँ। कैटलॉग फ़ोल्डर और उसकी फ़ाइलों को सार्वजनिक रूप से पढ़ने की अनुमति दें। सर्वर पर PHP cURL चालू करें और `server/firmware/firmware-drive.php` को `public_html/api/` में अपलोड करें। अपनी कुंजी सर्वर के `OSDSS_DRIVE_API_KEY` परिवेश चर में या वेब रूट के बाहर `0600` अनुमति वाली फ़ाइल `~/osdss-drive-key.txt` में रखें। PHP में `DRIVE_ROOT` को अपनी Drive फ़ोल्डर आईडी और `MEDIA_ENDPOINT` को अपने HTTPS सेवा पते पर सेट करें। बिल्ड बनाने से पहले `src/drone_service/calibration_firmware.py` में `DRIVE_SERVICE` को उसी पते पर सेट करें। कुंजी को Git या EXE में शामिल न करें।

## स्थिर कैटलॉग में पैकेज दर्ज करना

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

स्थानांतरण से पहले रनटाइम वास्तविक ड्रोन मॉडल पढ़कर जाँचता है। केवल स्थानांतरण पूरा होना सफलता नहीं है: स्थानांतरण, स्थापना और संस्करण सत्यापन के प्रमाण अलग रहते हैं। `--demo` में Firmware इस पैनल के बजाय स्थानीय कार्रवाई मेटाडेटा दिखाता है और कोई नेटवर्क/उपकरण कार्रवाई नहीं करता।

[catalog.json](catalog.json) · [इंटरफ़ेस गाइड](../../examples/reference-ui/README.hi.md)
