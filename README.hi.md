# OpenSource Drone Service Software (OSDSS)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/README.ar.md)

</div>

<div dir="ltr">

```text
  ___  ____  ____  ____  ____
 / _ \/ ___||  _ \/ ___|/ ___|
| | | \___ \| | | \___ \___ \
| |_| |___) | |_| |___) |___) |
 \___/|____/|____/|____/|____/

 DJI DRONE SERVICE / OPEN SOURCE
```

</div>

**वर्तमान फ़ोकस DJI ड्रोन हैं। रिमोट कंट्रोलर और अन्य ब्रांड अभी परियोजना के दायरे में नहीं हैं।**

**ज्ञान साझा करें। ड्रोन की मरम्मत संभव बनाएं। मिलकर सभी के लिए मुफ़्त उपकरण बनाएं।**


| ड्रोन कोड प्रोफ़ाइल | स्वतंत्र मॉड्यूल | कैटलॉग लेबल की भाषाएँ |
| --- | --- | --- |
| **59** संदर्भ रिकॉर्ड | **11** सर्विस मॉड्यूल | **12** भाषाएँ |

[सभी मॉडल रिकॉर्ड](docs/model-matrix.hi.md) · [कनेक्शन संरचना](docs/architecture.hi.md) · [उन्नत गिम्बल संदर्भ](docs/advanced-gimbal.hi.md) · [बोर्ड रीडर](docs/board-documents.hi.md)

