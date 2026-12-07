# स्रोत और डेस्कटॉप रिलीज़

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Alpha.6 USB Nexus द्वारा बताए गए सभी USB उपकरण DJI विक्रेता फ़िल्टर के बिना दिखाता है। एक ही उपकरण हो तब भी उसे स्पष्ट रूप से चुनें; रीफ़्रेश सूची फिर लोड करता है। चुना उपकरण हटने पर दूसरा उपकरण नहीं चुना जाता। USB सीरियल अडैप्टर अपने मूल USB उपकरण के रूप में दिख सकते हैं; केवल COM पोर्ट साझा करने योग्य USB उपकरण नहीं है। USB Nexus सूची में अनुपस्थित Windows उपकरण यहाँ से साझा नहीं हो सकते। सूची में होना DJI सर्विस अनुकूलता का प्रमाण नहीं है। साझा करने के लिए चुने तकनीशियन की स्वीकृति अभी भी आवश्यक है।

Alpha.5 दोनों Windows EXE, विंडो शीर्षक और टास्कबार में साझा OSDSS ड्रोन आइकन जोड़ता है। मूल SVG, PNG और कई आकारों वाला ICO `assets/branding` में हैं। ऐप की 12 इंटरफ़ेस भाषाएँ और दस्तावेज़ों की पाँच भाषाएँ बनी रहती हैं।


प्रोजेक्ट में Python लाइब्रेरी, मूल Qt तकनीशियन अनुप्रयोग और Windows x64 के लिए एक फ़ाइल वाला ग्राहक अनुप्रयोग **`customer.exe`** है। तकनीशियन मुख्य OSDSS पैकेज उपयोग करता है; ग्राहक केवल `customer.exe` डाउनलोड करके खोलता है। USB समर्थन तैयार करने में Windows प्रशासक की अनुमति या पुनः आरंभ आवश्यक हो सकता है। प्रयोगात्मक फ़ाइलें [GitHub Releases](https://github.com/aytacengin/OSDSS/releases) में मिलती हैं; मेल खाते संस्करण की फ़ाइलें और सत्यापन नोट देखें। ये स्थिर रिलीज़ या हार्डवेयर संगतता का प्रमाण नहीं हैं। [USB Bridge मार्गदर्शिका](usb-bridge.hi.md) देखें।

ग्राहक डाउनलोड का निर्धारित पता [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe) है। EXE और संबंधित स्रोत फ़ाइलें GitHub Releases पर रहती हैं। वेबसाइट तैनाती और सत्यापन के लिए [USB Bridge मार्गदर्शिका](usb-bridge.hi.md) देखें।

हर बदलाव और release से पहले language check चलाकर प्रभावित पाँचों पाठ अपडेट करें।

विकास में CHANGELOG का `Unreleased` उपयोग करें। एक संगत, tested increment बनने पर release करें; हर commit पर जरूरी नहीं। शुरुआती `0.x` API बदल सकती है, स्पष्ट बताएँ। Clean installation, offline suite, bundled profiles/translations, docs examples और tag होने वाला exact commit जाँचें। Hardware claims को अलग model/firmware evidence चाहिए।

Release notes में version, ठोस बदलाव, implemented features का scope, device/firmware और evidence (या अभी hardware operations नहीं), offline run/platform links, अलग hardware reports, known limitations/untested environments, upgrade के API/config बदलाव और contributors दें।

Source snapshot को tested firmware package न कहें। GitHub का automatic ZIP repository files का archive है, executable application नहीं।
