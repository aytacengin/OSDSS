# ملفات DJI Mini 3 Pro (WM162)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.hi.md) · **العربية**

</div>

<div dir="rtl">

اختر الملف المطلوب أدناه. ملف `.cali` قالب JSON ثابت لمعايرة الكاميرا محفوظ في هذا المجلد. يُنزّل ملف firmware المستقل `.sig` من GitHub Releases، وهو ليس صورة إقلاع E1E.

## التنزيلات

</div>
<div dir="ltr">

| الملف | النوع | البايتات | التنزيل |
| --- | --- | --- | --- |
| `mini3p.cali` | قالب معايرة JSON | 1,282,413 | [تنزيل القالب](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | ملف firmware مستقل | 221,913,280 | [تنزيل firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |

</div>
<div dir="rtl">

يتجاوز كل ملف `.sig` حجم 100 MiB، لذلك يُقدّم كمرفق للإصدار `camera-service-firmware-v1` خارج نسخة Git. **لا يتضمنه `git clone` أو خيار GitHub “Code → Download ZIP”.** استخدم رابط تنزيل firmware أعلاه. يحتوي مجلد الطراز على قالب `.cali` والبيانات الوصفية وروابط التنزيل المباشرة.

## هوية الملفات والنطاق

استُخرج firmware دون تغيير من أعضاء `fw` في CArchive داخل EXE المرجعي v3_4، دون تشغيل EXE. وتطابق بايتاته أيضاً نسخة `cali_fw` المرجعية المقابلة. بصمة EXE المصدر SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.

تحدد هذه البصمات هوية الملفات المقدمة، ولا تثبت صحة توقيع الشركة المصنعة أو توافق العتاد/firmware. يقدم هذا النشر ملفات مستقلة، وليس مسار وصول تنفيذي أو إصلاح 10016 كاملاً.

يُحفظ قالب معايرة Mini 3 Pro دون تعديل، وليس قالباً عاماً جاهزاً للكتابة مباشرة إلى أي كاميرا.

[بيانات الطراز](manifest.json) · [كل ملفات خدمة الكاميرا](../../../docs/air-camera-files.ar.md)

</div>