[योगदान दें](CONTRIBUTING.hi.md) · [डिवाइस प्रोफ़ाइल](docs/device-profiles.hi.md) · [विकास योजना](ROADMAP.hi.md) · [सवाल पूछें](https://github.com/aytacengin/OSDSS/issues/new/choose)

[![ऑफ़लाइन परीक्षण](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml/badge.svg)](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml)

यह ड्रोन की जाँच और मरम्मत के लिए समुदाय द्वारा विकसित की जा रही एक ओपन सोर्स **Python लाइब्रेरी और कमांड लाइन टूलकिट** है। हमारा उद्देश्य तकनीशियनों, डेवलपरों और शोधकर्ताओं को उपयोगी ज्ञान साझा करने और ऐसे उपकरण बनाने के लिए साथ लाना है जिन्हें बिना खरीदारी या एक्टिवेशन कुंजी के इस्तेमाल किया जा सके।

इस परियोजना का मुख्य तकनीकी संदर्भ परियोजना के रखरखावकर्ता का पहले से विकसित **DJI Service Tool** है। हम उस काम से प्राप्त ज्ञान को स्वतंत्र मॉड्यूल, स्पष्ट डिवाइस प्रोफ़ाइल और दोहराए जा सकने वाले परीक्षणों में व्यवस्थित कर रहे हैं।

**नेटिव PCB घटक:** संदर्भ इंटरफ़ेस स्थानीय PCB फ़ाइलों के लिए `BoardWidget` खोलता है। घटक/पिन चयन, साझा नेट हाइलाइट, तार्किक कनेक्शन रेखाएँ और परतें बदलना उपलब्ध है। `.[board-ui]` इंस्टॉल करें। [एकीकरण गाइड](docs/pcb-widget.hi.md)।

## संदर्भ इंटरफ़ेस

Python/PySide6 इंटरफ़ेस में **12 इंटरफ़ेस भाषाएँ, चार ड्रोन प्रोफ़ाइल और 11 मॉड्यूल समूह** हैं। यह स्थानीय प्रोफ़ाइल मेटाडेटा पढ़ता है और अब मौजूदा सामान्य सर्विस इंजन खोलता है। सभी मॉड्यूल की हर कार्रवाई अभी लागू नहीं है।

सर्विस पैनल ड्रोन मॉडल और Air 2/Air 2S कैमरा सीरियल पढ़ सकता है; WM231/WM232/WM162/WA140 के पैरामीटर पढ़ना, गिनना, सूची बनाना, बैकअप और समर्थित संख्यात्मक मान लिखना उपलब्ध है। WM162 गिम्बल केंद्रित किया जा सकता है। ये प्रयोगात्मक कार्य हैं; OSDSS में किसी मॉडल/फ़र्मवेयर संयोजन का वास्तविक उपकरण पर सत्यापन नहीं हुआ है।

WM231, WM232, WM162 और WA140 के लिए गति की पुष्टि के साथ प्रयोगात्मक क्लासिक Joint/Linear कैलिब्रेशन चलाया जा सकता है। अंतिम परिणाम केवल अवलोकन पूरा होने का है, सत्यापित कैलिब्रेशन का नहीं; कैलिब्रेशन सफलता की अंतिम स्थिति का प्रमाण उपलब्ध नहीं है।

अंतर्निहित Firmware पैनल चुने हुए ड्रोन और ARB स्तर के पैकेज डाउनलोड और फ़्लैश विकल्पों के साथ दिखाता है। सामान्य स्थानांतरण इंजन चार प्रयोगात्मक परीक्षण प्रोफ़ाइल (WM231/WM232/WM162/WA140) को शामिल करता है और स्थानांतरण, स्थापना तथा संस्करण सत्यापन के परिणाम अलग देता है। ऑफ़लाइन परीक्षण हार्डवेयर संगतता साबित नहीं करते। रनटाइम स्थानांतरण से पहले वास्तविक ड्रोन मॉडल जाँचता है; ARB उपयोगकर्ता का घोषित मान रहता है और केवल स्थानांतरण सफल स्थापना नहीं माना जाता।

[![ग्रे और फ़िरोज़ी संदर्भ इंटरफ़ेस](examples/reference-ui/preview-tr.png)](examples/reference-ui/README.hi.md)

[इंटरफ़ेस गाइड](examples/reference-ui/README.hi.md). Windows x64 परीक्षण संस्करण: [v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1)। इस alpha में लागू सेवाएँ हैं; सभी 11 मॉड्यूल के पूरे ऐप के लिए अतिरिक्त इंजन और एकीकरण आवश्यक हैं।

## अभी क्या काम करता है?

**Experimental सामान्य सेवा कोड उपलब्ध है:** serial/COM और LibUSB कनेक्शन, मॉडल पढ़ना, पैरामीटर operations और सीमित गिम्बल सेंटरिंग। पैरामीटर CLI अभी केवल `WM231`, `WM232`, `WM162`, `WA140` के लिए है; सेंटरिंग केवल `WM162` के संदर्भ परीक्षण दायरे में है। [सेवा कमांड और API](docs/normal-services.hi.md)।

`transport` extra अब मौजूदा PyUSB system backends के बाद `libusb-package` fallback देता है। अलग Google Platform-Tools 33.0.3 Windows x86 fastboot bundle companion DLL और मूल notices सहित उपलब्ध है। इनमें से कोई OS USB driver install या 10016 repair पूरा नहीं करता; `libusbex.exe` सहित Air reference files अलग उपलब्ध हैं; OSDSS execution adapter लागू नहीं है। [Air helper files और विवरण](assets/tools/windows-x86/air-camera-service/README.hi.md). [Fastboot फ़ाइलें](assets/tools/windows-x86/fastboot/README.hi.md) · [सामान्य सेवा गाइड](docs/normal-services.hi.md).

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](docs/advanced-gimbal.hi.md)।

**Air 2 / Air 2S की फ़ाइलें और कोड:** मॉडल के अनुसार संदर्भ इमेज डाउनलोड और कैमरा पहचान पढ़ने वाले फ़ंक्शन उपलब्ध हैं। Air 2 (`WM231`) के लिए `factory.img` और Air 2S (`WM232`) के लिए `cali.img` संदर्भ है। यह पूर्ण 10016 मरम्मत नहीं है। [डाउनलोड और API](docs/air-camera-files.hi.md)।

Camera-service downloads अब `assets/camera-service` के चार device folders में हैं: `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` और `dji-mini-4-pro/`। Air folders में अपने अलग `factory.img` / `cali.img` archives और वही 163,840-byte `e1e-bootarea.img.pro.enc` boot/recovery संदर्भ है। Mini folders में model-specific `mini3p.cali` / `mini4p.cali` JSON templates हैं, E1E boot images नहीं। ये संदर्भ assets हैं; automatic 10016 repair या hardware compatibility स्थापित नहीं है।

