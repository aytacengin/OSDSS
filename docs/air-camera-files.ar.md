# ملفات خدمة الكاميرا بحسب الطراز

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · **العربية**

</div>

<div dir="rtl">

تقدم هذه الصفحة ملفات مرجعية فعلية في أربعة مجلدات للطائرات، ومكونات Python للقراءة فقط لـAir 2/Air 2S. تُفصل الأنواع بين صور نظام ملفات معايرة Air ومرجع Air E1E للإقلاع/الاستعادة وقوالب معايرة Mini بصيغة JSON. لا تقدم هذه الملفات إصلاح 10016 تنفيذياً كاملاً.

## التنزيلات والفروق بين الطرازين

| الطائرة | الرمز | الصورة المرجعية | الحجم بعد فك الضغط | التنزيل |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 بايت | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 بايت | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |

يحتوي كل ZIP على الصورة الأصلية المذكورة و`manifest.json`. بايتات الصورة مطابقة لمجموعة المراجع لدى صاحب المشروع. يسجل [بيان الملفات](../assets/camera-service/manifest.json) بيانات الطراز/الملف وبصماته، ولكل مجلد جهاز أيضاً ملف `manifest.json` خاص به.

تحتوي صورة Air 2 على بيانات معايرة الكاميرا ومعرّف اللوحة. وتحتوي صورة Air 2S أيضاً على بيانات معايرة الرؤية وToF والترددات الراديوية. إنهما لقطتان مختلفتان لنظام الملفات ولا تصلح إحداهما بديلاً للأخرى. تحتفظ كلتاهما بهوية كاميرا القالب الأصلي؛ وليستا ملفي معايرة عامين لكل كاميرا أو إصدار firmware.

## مجلدات الأجهزة وملف E1E المرجعي

توجد أربعة مجلدات بأسماء الأجهزة تحت `assets/camera-service`: `dji-air-2/` و`dji-air-2s/` و`dji-mini-3-pro/` و`dji-mini-4-pro/`؛ ويحتوي كل منها ملفات مرجعية فعلية. لم تتغير أسماء ZIP ولا محتويات `factory.img` / `cali.img`؛ أضيف مجلد الجهاز إلى مسارات تنزيل Air.

يحتوي كل مجلد Air أيضاً على ملف E1E نفسه `e1e-bootarea.img.pro.enc` بحجم **163,840 بايت**، من موارد الإقلاع/الاستعادة المؤقتة لخدمة الكاميرا في المشروع المرجعي. إنه ملف مرجعي مستقل متعلق بالإقلاع، وليس صورة نظام ملفات المعايرة لأي من الطرازين.

</div>
<div dir="ltr">

| الطائرة | المجلد | التنزيل |
| --- | --- | --- |
| DJI Air 2 / `WM231` | `dji-air-2/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |
| DJI Air 2S / `WM232` | `dji-air-2s/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

</div>
<div dir="rtl">

بصمة SHA-256 للنسختين هي `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`. تطابق البايتات مع المصدر يثبت هوية الملف فقط، ولا يثبت أنه ملف المصنع الأصلي أو توافق firmware أو نجاح اختبار فعلي. إتاحة الملف لا تنفذ محول bootloader أو كتابة الأقسام أو إصلاح 10016 التلقائي. دوال قراءة الصور أدناه مخصصة لـ`factory.img` / `cali.img`، ولا تحلل ملف E1E أو تشغله.

## قوالب معايرة Mini بصيغة JSON

يحتوي `mini3p.cali` و`mini4p.cali` على جداول JSON ثابتة لمعايرة الكاميرا. فُحص ربط الطرازات مقابل ثوابت `MINI_CALI_PROFILES` / `cali_hazirlama` في المصدر المرجعي. إنهما قالبان لطرازين مختلفين، وليسا ملفات Air E1E أو صور إقلاع. ترد تنزيلات firmware المستقلة بصيغة `.sig` أدناه. نشر القوالب لا ينفذ الكتابة إلى الجهاز أو إصلاحاً تلقائياً ولا يثبت توافق العتاد لطراز/firmware. يُحفظ قالب Mini 3 Pro دون تعديل ويحتفظ قالب Mini 4 Pro بحقل `SERIAL_NUMBER` الأصلي؛ وليس أي منهما ملفاً عاماً جاهزاً للكتابة مباشرة إلى أي كاميرا.

</div>
<div dir="ltr">

