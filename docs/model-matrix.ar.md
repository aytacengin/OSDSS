# طرازات DJI ومراجع المعايرة

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.hi.md) · **العربية**

</div>

قرأ OSDSS الرقم التسلسلي وإصدار البرنامج الثابت عبر منفذ COM على طائرة DJI Spark ‏(WM100A) بالإصدار `01.00.1000`. أكد الجيمبال اكتمال معايرة المحور بعد 13 ثانية ومعايرة هول الخطية بعد 27 ثانية. اضغط مرة واحدة على بطاقة معايرة الجيمبال القياسية لتشغيل المرحلتين بالتتابع. تعرض النافذة التقدم كنسبة مئوية. عندما تؤكد الطائرة اكتمال المعايرة، اضغط على «تم» لإغلاق النافذة.

تفتح البطاقة الأولى في قائمة المثبّت المعايرة القياسية أو المتقدمة حسب الطراز. وتختلف بطاقات الأخطاء أسفلها باختلاف الطائرة. يظهر 40021 في جميع طرز الكتالوج باستثناء Spark وMavic Pro وMavic Air. يظهر 40011 (باستثناء Spark) للطائرات التي تستخدم المعايرة القياسية. وتظهر بطاقة الكاميرا المشتركة 10016 / 10017 للطرازات الخمسة عشر التالية — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

<div dir="rtl">

تتوفر المعايرة المتقدمة للطرازات الـ18 المدرجة في الدليل. شغّل مرحّل وحدة التحكم المحلي على `127.0.0.1:40007` واتبع تعليمات وضعية الطائرة. يستخدم Spark المعايرة العادية. [دليل المعايرة المتقدمة](advanced-gimbal.ar.md).

يذكر المصدر نجاح Joint Coarse لـWM265E في 2026-09-03 دون firmware دقيق/سجل خام مراجع هنا. فشل اختبار WA151 في 2026-09-04 لعدم تمركز yaw. لا يعمم ذلك على Android أو كل firmware.

