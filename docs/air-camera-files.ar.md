# مصادر كاميرا Air 2 وAir 2S وتنزيل صور الملفات

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · **العربية**

</div>

<div dir="rtl">

تقدم هذه الصفحة صوراً مرجعية فعلية ومكونات Python للقراءة فقط، مفصولة بحسب الطائرة. ولا تقدم مسار إصلاح تنفيذي كاملاً للخطأ 10016.

## التنزيلات والفروق بين الطرازين

| الطائرة | الرمز | الصورة المرجعية | الحجم بعد فك الضغط | التنزيل |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 بايت | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 بايت | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2s-wm232-cali.zip) |

يحتوي كل ZIP على الصورة الأصلية المذكورة وملف `manifest.json`. بايتات الصورة مطابقة لملف مجموعة المراجع لدى صاحب المشروع، دون تغيير. يسجل [بيان الملفات](../assets/camera-service/manifest.json) الطراز واسم الملف وحجمه وقيم SHA-256 للصورة والأرشيف.

تحتوي صورة Air 2 على بيانات معايرة الكاميرا ومعرّف اللوحة. وتحتوي صورة Air 2S أيضاً على بيانات معايرة الرؤية وToF والترددات الراديوية. إنهما لقطتان مختلفتان لنظام الملفات ولا تصلح إحداهما بديلاً للأخرى. تحتفظ كلتاهما بهوية كاميرا القالب الأصلي؛ وليستا ملفي معايرة عامين لكل كاميرا أو إصدار firmware.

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

تغطي الاختبارات دون جهاز سلامة الصورة والأرشيف وتحليل ردود الرقم التسلسلي عبر اتصالات محاكاة. ولا تثبت نجاح إصلاح على جهاز فعلي. لا يتضمن هذا النقل محمّل إقلاع أو صورة إقلاع أو مسار كتابة أقسام أو تخصيص صور. تبقى حالة `gimbal_errors.clear_after_repair` في ملفات الطرازات `planned`.

راجع [سجلات طرازات 10016](error-10016.ar.md) و[دليل الاختبارات](testing.ar.md).

</div>
