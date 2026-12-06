# مخططات اللوحات ومراجع PCB

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.hi.md) · **العربية**

</div>

<div dir="rtl">

تضم وحدة PCB محدد طراز وعلامتي تبويب منفصلتين لـPCB وPDF وعارضاً مضمّناً للملفات الـ48 المرفقة (29 PCB و19 PDF). يرشّح اختيار الطراز المستندات فقط، ولا يغيّر ملف صيانة الطائرة المتصلة. يبقى فتح الملفات المحلية وتصفح صفحات PDF متاحين. أسماء المجلدات قرائن لمجموعة المصدر؛ ولم يُتحقق من توافق مراجعة اللوحة. [المكتبة والملفات](../assets/board-library/README.ar.md)

تُقرأ ملفات XZZPCB V1.0 وPDF محلياً دون FlexBV أو Android أو واجهة أو اتصال بالجهاز. تلميحات الاسم والطراز والمراجعة منفصلة عن فك المحتوى. تثبّت `.[boards]` اعتماديات فك التنسيق وPDFium وPNG؛ الفهرس الأساسي بلا اعتماديات تشغيل. [إشعارات الغير](../THIRD_PARTY_NOTICES.ar.md).

يبحث `board-index` الأسماء ويستبعد التنفيذيّات ويعرض مسارات نسبية، دون رفع أو تعديل أو فتح عارض. يعطي `board-read` بصيغة JSON المكونات وأسماء/إحداثيات الأطراف ومعرّفات/أسماء الشبكات ونقاط الاختبار وSHA-256 والأعداد والتغطية والتحذيرات. يضيف `--geometry` الخطوط والأقواس المدعومة. يختار البحث المطابقات والسجلات المرتبطة؛ الأعداد والتغطية للملف الأصلي، و`selection` للنتيجة المصفاة.

امتداد `.pcb` ليس تنسيقاً موحداً؛ تُرفض البنى غير المدعومة صراحة. تُحفظ إحداثيات المصدر بوحدة mil. الجهة والانعكاس وربط أجزاء اللوحة مجهولة. التسميات ليست BOM موثقة؛ لم تُفك الثقوب والصور المضمنة وذيول التعليقات كاملاً، ولا تُختلق الحقول الناقصة.

يصدر `board-render` ملف SVG ثابتاً، ويبرز البحث دون تغيير المقياس مع تراكب الطبقات المفكوكة. رموز الأطراف والخطوط ليست أبعاد تصنيع؛ لا تُستنتج أسلاك أو أحجام pads أو حدود مكونات ناقصة. العرض ليس مخططاً كهربائياً أو عارضاً تفاعلياً، ولا تُستبدل المخرجات الموجودة.

ترقيم PDF يبدأ من 1، وPNG يرفض الاستبدال؛ خفّض المقياس للصفحات الكبيرة. استخراج النص ليس OCR أو استنتاج اتصال كهربائي؛ تُعرض ملفات الصور حتى لو خلا النص. يُستخدم [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html). يضيف [مكوّن PCB الأصلي](pcb-widget.ar.md) النقر والشبكات المشتركة والطبقات بشكل منفصل.

فحص 2026-12-05: فُكت 29 لوحة تضم 51,204 سجل مكوّن و170,779 طرفاً و28,137 شبكة؛ حُلّت معرّفات الشبكات غير الصفرية داخل ملفاتها. قد تكرر الملفات البديلة الأجزاء نفسها. قُرئت 19 وثيقة PDF أحادية الصفحة وصُدرت PNG؛ 18 بلا نص قابل للاستخراج. المصادر لم تتغير. هذا يثبت تحليل وعرض هذه المجموعة فقط، لا دعماً عاماً أو صحة الرسم. الاختبارات العامة مصطنعة.

قد يكون PDF صورة أو ملاحظة إصلاح أو مخططاً؛ boardview ليس تلقائياً مخططاً كهربائياً. يجب مراجعة الطراز ورقم اللوحة ومراجعتها ونوع الوثيقة والمؤلف والمصدر والترخيص وحق التوزيع. لا تستبدل المراجعة المجهولة بطراز قريب. المجموعة المقدمة ضمن `assets/board-library` مع بصمات الملفات دون تغيير وتسميات المجلدات الأصلية. لا يُضمّن عارض EXE خارجي؛ يمكن قراءة المجموعات المحلية الخاصة أيضاً.

## أمثلة الأوامر وAPI

<div dir="ltr">

```bash
python -m pip install ".[boards]"
```

</div>

<div dir="ltr">

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

</div>

<div dir="ltr">

```bash
python -m drone_service board-read "my-boards/board.pcb"
python -m drone_service board-read "my-boards/board.pcb" --query GND
python -m drone_service board-read "my-boards/board.pcb" --geometry
```

</div>

<div dir="ltr">

```python
from drone_service.board_reader import read_board, search_board

board = read_board("my-boards/board.pcb")
print(board["counts"])
matches = search_board(board, "GND", limit=20)
print(matches["counts"], matches["truncated"])
```

</div>

<div dir="ltr">

```bash
python -m drone_service board-render "my-boards/board.pcb" "board-preview.svg" --query GND
```

</div>

<div dir="ltr">

```bash
python -m drone_service board-read "my-boards/board.pdf" --page 1
python -m drone_service board-read "my-boards/board.pdf" --page 1 --query R1
python -m drone_service board-render "my-boards/board.pdf" "preview.png" --page 1 --scale 2
```

</div>

</div>
