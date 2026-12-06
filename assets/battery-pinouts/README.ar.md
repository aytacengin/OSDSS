# مراجع توصيل أطراف البطاريات

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · **العربية**

</div>

<div dir="rtl">

خمس صور PNG أصلية لتوصيل الأطراف من برامج BatteryKiller المرجعية المقدمة. استخدم الروابط التالية لفتح صورة الطراز المحدد أو تنزيلها.

| الطراز | PNG | الحجم (بايت) | عنوان المصدر الأصلي |
| --- | --- | ---: | --- |
| DJI Mavic 2 Pro / Zoom | [فتح / تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-2-pro-zoom.png) | 200233 | `Mavic 2 pro/zoom` |
| DJI Mavic Air | [فتح / تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air.png) | 204379 | `Mavic Air 1` |
| DJI Air 2 | [فتح / تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air-2.png) | 201061 | `Mavic Air 2` |
| DJI Mini 2 | [فتح / تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mini-2.png) | 168149 | `Mavic 2 mini` |
| DJI Mavic Mini | [فتح / تنزيل](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-mini.png) | 259639 | `Mavic 1 mini` |

يسجل [manifest.json](manifest.json) حجم كل صورة وSHA-256 ومدخل المورد المُدار الأصلي وبصمات ملفات EXE المصدر وعلاقة تبويب/عنصر الواجهة المصدرية. تتطابق بيانات PNG بايتاً ببايت في الملفين المرجعيين، واستُخرجت دون إعادة ترميز.

تتبع أسماء الطرازات الواضحة كتالوج المشروع، وتُحفظ عناوين المصدر الأصلية في الجدول. يُعرض “Mavic 2 mini” باسم DJI Mini 2، و“Mavic 1 mini” باسم DJI Mavic Mini.

تحدد علاقات الطراز/الملف صورة المصدر فقط، ولا تثبت التوافق مع كل مراجعة بطارية أو نجاح الاتصال بالعتاد. يتضمن هذا المجلد صوراً مرجعية ووثائقها وبياناتها الوصفية؛ ولا يتضمن EXE أو DLL أو سير عمل للتحكم بالبطارية.

## نظرة عامة على توصيل CP2112

![نظرة عامة على توصيل CP2112](cp2112-connection.svg)

يوضح رسم OSDSS الأصلي USB → CP2112 وتوصيلات إشارات SDA/SCL/GND. إنه رسم تخطيطي، وليس صورة أو رسماً لترتيب الأطراف الفعلي. تحقق من الأطراف باستخدام تسميات المحوّل والرسم الخاص بالبطارية. يجب أن يلائم مستوى المنطق/السحب للأعلى البطارية؛ ولا يُفترض وجود مقاومات السحب المدمجة في لوحة تقييم Silicon Labs في كل محوّل. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

يوفر دليل التوصيل أيضاً ثمانية أنواع بطاريات مع روابط مصادر المُصنّع والجهد الاسمي وحدود جهد الشحن. هذه مواصفات لا إعدادات لمصدر طاقة خارجي. تبقى جميع قيم التغذية الخارجية غير موثّقة (`null`)؛ وسُجل اختلاف مصادر Mini 2 صراحةً. طابق الملصق والمراجعة بدقة، ولا تطبق حد الشحن المدرج مباشرةً على الأطراف. [battery-specs.json](battery-specs.json).

</div>