| الطائرة | الرمز | الملف | البايتات | التنزيل |
| --- | --- | --- | --- | --- |
| DJI Mini 3 Pro | `WM162` | `mini3p.cali` | 1,282,413 | [Mini 3 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| DJI Mini 4 Pro | `WA140` | `mini4p.cali` | 1,038,948 | [Mini 4 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |

</div>
<div dir="rtl">

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.

## ملفات firmware مستقلة لطرازات Mini

ملفات `.sig` التالية لم تتغير، وهي تنزيلات firmware مستقلة للطرازات المحددة. تختلف عن قوالب Mini JSON `.cali` وعن مرجع Air E1E. يوفر كل مجلد طراز بيانات وصفية وروابط، أما ملفات firmware الثنائية نفسها فتتوفر كمرفقات GitHub Release.

</div>
<div dir="ltr">

| الملف | الطائرة / الرمز | البايتات | التنزيل |
| --- | --- | --- | --- |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | DJI Mini 3 Pro / `WM162` | 221,913,280 | [تنزيل firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | DJI Mini 4 Pro / `WA140` | 165,668,256 | [تنزيل firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

</div>
<div dir="rtl">

يتجاوز كل ملف `.sig` حجم 100 MiB، لذلك يُقدّم كمرفق للإصدار `camera-service-firmware-v1` خارج نسخة Git. **لا يتضمنه `git clone` أو خيار GitHub “Code → Download ZIP”.** استخدم رابط تنزيل firmware أعلاه. يحتوي كل مجلد طراز على قالب `.cali` الخاص به والبيانات الوصفية وروابط التنزيل المباشرة.

SHA-256:

- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

استُخرج firmware دون تغيير من أعضاء `fw` في CArchive داخل EXE المرجعي v3_4، دون تشغيل EXE. وتطابق بايتاته أيضاً نسخة `cali_fw` المرجعية المقابلة. بصمة EXE المصدر SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

تحدد هذه البصمات هوية الملفات المقدمة، ولا تثبت صحة توقيع الشركة المصنعة أو توافق العتاد/firmware. يقدم هذا النشر ملفات مستقلة، وليس مسار وصول تنفيذي أو إصلاح 10016 كاملاً.

[DJI Mini 3 Pro (WM162)](../assets/camera-service/dji-mini-3-pro/README.ar.md) · [DJI Mini 4 Pro (WA140)](../assets/camera-service/dji-mini-4-pro/README.ar.md)

## المصدر المخصص للقراءة فقط

يتضمن [مصدر Python](../src/drone_service/camera_service/__init__.py) وحدتي `air2` و`air2s` منفصلتين ومنقولتين من المشروع المرجعي. توفر كل وحدة:

- `MODEL_CODE` و`IMAGE_NAME` للطراز الخاص بها.
- `packaged_camera_serial(path)` لفحص هوية الكاميرا المحفوظة في صورة محلية.
- `read_camera_serial(transport, timeout=6.0)` للاستعلام عن هوية الكاميرا عبر اتصال قائم.

بعد تثبيت المكتبة وفك أرشيفات الصور محلياً، يقرأ المثال التالي الملفات فقط:

</div>
<div dir="ltr">

```python
from pathlib import Path
from drone_service.camera_service import air2, air2s

print(air2.MODEL_CODE, air2.IMAGE_NAME)
print(air2.packaged_camera_serial(Path("factory.img")))
print(air2s.MODEL_CODE, air2s.IMAGE_NAME)
print(air2s.packaged_camera_serial(Path("cali.img")))
```

</div>
<div dir="rtl">

الهوية المعادة بيانات وصفية للصورة وليست دليلاً على التوافق. لا تعدل هذه الدوال الصورة.

يتطلب استعلام الجهاز اتصالاً مفتوحاً مسبقاً يوفر `read(size)` و`write(bytes)` و`reset_input_buffer()` اختيارياً. يجب على التطبيق المستدعي اختيار الطائرة الفعلية والتحقق منها؛ لا يفتح هذا المكوّن برنامج تشغيل ولا يختار جهازاً. تنطبق المهلة على كل محاولة، بحد أقصى ثلاث محاولات. بادئة الهوية ليست آلية مصادقة.

## النطاق والتحقق

تغطي الاختبارات دون جهاز سلامة الصورة والأرشيف وتحليل ردود الرقم التسلسلي عبر اتصالات محاكاة. ولا تثبت نجاح إصلاح على جهاز فعلي. أُدرج ملف E1E المرجعي المتعلق بالإقلاع كما هو موضح أعلاه. لم يُنفذ برنامج تشغيل bootloader أو مسار كتابة الأقسام أو تخصيص الصور. تبقى حالة `gimbal_errors.clear_after_repair` في ملفات الطرازات `planned`.

راجع [سجلات طرازات 10016](error-10016.ar.md) و[دليل الاختبارات](testing.ar.md).

</div>
