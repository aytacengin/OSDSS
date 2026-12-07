# مراجع توصيل أطراف البطاريات

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · **العربية**

</div>

<div dir="rtl">

تُظهر رسومات OSDSS الأصلية نقاط التلامس المسمّاة من اليسار إلى اليمين عند النظر إلى البطارية والموصّل في الأعلى. تحقّق من إصدار البطارية قبل التوصيل.

| الطراز | نقاط التلامس من اليسار إلى اليمين |
| --- | --- |
| [DJI Mavic 2 Pro / Zoom](mavic-2-pro-zoom.png) | <bdi dir="ltr">+ · + · + · + · SDA · SCL · GND · GND · GND · GND</bdi> |
| [DJI Mavic Air](mavic-air.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Air 2](mavic-air-2.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Mini 2](mini-2.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |
| [DJI Mavic Mini](mavic-mini.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |

## نظرة عامة على توصيل CP2112

![نظرة عامة على توصيل CP2112](cp2112-connection.svg)

يوضح رسم OSDSS الأصلي USB → CP2112 وتوصيلات إشارات SDA/SCL/GND. إنه رسم تخطيطي، وليس صورة أو رسماً لترتيب الأطراف الفعلي. تحقق من الأطراف باستخدام تسميات المحوّل والرسم الخاص بالبطارية. يجب أن يلائم مستوى المنطق/السحب للأعلى البطارية؛ ولا يُفترض وجود مقاومات السحب المدمجة في لوحة تقييم Silicon Labs في كل محوّل. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

يوفر دليل التوصيل أيضاً ثمانية أنواع بطاريات مع روابط مصادر المُصنّع والجهد الاسمي وحدود جهد الشحن. هذه مواصفات لا إعدادات لمصدر طاقة خارجي. تبقى جميع قيم التغذية الخارجية غير موثّقة (`null`)؛ وسُجل اختلاف مصادر Mini 2 صراحةً. طابق الملصق والمراجعة بدقة، ولا تطبق حد الشحن المدرج مباشرةً على الأطراف. [battery-specs.json](battery-specs.json).

</div>
