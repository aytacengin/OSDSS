# إشعارات الأطراف الثالثة

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.hi.md) · **العربية**

</div>

<div dir="rtl">

طُوّر قارئ XZZPCB في `src/drone_service/board_reader.py` بالاستناد إلى قارئ OpenBoardView. يضيف تنفيذ Python تحليلاً محدود السجلات وحدود بيانات واضحة، دون شيفرة FlexBV.

`cc76e697c85efd2285134dfe2df0b7809e4a49d0`

- [XZZPCBFile.cpp](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp)
- [MIT license](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/LICENSE)
[XZZ format specification](https://github.com/AlexeyInwerp/BoardRipper/blob/293e3a973559d8fcd891bb00747be53289389bcb/docs/formats/XZZ_FORMAT.md)

<div dir="ltr">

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

</div>

استُشير توصيف XZZ العام لتخطيط الحقول والترميز ومفتاح توافق التنسيق؛ لا يتضمن المشروع تنفيذ BoardRipper أو نص وثائقه، وقورنت الإزاحات بملفات محلية. تخص الإشعارات مراجع البرنامج لا ملفات PDF/PCB الخاصة، وتُوثق مجموعة اللوحات المقدمة وبياناتها في [مكتبة اللوحات](assets/board-library/README.ar.md). ولا يُوزع FlexBV EXE أو APK.

## اعتمادية مكتبة USB الاختيارية

`libusb-package` اعتمادية اختيارية ضمن `transport`. شيفرتها Python بترخيص Apache 2.0 ومكتبة libusb الأصلية/مصدرها بترخيص LGPLv2.1؛ انظر [بيانات الترخيص الأصلية](https://github.com/pyocd/libusb-package/blob/main/README.md#license).

## ملفات Google Android SDK Platform-Tools

حُفظت ملفات Windows x86 المختارة من الأرشيف الرسمي 33.0.3 دون تعديل، مع [NOTICE.txt](assets/tools/windows-x86/fastboot/NOTICE.txt) و[source.properties](assets/tools/windows-x86/fastboot/source.properties) الأصليين. ويسجل [manifest.json](assets/tools/windows-x86/fastboot/manifest.json) أرشيف المصدر وبصمات الملفات. هذه ملفات مستقلة لطرف ثالث مع الحفاظ على إشعاراتها الأصلية.

## ملفات Air المساعدة المرجعية

يحفظ مجلد Air المساعد `fastboot.exe` / `libusbex.exe` المرجعيين و`libusb0.dll` القديم ومكتبات Google الرسمية المرافقة. تُحفظ الإشعارات الأصلية ونص ترخيص libusb في [المجلد](assets/tools/windows-x86/air-camera-service/README.ar.md)، ويسجل [manifest.json](assets/tools/windows-x86/air-camera-service/manifest.json) المصدر وحدود التحقق لكل ملف. لم يُثبت مصدر/ترخيص `libusbex.exe` المقدم بصورة مستقلة، ولا يعاد ترخيص هذه الملفات برخصة المشروع. نص `COPYING_LGPL.txt` المحفوظ من المصدر الحالي هو LGPLv3، ولم يُثبت تطابقه مع إشعار الإصدار 1.2.6.0.

## بيانات البلدان والمدن دون إنترنت

البيانات من [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database)، الإصدار v5.2.0-export.1. تبقى قاعدة البلدان/المدن المعدلة تحت [ODbL 1.0](src/drone_service/location_data/LICENSE-ODbL-1.0.txt). تأتي أسماء البلدان المعروضة من [Unicode CLDR 48.0.0](https://github.com/unicode-org/cldr-json/tree/48.0.0)، Copyright © 2015-2024 Unicode, Inc.، تحت [Unicode License v3](src/drone_service/location_data/LICENSE-Unicode-3.0.txt). حُفظت إشعارات المصدر وREADME الأصليان في [location_data](src/drone_service/location_data)؛ ويسجل [provenance.json](src/drone_service/location_data/provenance.json) المصادر والبصمات والتعديلات والتغطية. يصون المجتمع هذه النسخة؛ وتحتفظ أسماء المدن والمناطق بتهجئة المصدر، ولا تشمل كل تجمع سكاني.

## اعتماد HID الاختياري للبطارية

يستخدم الملحق الاختياري `battery` حزمة [hidapi 0.15.0 / cython-hidapi](https://pypi.org/project/hidapi/0.15.0/). يتيح `LICENSE.txt` المثبت الاختيار بين GPLv3 وترخيص بأسلوب BSD وترخيص cython-hidapi الأصلي. تجمع بنية Windows المحلية ملفات `LICENSE.txt` و`LICENSE-gpl3.txt` و`LICENSE-bsd.txt` و`LICENSE-orig.txt` من التوزيع المثبت مع حفظ الإشعارات الأصلية. ملفات BatteryKiller EXE وSilicon Labs DLL المرجعية ليست محرك البطارية في OSDSS.

</div>

<!-- usb-bridge:start -->
## USB Nexus / cloudflared / مكونات تشغيل Microsoft

يستخدم محوّل USB Bridge واجهة API المحلية لخدمة سطر الأوامر غير المعدّلة **USB Nexus 1.1.3**، ذات مراجعة المصدر `5607c00f30049df88dad6d1fbc92449eb50ff681` وترخيص **GPL-3.0-or-later**. يستخرج البناء CLI وملفات دعم USB لنظام Windows من حزمة المصدر المثبتة بالبصمة؛ ويتولى OSDSS تثبيتها واستخدامها. لا تمثل واجهتا سطح المكتب والتثبيت المستقلتان لـUSB Nexus واجهة مستخدم OSDSS. يحتفظ التوزيع بكامل المصدر الأصلي المقابل وإشعاراته.

تحتفظ برامج تشغيل VirtualBox 7.2.20 USB في جهة العميل بإشعارات **GPL-3.0** الأصلية، ويحتفظ مثبّت **usbip-win2** في جهة الفني بترخيص **BSD-2-Clause**. يستخدم نقل الإنترنت **cloudflared 2026.12.0** غير المعدّل بترخيص **Apache-2.0** واعتمادية Python `websockets==17.4`. وتتضمن حمولة إعداد Windows أيضًا حزمة **Microsoft Visual C++ x64 Redistributable 14.52.37029.0** غير المعدّلة بموجب ترخيص Microsoft الخاص بها. تُسجل المكونات في `third_party/usb-nexus/dependency-lock.json` وبيان الدعم المولّد. احتفظ بإشعارات الجهات الأصلية عند إعادة توزيع الحزمة الكاملة. لا تُستخدم شيفرة AirForge أو خدمته المعدّلة.

[مصدر USB Nexus](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) · [usbip-win2](https://github.com/vadimgrn/usbip-win2) · [cloudflared](https://github.com/cloudflare/cloudflared/tree/2026.12.0) · [مكونات تشغيل Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
يتضمن `customer.exe` أحادي الملف أرشيف `customer-compliance.zip` وفيه `application-source.zip` و`LICENSES/` وأرشيف ZIP للمصدر المقابل لـUSB Nexus. يصدّر الأمر الاختياري `--export-compliance` هذا الأرشيف دون الكتابة فوق ملف موجود. يوفر الإصدار أيضًا ملفات المصدر المقابل والامتثال وبيان البناء بصورة منفصلة؛ ولا يحتاج تشغيل ملف العميل إليها. احتفظ بهذه الإشعارات والمصادر المقابلة عند إعادة التوزيع.

عنوان الموقع المخصص للعميل مضبوط لإعادة التوجيه إلى ملف GitHub Release؛ وتبقى GitHub مضيف الملف التنفيذي وتنزيلات المصدر المقابلة. لا يحل هذا التوجيه محل متطلبات الترخيص وتوزيع المصدر.
<!-- usb-bridge:end -->
