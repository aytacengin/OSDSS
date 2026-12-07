# فهرس البرامج الثابتة للمعايرة

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · **العربية**

</div>

تقبل أداة تثبيت البرنامج الثابت حزمة محلية كاملة أو ملفًا من فهرس الطراز. قبل النقل تفحص الطراز والإصدار ومستوى ARB المسجّلة في الحزمة المحلية. يستخدم Mini 2 SE وMini 3 بروتوكول التحديث القديم لعائلة Mini، ولطراز Mavic 3 Classic ملف تعريف مستقل. اختُبرت المسارات الثلاثة المُضافة على أجهزة محاكاة. لم يُختبر التثبيت على الطائرات الثلاث الفعلية في هذا الإصدار.

تظهر الحزم المحلية وحزم الفهرس في قائمة البرامج الثابتة. لبدء التثبيت على الطائرة المتصلة، اضغط زر التثبيت بجانب الحزمة. تعرض النافذة نسبة التقدم، ويمكن إغلاقها بالضغط على «تم» بعد اكتمال التثبيت.

<div dir="rtl">

عند فتح صفحة البرامج الثابتة أو الضغط على تحديث، يقرأ التطبيق مجلد الطراز المتصل في Google Drive. تُرتّب الملفات حسب القيمة الرقمية لمستوى ARB ثم الإصدار. ينزّل زر التثبيت الحزمة المحددة ويفحص قيمة SHA-256 والطراز والإصدار ومستوى ARB المسجلة داخلها، ثم يبدأ التحديث على الجهاز المدعوم. تظهر نسبة التقدم أثناء التنزيل والنقل والتثبيت.

أنشئ مجلدًا مستقلًا لكل طراز داخل مجلد Drive المشترك، واستخدم الاسم الكامل للطراز أو رمزه. مثلًا، ضع حزم Mini 3 في `Mini3` وحزم Mini 3 Pro في `Mini 3 Pro`. استخدم رمز الطراز إذا اشترك ملفا تعريف في الاسم التجاري نفسه. ارفع الحزم الكاملة في مجلد كل طراز. تظهر الملفات المضافة والمستبدلة وتختفي المحذوفة عند تحديث القائمة.

يميّز عمود الفئة ومرشّحها بين حزم معايرة الجيمبال والبرامج الثابتة القياسية. يكفي وجود `Calibration` في اسم حزمة المعايرة. يقرأ الفهرس الطراز والإصدار ومستوى ARB الرقمي لذلك الإصدار من ترويسة الحزمة. يمكن رفع الملفات من دون إضافة ARB إلى اسمها. إذا تعذرت قراءة المستوى يظهر «غير معروف»، ويبقى الملف متاحًا للتنزيل.

## بناء التطبيق باستخدام فهرسك الخاص

فعّل Google Drive API v3 في مشروعك على Google Cloud، وأنشئ مفتاحك الخاص وقيّده بهذه الواجهة. أتح مجلد الفهرس وملفاته للقراءة العامة. فعّل امتدادات PHP التالية: cURL وSimpleXML وzlib على الخادم وارفع `server/firmware/firmware-drive.php` إلى `public_html/api/`. خزّن مفتاحك على الخادم في متغير البيئة `OSDSS_DRIVE_API_KEY` أو داخل ملف `~/osdss-drive-key.txt` خارج جذر الويب بصلاحيات `0600`. في ملف PHP اضبط `DRIVE_ROOT` على معرّف مجلدك و`MEDIA_ENDPOINT` على عنوان خدمتك عبر HTTPS. قبل البناء اضبط `DRIVE_SERVICE` في `src/drone_service/calibration_firmware.py` على العنوان نفسه. لا تضع المفتاح في Git أو في الملف التنفيذي.

## تسجيل حزمة في الفهرس الثابت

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

قبل النقل يقرأ محرك التشغيل طراز الطائرة الفعلي ويتحقق منه. اكتمال النقل وحده ليس نجاحاً: تبقى أدلة النقل والتثبيت والتحقق من الإصدار منفصلة. في `--demo` يعرض Firmware بيانات العمليات المحلية بدلاً من هذه اللوحة، دون إجراء على الشبكة أو الجهاز.

[catalog.json](catalog.json) · [دليل الواجهة](../../examples/reference-ui/README.ar.md)

</div>
