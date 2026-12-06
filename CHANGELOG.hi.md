# बदलाव सूची

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## अभी जारी नहीं

- बैटरी पैनल चुने CP2112 अडैप्टर से 32 मानक SBS फ़ील्ड पढ़ता है; चार सेल रजिस्टर केवल स्पष्ट चिप/संदर्भ प्रोफ़ाइल चुनने पर पढ़े जाते हैं। वास्तविक मान, अनुपलब्ध फ़ील्ड और त्रुटियाँ दिखाई जाती हैं; स्थानीय JSON/CSV रिपोर्ट और पाँच मूल पिनआउट चित्र उपलब्ध हैं। गणितीय अनुपात और सेल अंतर माप हैं, स्वास्थ्य निर्णय नहीं; फ़र्मवेयर अनुपलब्ध है और हार्डवेयर संगतता सत्यापित नहीं है। [बैटरी मार्गदर्शिका](docs/battery-service.hi.md).

- PCB अब Assembly (घटक लेआउट) दृश्य में खुलता है: स्रोत की घटक-आकृति रेखाएँ/चाप, दर्ज आकार/घुमाव वाले समर्थित गोल/आयताकार पैड और उपलब्ध बंद layer-28 बोर्ड सीमा दिखाई जाती है। Routing संख्यात्मक स्रोत लेयर पथ दिखाता है। असमर्थित पैड आकार छोटा स्क्रीन चिह्न रहते हैं। मूल निर्देशांक और टूटी रेखा वाले तार्किक नेट संबंध बने रहते हैं; फ़ोटो, घटक मान/BOM या आगे/पीछे की पहचान अनुमानित नहीं होती। व्यूअर कंट्रोल अंग्रेज़ी/तुर्की में ही हैं।

- PCB व्यू में हल्का ग्रे कैनवास है। फ़ाइल सफलतापूर्वक खुलने पर सूची छिपती है; फ़ाइलें से वापस आती है और मॉडल/प्रकार बदलने पर फिर दिखती है। व्यू बढ़ाएँ सामान्य नेविगेशन छिपाता है, जबकि बोर्ड नियंत्रण, सामान्य व्यू और coder फ़ुटर दिखाई देते रहते हैं।

- अनुरक्षक की पुष्टि के आधार पर मूल DJI 4P IMU PCB/PDF जोड़ी को DJI Phantom 4 Pro — IMU (P02073.05) के रूप में पहचाना गया। स्पष्ट मॉडल नाम मानकीकृत किए गए; स्रोत पथ, फ़ाइल नाम और फ़ाइल हैश नहीं बदले।

बोर्ड लाइब्रेरी अब मॉडल चयन के बाद अलग PCB/PDF टैब में फ़ाइलें दिखाती है। manifest का प्रत्येक संग्रह चुना जा सकता है, बिना सर्विस प्रोफ़ाइल वाले भी। चयन जुड़े ड्रोन के सर्विस प्रोफ़ाइल से स्वतंत्र रूप से दस्तावेज़ छाँटता है; मॉडल/प्रकार बदलने पर पुराना दस्तावेज़ हटता है और कोई अन्य फ़ाइल स्वतः नहीं खुलती। पाठ और अंतराल अधिक सघन हैं; छोटी विंडो में PCB नियंत्रण स्क्रॉल किए जा सकते हैं।


लॉग और अपडेट में स्थायी स्थानीय कार्रवाई लॉग, स्वतः निदान रिपोर्ट और GitHub स्रोत रिविज़न जाँच है। इंस्टॉल फ़र्मवेयर केवल वास्तव में पढ़े जाने पर दर्ज होता है; केंद्रीय रिसीवर 2026-12-06 को तैनात हुआ। [निदान और अपडेट जाँच](docs/diagnostics.hi.md). सिस्टम सुधारने और सर्विस त्रुटियाँ जाँचने के लिए प्रोडक्शन डेस्कटॉप क्लाइंट में पंजीकरण और स्वतः रिपोर्ट आवश्यक हैं। पहली स्क्रीन djiservicetool.com को भेजे कंप्यूटर/स्थान और निदान फ़ील्ड बताती है; पंजीकरण पूरा करना वर्तमान सूचना स्वीकार करना है। इसके बजाय बाहर निकल सकते हैं। स्थानीय स्वीकृति के बाद सर्विस उपकरण उपलब्ध होते हैं; ऑफ़लाइन उपयोग में रिपोर्ट कनेक्शन का इंतज़ार करती हैं।

