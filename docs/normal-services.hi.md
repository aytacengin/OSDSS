# सामान्य डिवाइस सेवा

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.ar.md)

</div>

![सामान्य कैलिब्रेशन की प्रगति](images/calibration/gimbal-classic-hi.png)

फ़र्मवेयर `01.00.1000` वाले DJI Spark (WM100A) पर OSDSS ने COM से विमान का सीरियल नंबर और फ़र्मवेयर संस्करण पढ़ा। गिम्बल ने 13 सेकंड में Joint Coarse और 27 सेकंड में Linear Hall पूरा होने की पुष्टि की। कैलिब्रेशन विंडो में वर्तमान चरण, बीता समय और उत्तरों की संख्या दिखती है।

लाइब्रेरी में अब वास्तविक serial/COM और LibUSB बैकएंड, मॉडल पढ़ना, इंडेक्स से पैरामीटर संचालन और सीमित दायरे का गिम्बल सेंटरिंग कार्यान्वयन है। ये चलाए जा सकने वाले कोड पथ हैं; ऑफ़लाइन परीक्षण किसी विशेष मॉडल/firmware की हार्डवेयर संगतता सिद्ध नहीं करते। ये सामान्य सेवाएँ पूर्ण 10016 मरम्मत नहीं देतीं। अलग advanced relay क्रम नीचे बताया गया है।

## स्थापना और डिवाइस का चयन

```bash
python -m pip install -e ".[transport]"
python -m drone_service service devices --kind serial
python -m drone_service service devices --kind libusb
```

`transport` अतिरिक्त निर्भरता `pyserial`, `pyusb` और `libusb-package` लगाती है। Native backend पहले PyUSB system order में चुना जाता है: `libusb1`, `openusb`, फिर `libusb0`। कोई load न हो तो `libusb_package.get_libusb1_backend()` आजमाया जाता है। दोनों रास्तों से usable backend न मिले तो `USBBackendUnavailable` missing native support बताता है। Usable native library के बिना package install होना पर्याप्त नहीं। बाद में device खोलने में failure होने पर चुना backend बदला नहीं जाता।

यह उपलब्ध होने पर user-space native library देता है; OS USB device driver install नहीं करता, driver binding या permissions नहीं बदलता। Backends endpoints खोजते हैं और केवल स्पष्ट चुना locator खोलते हैं। Endpoints सूची service session नहीं खोलती। Explicitly supplied backend रखा जाता है; test `usb_core` inject करने वाले callers automatic native-backend discovery नहीं चलाते।

नीचे `COM3` को खोज में मिले सटीक locator से बदलें और वास्तविक ड्रोन की प्रोफ़ाइल चुनें। नीचे दिए सामान्य serial/LibUSB commands में `devices` के अलावा हर operation को `--kind`, `--locator` और `--profile` चाहिए। Runtime पहले मॉडल पढ़ता है और मेल न होने पर माँगा operation नहीं करता। मॉडल की यह जाँच प्रमाणीकरण या firmware संगतता का प्रमाण नहीं है। `--timeout` का default 2 सेकंड और serial `--baudrate` का default 115200 है। CLI सहायता और त्रुटियाँ अंग्रेज़ी में हैं।

## जानकारी पढ़ना और स्थानीय बैकअप

```bash
python -m drone_service service info --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service camera-serial --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-count --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-read 0 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-list --limit 100 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-backup parameters.json --limit 100 --kind serial --locator COM3 --profile mavic-air-2
```

ये उदाहरण डिवाइस से जानकारी पूछते हैं। `parameters-backup` स्थानीय JSON फ़ाइल भी लिखता है और मौजूदा फ़ाइल को overwrite नहीं करता। इंडेक्स `0` केवल पढ़ने का उदाहरण है, किसी सेटिंग की सिफ़ारिश नहीं। पैरामीटर सूची `--limit` से सीमित है; default 100 है। कैमरा पहचान क्वेरी अभी Air 2 (`WM231`, प्रोफ़ाइल `mavic-air-2`) और Air 2S (`WM232`, प्रोफ़ाइल `air-2s`) के लिए हैं। [स्रोत और वास्तविक संदर्भ इमेज](air-camera-files.hi.md) देखें।

## एक संख्यात्मक पैरामीटर लिखना

नीचे किसी विशेष डिवाइस सेटिंग के बजाय placeholders से syntax दिखाया गया है:

```text
python -m drone_service service parameters-write INDEX VALUE --expected CURRENT --confirm-write --kind serial --locator COM3 --profile mavic-air-2
```

