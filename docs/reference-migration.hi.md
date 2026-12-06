# मुख्य संदर्भ और स्थानांतरण

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

DJI Service Tool मुख्य संदर्भ है: connection/protocol, model registry, gimbal और parameter editor। शुरुआती OSDSS आधार ने नाम/कोड metadata और वास्तु सीख उपयोग की; अब चुने हुए सामान्य service implementations स्वतंत्र library components के रूप में स्थानांतरित हैं। मूल app को पूरा import/execute नहीं किया जाता। Python AST literals से चुनी घोषणाएँ: 57 मुख्य और 2 अतिरिक्त Android aircraft codes, controllers बाहर। Hash, code differences और board filename hints [catalog](../src/drone_service/reference_catalog.json) में हैं; अपुष्ट mapping `unmapped` है। सभी historical backups/binaries/analysis folders का audit नहीं हुआ।

**स्थानांतरित executable components और files:** `live_transport` explicit serial/COM तथा LibUSB endpoint selection और bounded I/O देता है; `identity` aircraft model पढ़ता है। `camera_service.air2` और `camera_service.air2s` सामान्य camera identity तथा read-only local image inspection functions लाते हैं। `parameter_service` indexed count/definition/value/list/backup और decoded type/bounds, matching acknowledgment तथा readback सहित एक numeric value लिखने का कार्य देता है। Parameter CLI trial profiles WM231, WM232, WM162 और WA140 हैं। `gimbal_service` केवल WM162 reference test context में सामान्य zero-point centering लाता है; यह general/advanced calibration से अलग है। स्रोत और adaptations modules में, runtime limits [सामान्य सेवा मार्गदर्शिका](normal-services.hi.md) में दर्ज हैं।

वास्तविक reference image archives `assets/camera-service/` में हैं: Air 2 / WM231 के लिए `factory.img`, Air 2S / WM232 के लिए `cali.img`। दिए गए image contents अपरिवर्तित रहते हैं और file-size/hash manifests शामिल हैं। [Air camera files](air-camera-files.hi.md) प्रत्येक archive और model distinction दिखाता है। ये files मौजूद होना पूर्ण 10016 मरम्मत का implementation नहीं है।

यह migration केवल चुने components का है, मूल परियोजना की सभी capabilities या files का नहीं। इंटरफ़ेस और स्थानीय अल्फ़ा बिल्ड अब हैं, पर पूर्ण 10016 मरम्मत और सभी मॉड्यूल का कार्यान्वयन अभी शेष है। Tests simulated connections और local assets उपयोग करते हैं; OSDSS में किसी model/firmware combination का वास्तविक उपकरण पर सत्यापन नहीं है।

Android folder और APK अलग versions हैं। Recognition, साझा flow और operation boundaries जाँचे; desktop exclusions तथा source-reported tests अलग हैं। [विवरण](advanced-gimbal.hi.md)। साझा advanced क्रम अब `advanced_gimbal_service` में port हुआ है और भौतिक निर्देश callbacks से आते हैं। Android UI, APK और Android USB-host/permission layer migrate नहीं हुई।

हर घटक का file/author, permission/license, vendor binaries सहित dependencies, अलग किए जाने वाले UI/activation/account/payment संबंध, model/firmware assumptions, offline tests और अलग hardware evidence लिखें। Source/behavior/compatibility review से पहले command implementation न लें; attribution रखें।

दिए गए 48 बोर्ड दस्तावेज़ (29 PCB और 19 PDF) अब मूल पथ और फ़ाइल बाइट सहित रिपॉज़िटरी में हैं। स्पष्ट मॉडल लेबल और मेंटेनर द्वारा पहचाना Phantom 4 Pro IMU संबंध मेटाडेटा हैं, बोर्ड रिविज़न सत्यापन नहीं। [बोर्ड लाइब्रेरी](../assets/board-library/README.hi.md)।

दिए गए दोनों BatteryKiller EXE चलाए बिना स्थिर रूप से जाँचे गए। सामान्य CP2112/SBS रीडिंग अब स्वतंत्र Python कार्यान्वयन है। ReadInfo क्रम से चार सेल रजिस्टर मैपिंग मिले; अलग ReadFW और CellVoltage हैंडलर खाली थे। पाँच मूल managed-resource PNG अपरिवर्तित निकाले गए और दोनों संस्करणों में टैब/कंट्रोल संबंध समान हैं। संदर्भ EXE/DLL बैटरी रनटाइम के रूप में आयात नहीं किए जाते। [बैटरी मार्गदर्शिका](battery-service.hi.md). [dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) संबंधित open-source उदाहरण है, मुख्य codebase या dependency नहीं।

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।