मुख्य विंडो का पंजीकरण कार्ड सहेजा कंप्यूटर नाम, देश/शहर और स्थानीय पंजीकरण स्थिति दिखाता है। संपादित करें फ़ॉर्म खोलता है; सहेजने पर कार्ड अपडेट होता है। पंजीकरण पूरा हुआ का अर्थ है वर्तमान सूचना स्थानीय रूप से स्वीकार हुई; यह सर्वर तक डिलीवरी की पुष्टि नहीं है।

पुरानी साझाकरण सहमति या पंजीकरण छोड़ना नई सूचना की स्वीकृति नहीं है। मौजूदा जानकारी रहती है, लेकिन सर्विस उपकरण उपयोग करने से पहले वर्तमान सूचना एक बार स्वीकार करनी होती है। पहली पंजीकरण स्क्रीन में बाहर निकलना, X या Escape बिना स्वीकार किए ऐप बंद करता है। बाद के संपादन को रद्द करने पर सहेजी जानकारी रहती है।

उपयोग पंजीकरण में 250 देशों/क्षेत्रों और स्थानों के 155,262 रिकॉर्ड की खोज योग्य ऑफ़लाइन सूचियाँ हैं; देश नाम सभी 12 इंटरफ़ेस भाषाओं में हैं। तुर्किये में अब केवल 81 प्रांत दिखते हैं, ज़िले या मोहल्ले नहीं; अन्य 249 देश/क्षेत्र बदले नहीं गए। 26 देशों/क्षेत्रों में शहर रिकॉर्ड नहीं हैं; कंप्यूटर नाम और देश तथा सूची होने पर शहर आवश्यक हैं; पुराने मान समीक्षा के लिए रहते हैं।

Python/PySide6 इंटरफ़ेस में **12 इंटरफ़ेस भाषाएँ, पहचान के लिए 59 ड्रोन कोड प्रोफ़ाइल और 11 मॉड्यूल समूह** हैं। यह स्थानीय प्रोफ़ाइल मेटाडेटा पढ़ता है और अब मौजूदा सामान्य सर्विस इंजन खोलता है। सभी मॉड्यूल की हर कार्रवाई अभी लागू नहीं है। सर्विस पैनल ड्रोन मॉडल और Air 2/Air 2S कैमरा सीरियल पढ़ सकता है; WM231/WM232/WM162/WA140 के पैरामीटर पढ़ना, गिनना, सूची बनाना, बैकअप और समर्थित संख्यात्मक मान लिखना उपलब्ध है। WM162 गिम्बल केंद्रित किया जा सकता है। ये प्रयोगात्मक कार्य हैं; OSDSS में किसी मॉडल/फ़र्मवेयर संयोजन का वास्तविक उपकरण पर सत्यापन नहीं हुआ है। कैलिब्रेशन फ़र्मवेयर कैटलॉग शुरू में खाली है; अभी डाउनलोड या फ़्लैश करने के लिए पैकेज की पंक्तियाँ नहीं हैं। कैटलॉग ताज़ा करना और डाउनलोड उपयोगकर्ता की कार्रवाई से होते हैं। डाउनलोड सटीक आकार और SHA-256 जाँचता है; फ़्लैश के लिए स्पष्ट उपकरण चयन और मॉडल/ARB मिलान की पुष्टि भी आवश्यक है। ARB अपने-आप नहीं पढ़ा जाता। स्थानीय Windows x64 alpha परीक्षण पैकेज उपलब्ध है। GitHub पर OSDSS ऐप का EXE संस्करण प्रकाशित नहीं हुआ है। इस alpha में लागू सेवाएँ हैं; सभी 11 मॉड्यूल के पूरे ऐप के लिए अतिरिक्त इंजन और एकीकरण आवश्यक हैं। [इंटरफ़ेस गाइड](examples/reference-ui/README.hi.md).

