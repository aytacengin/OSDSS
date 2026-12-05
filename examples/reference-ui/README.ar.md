# الواجهة المرجعية والخدمات التجريبية

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · **العربية**

</div>

<div dir="rtl">

تضم واجهة Python/PySide6 **12 لغة للواجهة وأربعة ملفات تعريف للطائرات و11 مجموعة وحدات**. تقرأ بيانات التعريف المحلية وتفتح الآن محرك الخدمات العادية الموجود. لم تُنفذ جميع عمليات الوحدات بعد.


نسخة اختبار Windows x64: [v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1). تتضمن نسخة alpha الخدمات المنفذة؛ يحتاج التطبيق الكامل بوحداته الإحدى عشرة إلى محركات ودمج إضافيين.

نزّل [ملف Windows x64 ZIP](https://github.com/aytacengin/OSDSS/releases/download/v0.1.0-alpha.1/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip) وفك المجلد كاملاً ثم افتح `OSDSS-Service-Test.exe`. أبقِ `_internal` وكل الملفات المرافقة معاً. تتضمن الحزمة ملفات DLL و`LICENSES/` و`application-source.zip` و`build-manifest.json`؛ ويتوفر `SHA256SUMS.txt` بجانب ZIP الإصدار. تبقى برامج تشغيل الأجهزة لنظام التشغيل منفصلة.

![الواجهة المرجعية بالرمادي والفيروزي](preview-ar.png)

يمكن للوحة الخدمة قراءة طراز الطائرة والرقم التسلسلي لكاميرا Air 2/Air 2S، وقراءة/عدّ/عرض/نسخ معلمات WM231/WM232/WM162/WA140 احتياطياً وكتابة المعلمات الرقمية المدعومة، وتوسيط جيمبال WM162. هذه العمليات تجريبية؛ لا يوجد في OSDSS طراز/برامج ثابتة موثّق باختبار عتاد فعلي.

يمكن استدعاء المعايرة التقليدية التجريبية Joint/Linear للطرازات WM231 وWM232 وWM162 وWA140 بعد تأكيد الحركة. تفيد النتيجة النهائية باكتمال المراقبة، لا بمعايرة موثّقة؛ لا يتوفر دليل حالة نهائية يؤكد نجاح المعايرة.

تعرض لوحة Firmware المدمجة الحزم حسب الطائرة ومستوى ARB المحددين، مع عمليتي التنزيل والكتابة. يشمل محرك النقل العادي أربعة ملفات تجربة (WM231/WM232/WM162/WA140)، ويعرض نتائج النقل والتثبيت والتحقق من الإصدار بشكل منفصل. لا تثبت الاختبارات دون اتصال توافق العتاد.

لا يحدث اتصال بالعتاد عند بدء التشغيل. افتح عناصر الخدمة، واختر serial أو LibUSB، وابحث عن الأجهزة ثم اختر نقطة الاتصال صراحةً. تتطلب كتابة المعلمات القيمة الحالية وتأكيد الكتابة؛ ويتطلب توسيط الجيمبال تأكيد الحركة. تستخدم كل عملية موزع CLI الموجود وتغلق اتصالها. تحتفظ السجلات التقنية بلغتها المصدرية.

تفتح وحدة اللوحات مكوّن PCB المحلي القابل للنقر. عناصره بالإنجليزية/التركية؛ تستخدم لغات الواجهة الأخرى عناصر PCB الإنجليزية. يعمل أيضاً اختيار الطراز/اللغة/الوحدة وعرض التفاصيل وسجل الجلسة.

استنسخ المستودع أو نزّله وشغّل من مجلده الرئيسي؛ المثال غير مضمن في حزمة Python wheel:

<div dir="ltr">

```bash
python -m pip install ".[board-ui,transport]"
python examples/reference-ui/main.py --language ar
```

</div>

اللغة الافتراضية `tr`. أضف `--demo` لتعطيل عمليات خدمة الجهاز واستخدام جلسة المثال. تدعم النافذة وخيار `--language`: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`.

احفظ المعاينة بعناصر Qt والشيفرة نفسها. قد تسبب الخطوط ونظام التشغيل وDPI فروقاً بسيطة:

<div dir="ltr">

```bash
python examples/reference-ui/main.py --screenshot reference-ui-ar.png --language ar
```

</div>

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

فهرس البرامج الثابتة للمعايرة فارغ مبدئياً، فلا توجد حزم للتنزيل أو الكتابة بعد. يحدث تحديث الفهرس والتنزيل بإجراء صريح من المستخدم. يتحقق التنزيل من الحجم الدقيق وSHA-256؛ وتتطلب الكتابة أيضاً اختيار الجهاز صراحةً وتأكيد تطابق الطراز وARB. لا يُقرأ ARB تلقائياً. [فهرس البرامج الثابتة للمعايرة](../../assets/gimbal-calibration-firmware/README.ar.md).

قبل النقل يقرأ محرك التشغيل طراز الطائرة الفعلي ويتحقق منه. اكتمال النقل وحده ليس نجاحاً: تبقى أدلة النقل والتثبيت والتحقق من الإصدار منفصلة. في `--demo` يعرض Firmware بيانات العمليات المحلية بدلاً من هذه اللوحة، دون إجراء على الشبكة أو الجهاز.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)


ابنِ حزمة اختبار Windows x64 نفسها من المجلد الرئيسي للمستودع باستخدام Python 3.11:

<div dir="ltr">

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

</div>

الناتج: `.test-output/windows-release/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip`. يجهّز `--prepare-only` البيانات الوصفية/التراخيص فقط، ولا ينتج EXE.

</div>
