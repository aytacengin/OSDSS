# فهرس البرامج الثابتة للمعايرة

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · **العربية**

</div>

تقبل أداة تثبيت البرنامج الثابت حزمة محلية كاملة أو ملفًا من فهرس الطراز. قبل النقل تفحص الطراز والإصدار ومستوى ARB المسجّلة في الحزمة المحلية. يستخدم Mini 2 SE وMini 3 بروتوكول التحديث القديم لعائلة Mini، ولطراز Mavic 3 Classic ملف تعريف مستقل. اختُبرت المسارات الثلاثة المُضافة على أجهزة محاكاة. لم يُختبر التثبيت على الطائرات الثلاث الفعلية في هذا الإصدار.

تظهر الحزم المحلية وحزم الفهرس في قائمة البرامج الثابتة. لبدء التثبيت على الطائرة المتصلة، اضغط زر التثبيت بجانب الحزمة. تعرض النافذة نسبة التقدم، ويمكن إغلاقها بالضغط على «تم» بعد اكتمال التثبيت.

<div dir="rtl">

الفهرس الأولي فارغ: لم تُضف برامج ثابتة للمعايرة هنا بعد. تُفصل سجلات كل ملف تعريف طائرة، وتُرتب حسب مستوى ARB الرقمي ثم الترتيب الطبيعي للإصدارات.

يصرّح مسؤول الصيانة بالطراز وARB؛ لا يقرأ البرنامج ARB من الجهاز ولا يستنتجه من أسماء الملفات. يتحقق SHA-256 والحجم الدقيق من هوية الملف، لا من توقيع المصنّع أو توافق العتاد.

يستخدم الفهرس الرئيسي `schema_version: 1` ومصفوفة `firmware`. يتضمن كل سجل:

<div dir="ltr">

```json
{"schema_version": 1, "firmware": []}
```

</div>

- `id`, `profile_id`, `model_code`: سجل فريد وملف تعريف/رمز طائرة دقيق
- `arb`: تصريح ARB بعدد صحيح غير سالب
- `version`, `filename`: الإصدار واسم الملف دون تغيير
- `size_bytes`, `sha256`: عدد البايتات وSHA-256
- `download_url`: عنوان تنزيل المشروع
- `purpose`: دائماً `gimbal_calibration`
- `model_arb_basis`, `vendor_signature_verified`: دائماً `user_declared` و`false`
- `compatibility_source`: وصف اختياري لمصدر التصريح

من المجلد الرئيسي للمستودع، سجّل ملفاً موجوداً باستخدام ملف التعريف ومستوى ARB والإصدار الفعليين:

<div dir="ltr">

```bash
python tools/register_calibration_firmware.py --file FILE --profile PROFILE --arb LEVEL --version VERSION
```

</div>

تُنسخ الملفات الأصغر من 100 MiB دون تغيير إلى `PROFILE/arb-N/VERSION/FILENAME`. تتطلب الملفات بحجم 100 MiB أو أكثر `--download-url EXISTING_RELEASE_URL` ولا تُنسخ إلى Git. لا يرفع التسجيل الملف ولا ينفذه. يقتصر التنزيل على ملفات المشروع الخام/مرفقات إصداراته مع فحص الحجم الدقيق وSHA-256.

فهرس البرامج الثابتة للمعايرة فارغ مبدئياً، فلا توجد حزم للتنزيل أو الكتابة بعد. يحدث تحديث الفهرس والتنزيل بإجراء صريح من المستخدم. يتحقق التنزيل من الحجم الدقيق وSHA-256؛ وتتطلب الكتابة أيضاً اختيار الجهاز صراحةً وتأكيد تطابق الطراز وARB. لا يُقرأ ARB تلقائياً.

قبل النقل يقرأ محرك التشغيل طراز الطائرة الفعلي ويتحقق منه. اكتمال النقل وحده ليس نجاحاً: تبقى أدلة النقل والتثبيت والتحقق من الإصدار منفصلة. في `--demo` يعرض Firmware بيانات العمليات المحلية بدلاً من هذه اللوحة، دون إجراء على الشبكة أو الجهاز.

[catalog.json](catalog.json) · [دليل الواجهة](../../examples/reference-ui/README.ar.md)

</div>