डिफ़ॉल्ट इंटरफ़ेस जुड़े DJI एंडपॉइंट को केवल पढ़ने वाली पहचान क्वेरी से स्वतः खोजकर 59-प्रोफ़ाइल कैटलॉग से मिलाता है। शुरुआत में कोई ड्रोन मानकर नहीं चलता; कई या अनजान उपकरण हों तो स्थिति सुलझानी होगी। मिले एंडपॉइंट को सर्विस नियंत्रण में पहले से चुना जाता है; कार्रवाई के दौरान खोज रुकती है। पहचान लिखने की अनुमति या हार्डवेयर संगतता का प्रमाण नहीं है। `--demo` चार ऑफ़लाइन नमूने उपयोग करता है; स्क्रीनशॉट/self-check में हार्डवेयर खोज बंद रहती है।

WM231, WM232, WM162 और WA140 के लिए गति की पुष्टि के साथ प्रयोगात्मक क्लासिक Joint/Linear कैलिब्रेशन चलाया जा सकता है। अंतिम परिणाम केवल अवलोकन पूरा होने का है, सत्यापित कैलिब्रेशन का नहीं; कैलिब्रेशन सफलता की अंतिम स्थिति का प्रमाण उपलब्ध नहीं है।

अंतर्निहित Firmware पैनल चुने हुए ड्रोन और ARB स्तर के पैकेज डाउनलोड और फ़्लैश विकल्पों के साथ दिखाता है। सामान्य स्थानांतरण इंजन चार प्रयोगात्मक परीक्षण प्रोफ़ाइल (WM231/WM232/WM162/WA140) को शामिल करता है और स्थानांतरण, स्थापना तथा संस्करण सत्यापन के परिणाम अलग देता है। ऑफ़लाइन परीक्षण हार्डवेयर संगतता साबित नहीं करते। रनटाइम स्थानांतरण से पहले वास्तविक ड्रोन मॉडल जाँचता है; ARB उपयोगकर्ता का घोषित मान रहता है और केवल स्थानांतरण सफल स्थापना नहीं माना जाता।

अलग Windows x86 Air reference helper bundle में `fastboot.exe`, `libusbex.exe`, `libusb0.dll` और दोनों Android companion DLL जोड़े गए। Air 2 और Air 2S pages सीधे downloads देते हैं। यह file publication है, device workflow या Mini association नहीं।

`transport` extra अब मौजूदा PyUSB system backends के बाद `libusb-package` fallback देता है। अलग Google Platform-Tools 33.0.3 Windows x86 fastboot bundle companion DLL और मूल notices सहित उपलब्ध है। इनमें से कोई OS USB driver install या 10016 repair पूरा नहीं करता; `libusbex.exe` सहित Air reference files अलग उपलब्ध हैं; OSDSS execution adapter लागू नहीं है। [Air helper files और विवरण](assets/tools/windows-x86/air-camera-service/README.hi.md). [Fastboot फ़ाइलें](assets/tools/windows-x86/fastboot/README.hi.md) · [सामान्य सेवा गाइड](docs/normal-services.hi.md).

Language checker अब `assets/` के Markdown documents में भी पाँच भाषाओं का registration माँगता है; unregistered asset README के लिए regression test जोड़ा गया।

Mini 3 Pro (`WM162`) और Mini 4 Pro (`WA140`) की अलग, अपरिवर्तित `.sig` firmware files `camera-service-firmware-v1` release में भी उपलब्ध हैं। वे 100 MiB से बड़ी हैं और `git clone` या Download ZIP में नहीं आतीं। वे E1E images या पूर्ण 10016 repair नहीं हैं; file identity से manufacturer signature की प्रामाणिकता या hardware compatibility सिद्ध नहीं होती।

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.hi.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.hi.md)