Mini 3 Pro (`WM162`) और Mini 4 Pro (`WA140`) की अलग, अपरिवर्तित `.sig` firmware files `camera-service-firmware-v1` release में भी उपलब्ध हैं। वे 100 MiB से बड़ी हैं और `git clone` या Download ZIP में नहीं आतीं। वे E1E images या पूर्ण 10016 repair नहीं हैं; file identity से manufacturer signature की प्रामाणिकता या hardware compatibility सिद्ध नहीं होती।

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.hi.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.hi.md)

Python पैकेज में 59 ड्रोन-code profiles, 11 module definitions, स्थानीय board tools और offline tests भी हैं। Module नाम और status labels 12 भाषाओं में हैं। Catalog और board commands offline हैं; स्पष्ट रूप से चुने `service` commands चयनित ड्रोन से कनेक्ट कर सकते हैं।

लागू operations अपने घोषित दायरे में `experimental` हैं; बाकी `planned` या `unsupported` हैं। OSDSS में कोई operation हार्डवेयर-verified नहीं है। Catalog में मॉडल होना **संगतता का दावा नहीं है**; पूर्ण 10016 repair अभी लागू नहीं हुआ।

## हर सर्विस क्षेत्र का अलग मॉड्यूल

| मॉड्यूल | नियोजित कार्य | वर्तमान स्थिति |
| --- | --- | --- |
| `gimbal_calibration` | मॉडल के अनुसार गिम्बल कैलिब्रेशन | प्रयोगात्मक WM162 केंद्रण और चार परीक्षण प्रोफ़ाइल के लिए क्लासिक Joint/Linear अवलोकन; कैलिब्रेशन पूर्णता सत्यापित नहीं |
| `advanced_gimbal_calibration` | कई चरण, प्रगति और निगरानी रोकना | चार CLI trial profiles के लिए experimental Android-derived relay क्रम; device abort planned |
| `device_modes` | मोड पढ़ना, फ़ैक्टरी मोड में जाना और सामान्य मोड में लौटना | हर मॉडल के लिए अलग घोषणाएँ और अपवाद; हार्डवेयर कार्यान्वयन बाकी |
| `gimbal_errors` | त्रुटियाँ पढ़ना; मरम्मत के बाद उपयुक्त त्रुटियाँ साफ़ करना | केवल कार्य की परिभाषा |
| `parameters` | पैरामीटर पढ़ना; समर्थित पैरामीटर लिखना | चार घोषित profiles में experimental indexed read, सीमित backup और typed numeric write |
| `nfz_altitude` | दस्तावेज़ों में वर्णित जियो-ज़ोन और ऊँचाई सेटिंग की जाँच तथा समर्थित कॉन्फ़िगरेशन पर शोध | शोध के लिए परिभाषा |
| `fcc` | दस्तावेज़ों में वर्णित रेडियो क्षेत्र सेटिंग की जाँच तथा समर्थित कॉन्फ़िगरेशन पर शोध | शोध के लिए परिभाषा |
| `vision_tof` | विज़न सेंसर कैलिब्रेशन; ToF सेंसर कैलिब्रेशन | केवल कार्य की परिभाषा |
| `firmware` | संस्करण पढ़ना; समर्थित मूल फ़र्मवेयर अपडेट प्रक्रियाएँ | चार परीक्षण प्रोफ़ाइल का प्रयोगात्मक स्थानांतरण इंजन और अंतर्निहित फ़र्मवेयर पैनल; कैटलॉग खाली और हार्डवेयर सत्यापन नहीं |
| `board_schematics` | मॉडल और बोर्ड रिविज़न के अनुसार सर्किट आरेख, बोर्ड की तस्वीरें और PCB संदर्भ ढूँढना | स्थानीय XZZ PCB पढ़ना और खोजना, PDF पाठ, PCB का SVG और PDF का PNG निर्यात; मॉडल से संबंध का सत्यापन बाकी |
| `battery` | पहचान, सेल वोल्टेज, तापमान, चक्र संख्या, क्षमता और स्वास्थ्य पढ़ना; रिपोर्ट निर्यात करना | केवल कार्य की परिभाषा; बैटरी और कंट्रोलर प्रोफ़ाइल बनाना बाकी |