असली डिवाइस से पढ़ी definition और current value के आधार पर `INDEX`, `VALUE` और `CURRENT` बदलें। Client अपेक्षित वर्तमान मूल्य, ज्ञात type, डिवाइस की बताई bounds, write acknowledgment और readback जाँचता है। Write codecs में 8/16/32-bit signed/unsigned integers और float32 समर्थित हैं। 64-bit integer, double, string या arbitrary binary लिखना और bulk restore उपलब्ध नहीं है। पैरामीटर CLI operations केवल घोषित `WM231`, `WM232`, `WM162`, `WA140` profiles के लिए हैं; दूसरी profiles को device discovery से पहले रोका जाता है। पैरामीटर प्रोटोकॉल experimental है; किसी सटीक मॉडल/firmware संयोजन का हार्डवेयर सत्यापन घोषित नहीं है।

## गिम्बल सेंटरिंग

`gimbal-center` गिम्बल को हिलाता है और `--confirm-motion` आवश्यक है। CLI केवल संदर्भ परीक्षण के `mini-3-pro` / `WM162` के लिए खुला है और experimental है:

```bash
python -m drone_service service gimbal-center --confirm-motion --kind serial --locator COM3 --profile mini-3-pro
```

यह सामान्य zero-point centering है; सामान्य automatic calibration, advanced calibration या 10016 error clearing नहीं। पहले नया active state और उसके बाद terminal completion चाहिए। पुराना completion packet या केवल समय बीतना सफलता नहीं है। Cancel और failure पर entered session को रोकने का प्रयास होता है। परिणाम में `calibration_completed` अंतिम `ok` और `stop` से अलग है। हार्डवेयर सत्यापन अभी बाकी है।

Centering के अलग defaults हैं: action entry के लिए 5 सेकंड, active progress के लिए 180 और stop के लिए 2 सेकंड। CLI का `--timeout` connection/model queries के लिए है, पूरे centering की deadline के लिए नहीं। Python caller `enter_timeout`, `active_timeout` और `stop_timeout` अलग से तय कर सकता है।

## Python इंटरफ़ेस और सीमाएँ

- `live_transport.SerialBackend` और `LibUSBBackend`: discovery, स्पष्ट चयन/open, समय-सीमित I/O और close। `LegacyTransportAdapter` service code का पहले से खुला connection contract देता है।
- `identity.read_aircraft_identity`: मॉडल पढ़ता और जाँचता है; physical device authenticate या reconnect/mode transition verify नहीं करता।
- `parameter_service.ParameterClient`: `count`, `definition`, `read`, `read_all`, `backup_json`, `write`। Read result अपरिवर्तनीय `ParameterRecord` है, जिसमें definition, raw bytes और decoded value हैं; write API अपेक्षित current record उपयोग करती है।
- `gimbal_service.center_gimbal`: पहले से खुला exclusive transport, finite timeouts, progress/log callbacks और वैकल्पिक `cancel_requested`। Sessions अलग रखने के लिए `drain_input()` या `reset_input_buffer()` आवश्यक है; इनके न होने या विफल होने पर operation रुकता है। Transport की अपनी reads/writes भी समय-सीमित हों।

परीक्षण simulated transports और स्थानीय reference assets का उपयोग करते हैं। Parsing, errors, write prerequisites/readback और centering states बिना ड्रोन चलाए जाँचे जाते हैं। इन सेवाओं में GUI, EXE, factory-mode automation या boot/partition-writing workflow नहीं है। [संरचना](architecture.hi.md), [कनेक्शन](transport-and-modes.hi.md), [परीक्षण](testing.hi.md)।

Android ऐप द्वारा पहचाने गए 23 ड्रोन कोड के लिए उन्नत कैलिब्रेशन उपलब्ध है। `127.0.0.1:40007` पर अधिकृत स्थानीय कंट्रोलर रिले चालू करें और उन्नत गिम्बल कैलिब्रेशन में स्थिति संबंधी निर्देशों का पालन करें। Android की सूची में Spark नहीं है। मॉडल और फ़र्मवेयर की पुष्टि वास्तविक उपकरण पर होनी बाकी है। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।

`transport` extra अब मौजूदा PyUSB system backends के बाद `libusb-package` fallback देता है। अलग Google Platform-Tools 33.0.3 Windows x86 fastboot bundle companion DLL और मूल notices सहित उपलब्ध है। इनमें से कोई OS USB driver install या 10016 repair पूरा नहीं करता; `libusbex.exe` सहित Air reference files अलग उपलब्ध हैं; OSDSS execution adapter लागू नहीं है। [Air helper files और विवरण](../assets/tools/windows-x86/air-camera-service/README.hi.md). [Fastboot फ़ाइलें](../assets/tools/windows-x86/fastboot/README.hi.md).
