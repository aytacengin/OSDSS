# तीसरे पक्ष के नोटिस

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.ar.md)

</div>

`src/drone_service/board_reader.py` का XZZPCB reader OpenBoardView format reader के संदर्भ से विकसित हुआ। Python implementation bounded parsing और स्पष्ट metadata limits जोड़ता है; FlexBV code नहीं है।

`cc76e697c85efd2285134dfe2df0b7809e4a49d0`

- [XZZPCBFile.cpp](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp)
- [MIT license](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/LICENSE)
[XZZ format specification](https://github.com/AlexeyInwerp/BoardRipper/blob/293e3a973559d8fcd891bb00747be53289389bcb/docs/formats/XZZ_FORMAT.md)

Copyright (c) 2016 Chloridite and OpenBoardView contributors

The MIT License (MIT)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

Public XZZ specification से field layout, encoding और format interoperability key जाँचे गए; BoardRipper implementation या दस्तावेज़ पाठ शामिल नहीं। Offsets local files से भी जाँचे। ये notices software references के हैं, निजी PDF/PCB के नहीं। दिया गया बोर्ड संग्रह और उसका मेटाडेटा [बोर्ड लाइब्रेरी](assets/board-library/README.hi.md) में वर्णित हैं। FlexBV EXE या APK वितरित नहीं होते।

## वैकल्पिक USB library dependency

`libusb-package` optional `transport` dependency है। उसका Python code Apache 2.0 और native libusb library/source LGPLv2.1 में है; [upstream license जानकारी](https://github.com/pyocd/libusb-package/blob/main/README.md#license) देखें।

## Google Android SDK Platform-Tools फ़ाइलें

आधिकारिक 33.0.3 archive की चुनी हुई Windows x86 files अपरिवर्तित रखी गई हैं। Upstream [NOTICE.txt](assets/tools/windows-x86/fastboot/NOTICE.txt) और [source.properties](assets/tools/windows-x86/fastboot/source.properties) साथ हैं; [manifest.json](assets/tools/windows-x86/fastboot/manifest.json) source archive और hashes दर्ज करता है। ये अलग third-party files हैं जिनके upstream notices सुरक्षित हैं।

## Air reference helper files

Air helper folder में reference `fastboot.exe` / `libusbex.exe`, legacy `libusb0.dll` और आधिकारिक Google companion DLL हैं। मूल notices और libusb license text [folder](assets/tools/windows-x86/air-camera-service/README.hi.md) में सुरक्षित हैं; [manifest.json](assets/tools/windows-x86/air-camera-service/manifest.json) हर file का स्रोत और verification limits दर्ज करता है। दिए गए `libusbex.exe` का अलग origin/license स्थापित नहीं है; इन files को project license से दोबारा license नहीं किया गया। रखा गया `COPYING_LGPL.txt` वर्तमान upstream का LGPLv3 text है; 1.2.6.0 release notice से मिलान स्थापित नहीं है।

## ऑफ़लाइन देश और शहर डेटा

डेटा: [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database), रिलीज़ v5.2.0-export.1। अनुकूलित देश/शहर डेटाबेस [ODbL 1.0](src/drone_service/location_data/LICENSE-ODbL-1.0.txt) के अंतर्गत रहता है। देश के प्रदर्शन लेबल [Unicode CLDR 48.0.0](https://github.com/unicode-org/cldr-json/tree/48.0.0) से हैं, Copyright © 2015-2024 Unicode, Inc., और [Unicode License v3](src/drone_service/location_data/LICENSE-Unicode-3.0.txt) के अंतर्गत हैं। मूल स्रोत नोटिस और README [location_data](src/drone_service/location_data) में सुरक्षित हैं; [provenance.json](src/drone_service/location_data/provenance.json) स्रोत, हैश, अनुकूलन और कवरेज दर्ज करता है। स्नैपशॉट समुदाय द्वारा संभाला जाता है; शहर/क्षेत्र नाम स्रोत वर्तनी रखते हैं और हर बस्ती शामिल नहीं है।

## वैकल्पिक बैटरी HID निर्भरता

वैकल्पिक `battery` extra [hidapi 0.15.0 / cython-hidapi](https://pypi.org/project/hidapi/0.15.0/) उपयोग करता है। स्थापित `LICENSE.txt` में GPLv3, BSD-शैली या मूल cython-hidapi लाइसेंस के विकल्प हैं। स्थानीय Windows बिल्ड स्थापित वितरण से `LICENSE.txt`, `LICENSE-gpl3.txt`, `LICENSE-bsd.txt` और `LICENSE-orig.txt` रखता है; मूल नोटिस सुरक्षित रहते हैं। BatteryKiller EXE और संदर्भ Silicon Labs DLL, OSDSS बैटरी रनटाइम नहीं हैं।

<!-- usb-bridge:start -->
## USB Nexus / cloudflared / Microsoft रनटाइम

USB Bridge एडेप्टर अपरिवर्तित **USB Nexus 1.1.3** कमांड-लाइन सेवा का स्थानीय API उपयोग करता है। स्रोत कमिट `5607c00f30049df88dad6d1fbc92449eb50ff681` और लाइसेंस **GPL-3.0-or-later** है। बिल्ड निश्चित हैश वाले मूल पैकेज से CLI और Windows USB समर्थन फ़ाइलें निकालता है; OSDSS उनकी स्थापना और उपयोग संभालता है। अलग USB Nexus डेस्कटॉप और स्थापना स्क्रीन OSDSS का उपयोगकर्ता इंटरफ़ेस नहीं हैं। वितरण में पूरा संबंधित मूल स्रोत और मूल सूचनाएँ सुरक्षित रहती हैं।

ग्राहक पक्ष के VirtualBox 7.2.20 USB ड्राइवर अपनी मूल **GPL-3.0** सूचनाएँ और तकनीशियन पक्ष का **usbip-win2** इंस्टॉलर **BSD-2-Clause** लाइसेंस बनाए रखते हैं। इंटरनेट परिवहन में **Apache-2.0** के अंतर्गत अपरिवर्तित **cloudflared 2026.12.0** और Python `websockets==17.4` निर्भरता उपयोग होती है। Windows स्थापना पैकेज में Microsoft के अपने लाइसेंस के अंतर्गत अपरिवर्तित **Microsoft Visual C++ x64 Redistributable 14.52.37029.0** भी है। घटक `third_party/usb-nexus/dependency-lock.json` और तैयार समर्थन मैनिफ़ेस्ट में दर्ज हैं। पूरा पैकेज पुनर्वितरित करते समय विक्रेता सूचनाएँ सुरक्षित रखें। AirForge कोड या संशोधित AirForge सेवा उपयोग नहीं होती।

[USB Nexus स्रोत](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) · [usbip-win2](https://github.com/vadimgrn/usbip-win2) · [cloudflared](https://github.com/cloudflare/cloudflared/tree/2026.12.0) · [Microsoft रनटाइम](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
एक-फ़ाइल `customer.exe` में `customer-compliance.zip` शामिल है, जिसमें `application-source.zip`, `LICENSES/` और USB Nexus का संबंधित स्रोत ZIP रहता है। वैकल्पिक `--export-compliance` कमांड मौजूद फ़ाइल पर लिखे बिना यह अभिलेख निकालता है। रिलीज़ संबंधित स्रोत, अनुपालन और बिल्ड मैनिफेस्ट फ़ाइलें अलग भी देती है; ग्राहक EXE चलाने के लिए वे जरूरी नहीं हैं। पुनर्वितरण में ये सूचनाएँ और संबंधित स्रोत सुरक्षित रखें।

ग्राहक को दिखाया वेबसाइट पता GitHub Release फ़ाइल पर रीडायरेक्ट करने के लिए निर्धारित है; EXE और संबंधित स्रोत डाउनलोड GitHub पर ही रहते हैं। यह रूट लाइसेंस और स्रोत वितरण की आवश्यकताओं का विकल्प नहीं है।
<!-- usb-bridge:end -->
