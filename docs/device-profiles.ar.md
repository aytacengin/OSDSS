# ملفات الأجهزة

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.hi.md) · **العربية**

</div>

<div dir="rtl">

لكل طراز JSON في `src/drone_service/profiles/`. استخدم هوية دقيقة مثل `mini-3-pro` دون تخمين بالأسماء المتشابهة. حقول المخطط 2 هي `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints`, `modules`. كل وحدة وعملية إلزامية؛ تُقبل الطائرات فقط، وتحتاج ملفات المخطط 1 الخارجية نقلاً صريحاً.

`planned` عملية مرشحة، و`experimental` تطوير بحدود موثقة، و`verified` دليل مراجع لإصدارات firmware محددة، و`unsupported` عدم إتاحة مع السبب. يرفض المحمّل العمليات المفقودة أو المجهولة ومفاتيح JSON المكررة والمخطط الخاطئ. يلزم الإصدار والدليل للتحقق، لكن صحة الدليل تحتاج مراجعة. قائمة الإصدارات الفارغة ليست كل الإصدارات، ولا يُقبل التحقق الشامل بالنجمة.

يحفظ [فهرس 59 رمزاً](model-matrix.ar.md) الرموز القديمة والبديلة دون أجهزة تحكم، وتبقى الرموز المتعارضة منفصلة. لإضافة طراز انسخ البنية واختر ID فريداً واستبدل كل بيانات الطراز ووثّق الأصل؛ ابدأ بـ`planned` أو `unsupported` مبررة. لا ترث تحقق طراز آخر. شغّل `python -m drone_service check-profiles` والاختبارات وأرفق الملف واختباراته بالـPR.

لا يحتوي المخطط نقاط USB أو أوامر مخمّنة. تحتاج المطابقات المستقبلية الوضع والـfirmware والهوية ودليل إعادة الاتصال. اسم المجلد لا يثبت مراجعة اللوحة، وتحتاج البطارية ملف بطارية/متحكم مستقل.

في `reference.state` تعني `declared` تصريح المصدر، و`excluded` الاستبعاد من طريقته، و`unmapped` غياب مطابقة دقيقة، لا حالة التنفيذ. تربط `source_ids` كتالوج المرجع. في المعايرة المتقدمة `calibrate` يصف الحقل طريق سطح المكتب الأساسي فقط؛ Android مسجل منفصلاً في `advanced_calibration_review`. استبعاد سطح المكتب لا يستبعد Android، والمسار المشترك لا يثبت النجاح.

قيم `required_mode`: `unknown`, `normal`, `factory`, `bootloader`, `any`؛ المجهول لا يبيح الافتراض. `transport_hints` تفضيل في المصدر فقط. لا توجد حزم أوامر أو استيرادات تنفيذية. افحص باستخدام `python -m drone_service` مع `matrix device_modes` أو `matrix advanced_gimbal_calibration` أو `references`.

## أمثلة الأوامر وAPI

<div dir="ltr">

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending.",
  "required_mode": "unknown",
  "reference": {
    "state": "unmapped",
    "source_ids": [],
    "notes": "No exact model-specific reference mapping established."
  }
}
```

</div>

</div>
