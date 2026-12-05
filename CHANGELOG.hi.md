# बदलाव सूची

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## अभी जारी नहीं

Python/PySide6 इंटरफ़ेस में **12 इंटरफ़ेस भाषाएँ, चार ड्रोन प्रोफ़ाइल और 11 मॉड्यूल समूह** हैं। यह स्थानीय प्रोफ़ाइल मेटाडेटा पढ़ता है और अब मौजूदा सामान्य सर्विस इंजन खोलता है। सभी मॉड्यूल की हर कार्रवाई अभी लागू नहीं है। सर्विस पैनल ड्रोन मॉडल और Air 2/Air 2S कैमरा सीरियल पढ़ सकता है; WM231/WM232/WM162/WA140 के पैरामीटर पढ़ना, गिनना, सूची बनाना, बैकअप और समर्थित संख्यात्मक मान लिखना उपलब्ध है। WM162 गिम्बल केंद्रित किया जा सकता है। ये प्रयोगात्मक कार्य हैं; OSDSS में किसी मॉडल/फ़र्मवेयर संयोजन का वास्तविक उपकरण पर सत्यापन नहीं हुआ है। कैलिब्रेशन फ़र्मवेयर कैटलॉग और पंजीकरण/डाउनलोड इंजन उपलब्ध हैं; शुरुआती कैटलॉग खाली है। यह अपडेट अंतर्निहित फ़्लैशिंग प्रक्रिया तैयार होने का दावा नहीं करता। सर्विस EXE अभी जारी नहीं हुआ है। सभी 11 मॉड्यूल वाला पूरा सर्विस ऐप बनाने के लिए अतिरिक्त इंजन और एकीकरण आवश्यक हैं। [इंटरफ़ेस गाइड](examples/reference-ui/README.hi.md).

WM231, WM232, WM162 और WA140 के लिए गति की पुष्टि के साथ प्रयोगात्मक क्लासिक Joint/Linear कैलिब्रेशन चलाया जा सकता है। अंतिम परिणाम केवल अवलोकन पूरा होने का है, सत्यापित कैलिब्रेशन का नहीं; कैलिब्रेशन सफलता की अंतिम स्थिति का प्रमाण उपलब्ध नहीं है।

WM231/WM232/WM162/WA140 का सामान्य फ़र्मवेयर स्थानांतरण इंजन Python स्रोत में उपलब्ध है; स्थानांतरण/स्थापना/संस्करण परिणाम अलग हैं। उसके 22 ऑफ़लाइन परीक्षण हार्डवेयर सत्यापन नहीं हैं। इस अपडेट में वह अंतर्निहित फ़र्मवेयर UI से नहीं जुड़ा है।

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

Schema 2 source declarations और implementation अलग करता है तथा mode prerequisites देता है; बाहरी schema 1 को migrate करना होगा। सामान्य connection, parameter और centering implementations experimental हैं; पूर्ण 10016 repair, advanced calibration का device-side abort, factory-mode automation या firmware-writing workflow नहीं बने; verified model/firmware, stable release या EXE नहीं। पूरा UI और EXE packaging भविष्य का काम है।
