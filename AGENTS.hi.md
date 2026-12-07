# परियोजना कार्य नियम

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

फ़र्मवेयर `01.00.1000` वाले DJI Spark (WM100A) पर OSDSS ने COM से विमान का सीरियल नंबर और फ़र्मवेयर संस्करण पढ़ा। गिम्बल ने 13 सेकंड में Joint Coarse और 27 सेकंड में Linear Hall पूरा होने की पुष्टि की। कैलिब्रेशन विंडो में वर्तमान चरण, बीता समय और उत्तरों की संख्या दिखती है।

भाषा संगति उपयोगकर्ता की सर्वोच्च प्राथमिकता है। हर कार्य से पहले `docs/languages.md` पढ़ें और `python tools/check_languages.py` चलाएँ; missing/stale translations प्रकाशन से पहले सुधारें।


पाँचों पाठ review करके `python tools/record_translation_review.py PAGE_ID` से hashes दर्ज करें; यह अनुवाद नहीं करता। पुराना पाठ छिपाने के लिए hashes न बदलें। Commit/publish से पहले language check और संबंधित tests दोहराएँ; शेष कमी साफ बताएँ।

API IDs, model codes, executable commands और original licenses सुरक्षित रखें। Docs पाँच, catalog labels बारह, PCB controls दो भाषाओं में हैं; runtime translation या hardware support बढ़ा-चढ़ाकर न बताएँ। दायरा DJI aircraft है। Native PCB घटक और प्रयोगात्मक सामान्य serial/LibUSB service runtime उपलब्ध हैं। चुने हुए parameter कार्य और WM162 gimbal centering चलाने योग्य हैं; हर प्रोफ़ाइल में उपकरण परीक्षण का परिणाम कार्य और फ़र्मवेयर संस्करण के अनुसार दर्ज होता है। पूर्ण 10016 मरम्मत और सभी सर्विस मॉड्यूल का पूरा कार्यान्वयन भविष्य का काम हैं; Windows पैकेज प्रयोगात्मक alpha है। कार्यान्वयन की उपलब्धता और hardware compatibility को अलग रखें। दूसरे contributors का काम अनावश्यक न बदलें।

Android ऐप द्वारा पहचाने गए 23 ड्रोन कोड के लिए उन्नत कैलिब्रेशन उपलब्ध है। `127.0.0.1:40007` पर अधिकृत स्थानीय कंट्रोलर रिले चालू करें और उन्नत गिम्बल कैलिब्रेशन में स्थिति संबंधी निर्देशों का पालन करें। Android की सूची में Spark नहीं है। मॉडल और फ़र्मवेयर की पुष्टि वास्तविक उपकरण पर होनी बाकी है। [उन्नत कैलिब्रेशन गाइड](docs/advanced-gimbal.hi.md)

संदर्भ इंटरफ़ेस और कैटलॉग लेबल 12 भाषाओं में हैं: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`। GitHub दस्तावेज़/फ़ॉर्म पाँच भाषाओं में हैं; मौजूदा PCB नियंत्रण अंग्रेज़ी/तुर्की में हैं। CLI मदद अंग्रेज़ी में है; तकनीकी लॉग अपनी स्रोत भाषा में रहते हैं। OSDSS COM या LibUSB से DJI ड्रोन को अपने आप पहचानता है। स्थिर शीर्ष पट्टी में मॉडल और पोर्ट दिखते हैं। जुड़े रहने पर पोर्ट दोबारा खोले बिना उसकी उपस्थिति जाँची जाती है। USB उपकरणों की सूची ग्राहक के USB Bridge में है। `--demo` चार ऑफ़लाइन नमूनों का उपयोग करता है; स्क्रीनशॉट/self-check हार्डवेयर नहीं खोजते। स्थानीय Windows x64 alpha परीक्षण पैकेज उपलब्ध है। GitHub पर OSDSS सर्विस ऐप का स्थिर EXE संस्करण प्रकाशित नहीं हुआ है। इस alpha में लागू सेवाएँ हैं; सभी 11 मॉड्यूल के पूरे ऐप के लिए अतिरिक्त इंजन और एकीकरण आवश्यक हैं। [इंटरफ़ेस गाइड](examples/reference-ui/README.hi.md).