| الطائرة / الملف | الرمز | Android المتقدم | سطح المكتب المتقدم | وضع المصنع | تحديث firmware |
| --- | --- | --- | --- | --- | --- |
| [DJI Agras MG-1](../src/drone_service/profiles/agras-mg-1.json) | `MG1` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Agras MG-1S](../src/drone_service/profiles/agras-mg-1s.json) | `MG1S` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Air 2](../src/drone_service/profiles/mavic-air-2.json) | `WM231` | معروف؛ مسار مشترك | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Air 2S](../src/drone_service/profiles/air-2s.json) | `WM232` | معروف؛ مسار مشترك | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Air 3](../src/drone_service/profiles/air-3.json) | `WA233` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Air 3S](../src/drone_service/profiles/air-3s.json) | `WA234` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Avata](../src/drone_service/profiles/avata.json) | `WM169` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Avata 2](../src/drone_service/profiles/avata-2.json) | `WA520` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Avata 360](../src/drone_service/profiles/avata-360.json) | `WA530` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI FPV](../src/drone_service/profiles/fpv.json) | `WM170` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Flip](../src/drone_service/profiles/flip.json) | `WA141` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Inspire 1](../src/drone_service/profiles/inspire-1.json) | `WM600` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Inspire 1 Pro](../src/drone_service/profiles/inspire-1-pro.json) | `WM610` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Inspire 2](../src/drone_service/profiles/inspire-2.json) | `WM620` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Inspire 3](../src/drone_service/profiles/inspire-3.json) | `WM630` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Lito 1](../src/drone_service/profiles/lito-1.json) | `WA152` | معروف؛ مسار مشترك | لا سجل | مدعوم وفق ملاحظات المشروع | لا مطابقة |
| [DJI Lito X1](../src/drone_service/profiles/lito-x1.json) | `WA151` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Matrice 100](../src/drone_service/profiles/matrice-100.json) | `MAT100` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Matrice 200](../src/drone_service/profiles/matrice-200.json) | `MAT200` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Matrice 4T](../src/drone_service/profiles/matrice-4t.json) | `WA345T` | — | — | مدعوم وفق ملاحظات المشروع | — |
| [DJI Matrice 600](../src/drone_service/profiles/matrice-600.json) | `MAT600` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | لا مطابقة |
| [DJI Mavic 2](../src/drone_service/profiles/mavic-2.json) | `WM240` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mavic 2 Enterprise](../src/drone_service/profiles/mavic-2-enterprise.json) | `WM245` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mavic 2 Enterprise (RTK)](../src/drone_service/profiles/mavic-2-enterprise-rtk.json) | `WM247` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mavic 2 Enterprise Dual](../src/drone_service/profiles/mavic-2-enterprise-dual.json) | `WM246` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mavic 3](../src/drone_service/profiles/mavic-3.json) | `WM260` | معروف؛ مسار مشترك | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 3 Classic](../src/drone_service/profiles/mavic-3-classic.json) | `WM2605` | معروف؛ مسار مشترك | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 3 Enterprise](../src/drone_service/profiles/mavic-3-enterprise.json) | `WM265E` | غير مدرج | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 3 Multispectral](../src/drone_service/profiles/mavic-3-multispectral.json) | `WM265M` | غير مدرج | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 3 Pro](../src/drone_service/profiles/mavic-3-pro.json) | `WM261` | معروف؛ مسار مشترك | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 3 Thermal](../src/drone_service/profiles/mavic-3-thermal.json) | `WM265T` | غير مدرج | مفعل: Joint Coarse | مفعل بالمصدر | مسار معرف |
| [DJI Mavic 4 Pro](../src/drone_service/profiles/mavic-4-pro.json) | `WA341` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Mavic Air](../src/drone_service/profiles/mavic-air.json) | `WM230` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mavic Mini](../src/drone_service/profiles/mavic-mini.json) | `WM160` | معروف؛ مسار مشترك | مفعل: DevMode | معطل بالمصدر | مسار معرف |
| [DJI Mavic Pro](../src/drone_service/profiles/mavic-pro.json) | `WM220` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |
| [DJI Mini 2](../src/drone_service/profiles/mini-2.json) | `WM161` | معروف؛ مسار مشترك | مفعل: DevMode | معطل بالمصدر | مسار معرف |
| [DJI Mini 2 SE](../src/drone_service/profiles/mini-2-se.json) | `WM1615` | معروف؛ مسار مشترك | مفعل: DevMode | معطل بالمصدر | مسار معرف |
| [DJI Mini 3](../src/drone_service/profiles/mini-3.json) | `WM163` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Mini 3 Pro](../src/drone_service/profiles/mini-3-pro.json) | `WM162` | معروف؛ مسار مشترك | معطل: DevTool | مفعل بالمصدر | مسار معرف |
| [DJI Mini 4 Pro](../src/drone_service/profiles/mini-4-pro.json) | `WA140` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k.json) | `WA1617` | غير مدرج | مفعل: DevMode | معطل بالمصدر | مسار معرف |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k-wm1617.json) | `WM1617` | معروف؛ مسار مشترك | لا سجل | غير مدعوم وفق ملاحظات المشروع | لا مطابقة |
| [DJI Mini 5 Pro](../src/drone_service/profiles/mini-5-pro.json) | `WA150` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Mini SE](../src/drone_service/profiles/mini-se.json) | `WM1605` | معروف؛ مسار مشترك | مفعل: DevMode | معطل بالمصدر | مسار معرف |
| [DJI Neo](../src/drone_service/profiles/neo.json) | `WA521` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Neo 2](../src/drone_service/profiles/neo-2.json) | `WA020` | معروف؛ مسار مشترك | مفعل: DevMode | مفعل بالمصدر | مسار معرف |
| [DJI Phantom 3 4K](../src/drone_service/profiles/phantom-3-4k.json) | `WM325` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced-p3s.json) | `P3S` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced.json) | `WM322` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional-p3x.json) | `P3X` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional.json) | `WM323` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard-p3c.json) | `P3C` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard.json) | `WM321` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 Advanced](../src/drone_service/profiles/phantom-4-advanced.json) | `WM332` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 Multispectral](../src/drone_service/profiles/phantom-4-multispectral.json) | `WM336` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 Pro 2.0](../src/drone_service/profiles/phantom-4-pro-2-0.json) | `WM335` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 Professional](../src/drone_service/profiles/phantom-4-professional.json) | `WM331` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 RTK](../src/drone_service/profiles/phantom-4-rtk.json) | `WM334` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Phantom 4 Standard](../src/drone_service/profiles/phantom-4-standard.json) | `WM330` | غير مدرج | مفعل: DevMode | مفعل بالمصدر | مسار USB معطل |
| [DJI Spark](../src/drone_service/profiles/spark.json) | `WM100` / `WM100A` | غير مدرج | معطل: DevTool | معطل بالمصدر | مسار معرف |

Air 2/WM231 وAir 2S/WM232 وMini 3 Pro/WM162 معطلة مكتبياً ومعروفة بمسار Android المشترك. لا دمج تلقائي لـMini 4K WA1617/WM1617. Lito 1/WA152 سجل Android فقط. Mavic 3 Cine ضمن مجموعة عائلة دون ملف مستقل. عمودا المصنع والـfirmware للمصدر؛ تعطيل USB لا يعطل كل طرق التحديث. المواضع والبصمات في [الكتالوج](../src/drone_service/reference_catalog.json) و[دليل المعايرة](advanced-gimbal.ar.md).

</div>