कॉन्फ़िगरेशन का काम समर्थित, अधिकृत इंटरफ़ेस और लागू संचालन सीमाओं के दायरे में है। वर्तमान परियोजना में प्रतिबंधों को दरकिनार करने, फ़र्मवेयर पैच लगाने या डिवाइस को मनमाने कमांड भेजने का कोड नहीं है।

## हर डिवाइस की अपनी प्रोफ़ाइल

हर मॉडल की अलग JSON फ़ाइल है। उसमें प्रत्येक मॉड्यूल और कार्य की स्थिति, सत्यापित फ़र्मवेयर के सटीक संस्करण और परीक्षण प्रमाण स्पष्ट रूप से दर्ज किए जाते हैं।

मुख्य और Android संदर्भों से **59 ड्रोन कोड प्रोफ़ाइल** शामिल हैं। पुराने और वैकल्पिक कोड भी अलग रिकॉर्ड हैं; इसका अर्थ 59 सत्यापित समर्थित उत्पाद नहीं है। [पूरी सूची और अनसुलझे कोड अंतर](docs/model-matrix.hi.md) देखें। हर प्रोफ़ाइल अलग रहती है।

| स्थिति | अर्थ |
| --- | --- |
| `planned` | जाँच या विकास की योजना है; समर्थन का दावा नहीं |
| `experimental` | प्रयोगात्मक कार्यान्वयन; दायरा और सीमाएँ बताना ज़रूरी है |
| `verified` | निर्दिष्ट फ़र्मवेयर संस्करण के लिए समीक्षा किए गए परीक्षण प्रमाण उपलब्ध हैं |
| `unsupported` | इस प्रोफ़ाइल के लिए कार्य समर्थित नहीं है; कारण बताना ज़रूरी है |

पैरामीटर पढ़ने और लिखने की क्षमताओं को अलग-अलग सत्यापित करना होगा। विज़न कैलिब्रेशन सफल होने का मतलब ToF कैलिब्रेशन का समर्थन नहीं है। एक मॉडल या फ़र्मवेयर का परिणाम अपने-आप दूसरे पर लागू नहीं होता।

```text
src/drone_service/
├── profiles/           # हर मॉडल की अलग JSON फ़ाइल
├── modules/            # स्वतंत्र सर्विस मॉड्यूल
├── locales/            # 12 भाषाओं में मॉड्यूल और स्थिति लेबल
├── catalog.py          # मॉड्यूल रजिस्ट्री
├── profiles.py         # प्रोफ़ाइल लोड करना और सत्यापन
└── __main__.py         # ऑफ़लाइन कैटलॉग कमांड
tests/                  # ड्रोन के बिना चलने वाले परीक्षण
docs/                   # परीक्षण, संरचना और योगदान के निर्देश
```

## इंस्टॉल करें और आज़माएँ

**Python 3.11 या नया संस्करण और Git** चाहिए। वर्तमान कैटलॉग के लिए ड्रोन, USB ड्राइवर या बाहरी सेवा की ज़रूरत नहीं है।

```bash
git clone https://github.com/aytacengin/OSDSS.git
cd OSDSS
python -m venv .venv
```

Windows Command Prompt में `.venv\Scripts\activate` या Linux/macOS में `source .venv/bin/activate` से परिवेश सक्रिय करें। PowerShell में नीचे दिए गए `python` की जगह सीधे `.venv\Scripts\python.exe` भी इस्तेमाल कर सकते हैं।

```bash
python -m pip install -e ".[boards]"
python -m drone_service profiles
python -m drone_service modules
python -m drone_service profile mini-3-pro
python -m drone_service check-profiles
python -m drone_service --language hi modules
python -m unittest discover -s tests -v
```

Python कोड में इस्तेमाल करें:

```python
from drone_service import load_profile

device = load_profile("mini-3-pro")
reading = device.capability("parameters", "read")
writing = device.capability("parameters", "write")
print(device.name)
print(reading.status, writing.status)  # experimental experimental
```

## उपयोगी मॉड्यूल बनाने में साथ दें

स्थानीय बोर्ड दस्तावेज़ खोजने के लिए:

```bash
python -m drone_service board-index "path/to/collection" --query PP003675
```

