# स्रोत और डेस्कटॉप रिलीज़

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

प्रोजेक्ट में Python लाइब्रेरी, मूल Qt डेस्कटॉप अनुप्रयोग और प्रयोगात्मक Windows x64 पैकेज शामिल हैं। एक ही डेस्कटॉप EXE तकनीशियन कार्यक्षेत्र और `--customer` के माध्यम से USB Bridge ग्राहक मोड देता है; `OSDSS Customer Mode.cmd` उस मोड को खोलता है। प्रयोगात्मक परीक्षण पैकेज [GitHub Releases](https://github.com/aytacengin/OSDSS/releases) के माध्यम से वितरित होते हैं; उपलब्ध पैकेज और उनके सत्यापन नोट वहाँ देखें। ये पैकेज स्थिर रिलीज़ या हार्डवेयर संगतता का प्रमाण नहीं हैं। स्थापना और वर्तमान सत्यापन सीमाओं के लिए [USB Bridge मार्गदर्शिका](usb-bridge.hi.md) देखें।

हर बदलाव और release से पहले language check चलाकर प्रभावित पाँचों पाठ अपडेट करें।

विकास में CHANGELOG का `Unreleased` उपयोग करें। एक संगत, tested increment बनने पर release करें; हर commit पर जरूरी नहीं। शुरुआती `0.x` API बदल सकती है, स्पष्ट बताएँ। Clean installation, offline suite, bundled profiles/translations, docs examples और tag होने वाला exact commit जाँचें। Hardware claims को अलग model/firmware evidence चाहिए।

Release notes में version, ठोस बदलाव, implemented features का scope, device/firmware और evidence (या अभी hardware operations नहीं), offline run/platform links, अलग hardware reports, known limitations/untested environments, upgrade के API/config बदलाव और contributors दें।

Source snapshot को tested firmware package न कहें। GitHub का automatic ZIP repository files का archive है, executable application नहीं।