Camera-service downloads अब `assets/camera-service` के चार device folders में हैं: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` और `dji-mini-4-pro/`। Air folders में अपने अलग `factory.img` / `cali.img` archives और वही 163,840-byte `e1e-bootarea.img.pro.enc` boot/recovery संदर्भ है। Mini folders में model-specific `mini3p.cali` / `mini4p.cali` JSON templates हैं, E1E boot images नहीं। ये संदर्भ assets हैं; automatic 10016 repair या hardware compatibility स्थापित नहीं है। [फ़ाइल गाइड](docs/air-camera-files.hi.md).

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](docs/advanced-gimbal.hi.md)।

Experimental serial/COM और LibUSB backends, स्पष्ट endpoint/model checks तथा सामान्य service CLI जोड़े गए। चार घोषित profiles में indexed parameter read/backup और जाँची हुई numeric writes हैं। अलग experimental WM162 zero-point centering नए active state के बाद completion, cancellation और cleanup परिणाम देता है। [सेवा मार्गदर्शिका](docs/normal-services.hi.md)।

Air 2 की मूल `factory.img` और Air 2S की मूल `cali.img` के डाउनलोड योग्य संदर्भ आर्काइव, अलग मॉडल रिकॉर्ड और SHA-256 सूचियाँ जोड़ी गईं। अलग `camera_service.air2` / `camera_service.air2s` Python मॉड्यूल केवल कैमरा पहचान पूछने और स्थानीय इमेज पहचान पढ़ने की सुविधा देते हैं। [फ़ाइल मार्गदर्शिका](docs/air-camera-files.hi.md) पाँच भाषाओं में है। ये घटक 10016 मरम्मत लागू नहीं करते।

जोड़ा गया: offline Python catalog/CLI, 11 modules और 59 aircraft-code profiles, operation status/firmware/evidence, tests/GitHub Actions/contribution templates, सभी docs/forms के पाँच अनुवाद और navigation, missing/stale translation review की प्राथमिक जाँच, ASCII logo और DJI scope, beginner guides, local PDF/PCB index/search, 12 catalog languages, board/battery definitions, standard/advanced gimbal अलगाव, device modes/source provenance/code conflicts, shared transport contracts और synthetic reconnect model।

XZZPCB components/pins/nets decoding/search/SVG, PDF text/PNG, optional `boards` dependencies, synthetic tests, local archive checks और OpenBoardView MIT attribution जुड़े। Native PySide6 घटक clickable pins/components, logical net links और layer switches देता है।

Schema 2 source declarations और implementation अलग करता है तथा mode prerequisites देता है; बाहरी schema 1 को migrate करना होगा। सामान्य कनेक्शन, पैरामीटर, गिम्बल और सामान्य फ़र्मवेयर कार्य प्रयोगात्मक हैं; पूर्ण 10016 मरम्मत, उन्नत कैलिब्रेशन का उपकरण-स्तर abort और फ़ैक्टरी मोड स्वचालन लागू नहीं हैं। कोई सत्यापित मॉडल/फ़र्मवेयर संयोजन या स्थिर संस्करण नहीं है। स्थानीय UI और परीक्षण पैकेज उपलब्ध हैं; GitHub पर OSDSS ऐप का EXE संस्करण प्रकाशित नहीं हुआ है।

चार-टैब बैटरी पैनल में स्थिति फ़्लैग, गणना किए माप, JSON/CSV निर्यात, सत्र की पिछली 200 मैनुअल रीडिंग, पाँच मॉडल चित्र और मूल CP2112 चित्र हैं। अडैप्टर/प्रोफ़ाइल बदलने पर इतिहास मिटता है।

कनेक्शन गाइड आठ संस्करणों के निर्माता वोल्टेज विनिर्देशों को असत्यापित बाहरी बिजली स्रोत सेटिंग से अलग दिखाता है।

बाएँ/दाएँ घुमाना PCB दृश्य को 90° घुमाकर फ़िट करता है; फ़िट चुना कोण रखता है। स्रोत निर्देशांक और नेट संबंध नहीं बदलते। Assembly/Routing बदलने पर घुमाव बना रहता है; नया PCB सफलतापूर्वक खुलने पर 0° हो जाता है।
