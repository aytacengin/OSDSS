# مكتبة اللوحات

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · **العربية**

</div>

<div dir="rtl">

تغطي مخططات KiCad الثلاثة لطائرة Phantom 3 Professional لوحة التحكم المركزية بالمحركات ولوحة التحكم بالطيران ولوحة المثبّت العلوية. اختر مكوّناً أو نقطة لحام لعرض الشبكة المتصلة به. [المصدر](https://github.com/o-gs/dji-hardware-schematics/tree/902279deb1b3cce274eb6b09b6e64cebd5117484)

تضم المجموعة المرفقة **51 ملفاً دون تعديل: 32 PCB و19 PDF، بإجمالي 85,100,331 بايت**. قُرئت الملفات الـ51 بالمحلل الفعلي. تُحفظ مسارات المجلدات الأصلية وقيم SHA-256 لكل ملف في [manifest.json](manifest.json).

افتح وحدة PCB واختر طرازاً، ثم اختر ملفاً من تبويب PCB أو PDF. إذا لم يطابق الملف المتصل مجموعة واحدة بوضوح، يبدأ اختيار الطراز فارغاً دون ملفات في تبويب PCB. يمكن اختيار المجموعة مسبقاً عندما يرتبط الملف المتصل بمجموعة واحدة فقط. تحديثات اكتشاف الجهاز اللاحقة لا تستبدل اختيار المستخدم.

تستخدم قائمة الطرازات أسماء طائرات واضحة من كل قيمة `model_label` في البيان؛ وتبقى مسارات المجلدات الأصلية كما هي. تُرشّح القائمة بالطراز ونوع المستند معاً. إذا لم توجد ملفات للنوع تظهر رسالة قائمة فارغة؛ ويؤدي تغيير الطراز أو التبويب إلى مسح المستند السابق دون فتح ملف تلقائياً.

يمكن فتح PCB/PDF محلي دون اختيار من المكتبة عند الحاجة: يُختار التبويب المناسب ويظهر المصدر كملف محلي. تبقى أزرار السابق/التالي لصفحات PDF. تدعم عناصر المكتبة 12 لغة؛ وتبقى عناصر مكوّن PCB الأساسي بالإنجليزية/التركية.

في وحدة PCB بالتطبيق، يخفي فتح الملف بنجاح قائمة الملفات لإتاحة مساحة أكبر للمستند. يُظهر زر الملفات القائمة أو يخفيها؛ ويعيد تغيير الطراز أو تبويب PCB/PDF إظهارها. يخفي توسيع العرض الشريط العلوي الرئيسي وقائمة الصيانة والعنوان العام. تبقى عناصر طراز/نوع اللوحة وزرا الملفات والعرض العادي ورابط coder السفلي ظاهرة؛ ويعيد العرض العادي التخطيط المعتاد. تستخدم لوحة PCB خلفية رمادية فاتحة مع إبرازات متباينة للمكونات والأطراف والاتصالات.

اختيار الطراز مرشح مستندات فقط، ولا يغيّر ملف صيانة الجهاز الفعلي. تستخدم أسماء العرض أسماء طرازات واضحة؛ وتبقى أسماء مجلدات المصدر وأساس تحديد الطراز في البيان. تحقّق من مراجعة اللوحة قبل تفسير الرسم.

حدّد مشرف المشروع زوج PCB/PDF الأصلي `DJI 4P IMU` بأنه **DJI Phantom 4 Pro — IMU (P02073.05)**. يسجل البيان `source_model_label` و`model_basis: maintainer_identified` و`board_code: P02073.05` والارتباط `phantom-4-professional` لترشيح المستندات. لم تتغير المسارات أو أسماء الملفات أو قيم SHA-256 الأصلية.

ملفات PCB/PDF مضمنة في المستودع وZIP المصدر. افتح مجلدات المجموعات أدناه للوصول إلى الملفات منفردة. لا يُضمّن عارض EXE خارجي ولا يلزم FlexBV.

| المجموعة | PCB | PDF |
| --- | --- | --- |
| [DJI Phantom 4 Pro — IMU (P02073.05)](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Air 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Air 2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Air 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mavic Mini](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini 4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.ar.md) · [BoardWidget](../../docs/pcb-widget.ar.md)

</div>
