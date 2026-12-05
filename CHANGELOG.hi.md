# बदलाव सूची

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

## अभी जारी नहीं

Experimental serial/COM और LibUSB backends, स्पष्ट endpoint/model checks तथा सामान्य service CLI जोड़े गए। चार घोषित profiles में indexed parameter read/backup और जाँची हुई numeric writes हैं। अलग experimental WM162 zero-point centering नए active state के बाद completion, cancellation और cleanup परिणाम देता है। [सेवा मार्गदर्शिका](docs/normal-services.hi.md)।

Air 2 की मूल `factory.img` और Air 2S की मूल `cali.img` के डाउनलोड योग्य संदर्भ आर्काइव, अलग मॉडल रिकॉर्ड और SHA-256 सूचियाँ जोड़ी गईं। अलग `camera_service.air2` / `camera_service.air2s` Python मॉड्यूल केवल कैमरा पहचान पूछने और स्थानीय इमेज पहचान पढ़ने की सुविधा देते हैं। [फ़ाइल मार्गदर्शिका](docs/air-camera-files.hi.md) पाँच भाषाओं में है। ये घटक 10016 मरम्मत लागू नहीं करते।

जोड़ा गया: offline Python catalog/CLI, 11 modules और 59 aircraft-code profiles, operation status/firmware/evidence, tests/GitHub Actions/contribution templates, सभी docs/forms के पाँच अनुवाद और navigation, missing/stale translation review की प्राथमिक जाँच, ASCII logo और DJI scope, beginner guides, local PDF/PCB index/search, 12 catalog languages, board/battery definitions, standard/advanced gimbal अलगाव, device modes/source provenance/code conflicts, shared transport contracts और synthetic reconnect model।

XZZPCB components/pins/nets decoding/search/SVG, PDF text/PNG, optional `boards` dependencies, synthetic tests, local archive checks और OpenBoardView MIT attribution जुड़े। Native PySide6 घटक clickable pins/components, logical net links और layer switches देता है।

Schema 2 source declarations और implementation अलग करता है तथा mode prerequisites देता है; बाहरी schema 1 को migrate करना होगा। सामान्य connection, parameter और centering implementations experimental हैं; advanced calibration, पूर्ण 10016 repair, factory-mode automation या firmware-writing workflow नहीं बने; verified model/firmware, stable release या EXE नहीं। पूरा UI और EXE packaging भविष्य का काम है।
