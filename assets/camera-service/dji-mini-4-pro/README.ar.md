# ملفات DJI Mini 4 Pro (WA140)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.hi.md) · **العربية**

</div>

<div dir="rtl">

اختر الملف المطلوب أدناه. ملف `.cali` قالب JSON ثابت لمعايرة الكاميرا محفوظ في هذا المجلد. يُنزّل ملف firmware المستقل `.sig` من GitHub Releases، وهو ليس صورة إقلاع E1E.

## التنزيلات

</div>
<div dir="ltr">

| الملف | النوع | البايتات | التنزيل |
| --- | --- | --- | --- |
| `mini4p.cali` | قالب معايرة JSON | 1,038,948 | [تنزيل القالب](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | ملف firmware مستقل | 165,668,256 | [تنزيل firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

</div>
<div dir="rtl">

يتجاوز كل ملف `.sig` حجم 100 MiB، لذلك يُقدّم كمرفق للإصدار `camera-service-firmware-v1` خارج نسخة Git. **لا يتضمنه `git clone` أو خيار GitHub “Code → Download ZIP”.** استخدم رابط تنزيل firmware أعلاه. يحتوي مجلد الطراز على قالب `.cali` والبيانات الوصفية وروابط التنزيل المباشرة.

## هوية الملفات والنطاق

استُخرج firmware دون تغيير من أعضاء `fw` في CArchive داخل EXE المرجعي v3_4، دون تشغيل EXE. وتطابق بايتاته أيضاً نسخة `cali_fw` المرجعية المقابلة. بصمة EXE المصدر SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

تحدد هذه البصمات هوية الملفات المقدمة، ولا تثبت صحة توقيع الشركة المصنعة أو توافق العتاد/firmware. يقدم هذا النشر ملفات مستقلة، وليس مسار وصول تنفيذي أو إصلاح 10016 كاملاً.

يحتفظ قالب Mini 4 Pro بحقل `SERIAL_NUMBER` الأصلي، وليس قالباً عاماً جاهزاً للكتابة مباشرة إلى أي كاميرا.

[بيانات الطراز](manifest.json) · [كل ملفات خدمة الكاميرا](../../../docs/air-camera-files.ar.md)

</div>
