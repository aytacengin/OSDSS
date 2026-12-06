# مكوّن PCB قابل للتضمين في Python

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.hi.md) · **العربية**

</div>

<div dir="rtl">

تضم وحدة PCB محدد طراز وعلامتي تبويب منفصلتين لـPCB وPDF وعارضاً مضمّناً للملفات الـ48 المرفقة (29 PCB و19 PDF). يرشّح اختيار الطراز المستندات فقط، ولا يغيّر ملف صيانة الطائرة المتصلة. يبقى فتح الملفات المحلية وتصفح صفحات PDF متاحين. أسماء المجلدات قرائن لمجموعة المصدر؛ ولم يُتحقق من توافق مراجعة اللوحة. [المكتبة والملفات](../assets/board-library/README.ar.md)

في وحدة PCB بالتطبيق، يخفي فتح الملف بنجاح قائمة الملفات لإتاحة مساحة أكبر للمستند. يُظهر زر الملفات القائمة أو يخفيها؛ ويعيد تغيير الطراز أو تبويب PCB/PDF إظهارها. يخفي توسيع العرض الشريط العلوي الرئيسي وقائمة الصيانة والعنوان العام. تبقى عناصر طراز/نوع اللوحة وزرا الملفات والعرض العادي ورابط coder السفلي ظاهرة؛ ويعيد العرض العادي التخطيط المعتاد. تستخدم لوحة PCB خلفية رمادية فاتحة مع إبرازات متباينة للمكونات والأطراف والاتصالات.

تكون تسميات المكوّنات افتراضياً على Auto: تختفي في العرض العام وتظهر تسميات غير متداخلة عند التكبير. يمكن إظهارها كلها أو إخفاؤها عبر Always/Off؛ يبقى اسم المكوّن المحدد أو تحت المؤشر مقروءاً. يحافظ النص على حجمه المعروض ولا يكبر مع التكبير. تُلائم اللوحة المساحة عند فتحها، ويحافظ تغيير حجم النافذة على تكبير المستخدم.

يُدمج `QWidget` الأصلي الاختياري من PySide6 مباشرةً في وحدة PCB بالواجهة المرجعية، ويمكن إعادة استخدامه في تطبيقات Python أخرى. لا متصفح أو خادم HTML أو اعتماد على FlexBV. تثبّت `.[board-ui]` فك XZZ وPySide6 Essentials؛ ولـPDF أيضاً استخدم `.[boards,board-ui]`. لا يستورد الفهرس الأساسي أو `BoardModel` مكتبة Qt. عناصر التحكم بالإنجليزية والتركية، منفصلة عن لغات الفهرس الاثنتي عشرة.

تحتاج أنظمة Debian/Ubuntu المصغرة `libegl1` و`libopengl0`. وضع `QT_QPA_PLATFORM=offscreen` للاختبارات بلا شاشة؛ الاستخدام التفاعلي يحتاج بيئة عرض. يملك المضيف `QApplication` والنافذة والتخطيط. الاستيراد لا يفتح نافذة أو حلقة أحداث. `load_file` صريح ومتزامن وقد يوقف GUI مؤقتاً للملفات الكبيرة؛ التحليل يسبق الاستبدال فيحفظ اللوحة السابقة عند خطأ الإدخال. يعالج المضيف الأخطاء ويستدعي `fit_board()` بعد توفر الأبعاد؛ عمليات QWidget في مسار GUI. لم تُختبر حزمة EXE.

اختيار تسمية المكون يحدد المكون وشبكاته المنفصلة، ولا يفترض قصرها عبر الجسم. النقر على طرف أو طرف بقائمة التفاصيل يعزل شبكته الدقيقة ويبرز الأطراف والتسميات المرتبطة؛ الخطوط المتقطعة عضوية شبكة مشتركة. يبحث المرجع والتسمية المخزنة واسم الشبكة؛ الأسماء المتكررة تحافظ على IDs مختلفة. تظهر 100 نتيجة كحد أقصى مع العدد الكلي.

يمكن تبديل الطبقات الرقمية منفردة؛ أرقامها ليست أسماء أمام/خلف موثقة. تبقى الأطراف مرئية لأن طبقتها وجهتها مجهولتان. اسحب الفراغ للتحريك والعجلة للتكبير، مع الملاءمة والمسح؛ الاختيار لا يعيد التكبير. يمكن إخفاء الروابط المنطقية.

API: `select_component(component_id)`, `select_pin("pin:0")`, `select_net(net_id)`, `set_layer_visible(layer_id, bool)`. المعرفات للملف الحالي فقط. لا تُنشأ روابط للشبكة 0 أو غير المحلولة. يعمل `BoardModel` دون Qt؛ يحتوي الرابط IDs الطرفين والشبكة، لا مسار النحاس المستعاد. تُحفظ الإحداثيات، والتسمية عند متوسط الأطراف الحقيقية، ولا موقع مصطنع لمكوّن بلا أطراف. تسري [حدود القارئ](board-documents.ar.md) للجهة والانعكاس والثقوب والتعليقات.

تغطي الاختبارات المصطنعة نقرات Qt الفعلية دون شاشة والطبقات والبحث والتفاصيل وإعادة التحميل والإدخال الخاطئ والأسماء المكررة والشبكات المنفصلة/غير المسندة. حُمّلت لوحة IMU محلية 805 أطراف/8 طبقات وMavic 3 ذات 11,898 طرفاً/14 طبقة دون تعديل المصادر. لا يثبت ذلك الصحة الكهربائية أو توافق مراجعة اللوحة أو اكتمال التطبيق أو EXE.

## أمثلة الأوامر وAPI

<div dir="ltr">

```bash
python -m pip install ".[board-ui]"
```

</div>

<div dir="ltr">

```python
from drone_service.board_widget import BoardWidget

# The host already owns QApplication, its main window and layout.
viewer = BoardWidget(parent=your_panel, language="tr")
your_layout.addWidget(viewer)
viewer.load_file("local-boards/board.pcb")
viewer.selection_changed.connect(handle_board_selection)
```

</div>

<div dir="ltr">

```python
from drone_service.board_model import BoardModel

model = BoardModel.from_file("local-boards/board.pcb")
print(model.layers)
result = model.search("GND")
net = next(item for item in result["items"] if item["kind"] == "net")
selection = model.select_net(net["id"])
print(selection["component_ids"], selection["links"])
```

</div>

</div>