यह कमांड स्थानीय फ़ाइल नाम खोजता है। समर्थित XZZ PCB के घटक, पिन और नेट या PDF पृष्ठ पढ़ने के लिए `board-read`, और PCB दृश्य को SVG या PDF पृष्ठ को PNG में निर्यात करने के लिए `board-render` इस्तेमाल करें। फ़ाइलें स्थानीय रहती हैं; मॉडल और बोर्ड रिविज़न का सत्यापन अलग ज़रूरी है। [बोर्ड दस्तावेज़ों का विवरण](docs/board-documents.hi.md) देखें।

मॉड्यूल और स्थिति लेबल में संदर्भ परियोजना की 12 भाषाएँ बनी हुई हैं। यह परिचय अंग्रेज़ी, तुर्की, सरलीकृत चीनी, हिन्दी और अरबी में उपलब्ध है। सभी परियोजना दस्तावेज़ और issue forms भी इन पाँच भाषाओं में हैं। हर अपडेट में भाषा जाँच पहले होती है। कमांड लाइन सहायता, कार्यों के विवरण और त्रुटि संदेश अंग्रेज़ी में हैं। [अनुवाद का दायरा](docs/languages.hi.md) देखें।

Python विकास, मॉडल-विशिष्ट दस्तावेज़, परीक्षण डेटा, अनुवाद और मरम्मत संबंधी ज्ञान की समीक्षा में योगदान दें। लाइब्रेरी या ऑफ़लाइन परीक्षण सुधारने के लिए आपके पास ड्रोन होना ज़रूरी नहीं है।

पहले [योगदान के निर्देश](CONTRIBUTING.hi.md) पढ़ें, फिर [`good first issue`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) या [`help wanted`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22) वाले काम देखें। बड़े बदलाव पर समय लगाने से पहले issue में उसका दायरा तय करें।

**पहले योगदान के लिए:** किसी एक मॉडल के दस्तावेज़ सुधारें, किसी खास समस्या का रिग्रेशन परीक्षण जोड़ें या संदर्भ परियोजना के एक मॉड्यूल को लाइब्रेरी में लाने में मदद करें। आपने क्या जाँचा और क्या अभी अज्ञात है, यह बताएँ।

## परीक्षण और विश्वसनीयता

- GitHub Actions, Windows और Linux पर Python 3.11 और 3.13 के साथ ऑफ़लाइन परीक्षण चलाता है।
- कार्यान्वयन उपलब्ध होने के बाद योगदानकर्ता दर्ज की गई प्रक्रिया के अनुसार अपने उपकरणों पर हार्डवेयर परीक्षण करते हैं।
- रिपोर्ट में मॉडल, फ़र्मवेयर, कोड संस्करण, कार्य और वास्तविक परिणाम दर्ज होना चाहिए।
- ऑफ़लाइन परीक्षण सफल होने से किसी हार्डवेयर कार्य का सत्यापन नहीं हो जाता। [परीक्षण निर्देश](docs/testing.hi.md) देखें।

## समुदाय और लाइसेंस

परियोजना **[GNU GPL v3](LICENSE)** के अंतर्गत मुफ़्त उपलब्ध है। लाइसेंस की शर्तों के अनुसार व्यावसायिक उपयोग की अनुमति है। इसके अंतर्गत आने वाले संशोधित कोड का वितरण करते समय स्रोत कोड साझा करने की संबंधित शर्तें पूरी करनी होती हैं। योगदान स्वैच्छिक हैं; काम पूरा होने या जवाब मिलने के निश्चित समय का वादा नहीं है।

अंग्रेज़ी और तुर्की में योगदान और चर्चा का स्वागत है। [आचार संहिता](CODE_OF_CONDUCT.hi.md), [सहायता निर्देश](SUPPORT.hi.md) और [सुरक्षा नीति](SECURITY.hi.md) पढ़ें।

यह स्वतंत्र सामुदायिक परियोजना है। इसका DJI से कोई संबंध नहीं है और DJI ने इसे अनुमोदित नहीं किया है। उत्पादों के नाम लक्षित मॉडल की पहचान के लिए दिए गए हैं।

[मॉडल अनुसार 10016 कैमरा मरम्मत संदर्भ](docs/error-10016.hi.md).
