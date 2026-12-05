# مرجع المعايرة المتقدمة للجيمبال

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · **العربية**

</div>

<div dir="rtl">

وحدة `advanced_gimbal_calibration` مستقلة عن `gimbal_calibration` العادية. لم تُنقل المعايرة الفعلية إلى OSDSS بعد. [جدول الطرازات](model-matrix.ar.md).

يستخدم `runWorker` في `MainActivity.smali` الحالي وعرض Java الأصلي مساراً مشتركاً. يغيّر فرع الطراز الاسم المعروض؛ ويمكن لجهاز مجهول مستجيب متابعة المسار. لا قائمة سماح خاصة بتوافق الطرازات. سجلات التعرف الـ23 ليست 23 تطبيقاً ناجحاً على العتاد، والغياب لا يثبت عدم التوافق.

يمنع سطح المكتب 10 رموز عبر `_ADVANCED_DEVTOOL_UNSUPPORTED` ويُفحص قبل البدء، ومنها Air 2 وAir 2S وMini 3 Pro التي يتعرف عليها Android. تختار ستة رموز Mavic 3 المسجلة Joint Coarse، والبقية المفعلة DevMode؛ العلم الجماعي ليس دليلاً على النجاح. يذكر المصدر نجاح إصلاح حي لـWM265E في 2026-09-03 وفشل WA151 في 2026-09-04 لعدم تمركز yaw؛ لا تتضمن البيانات إصدار firmware الدقيق أو سجلاً خاماً مراجعاً.

APK المقدم مطابق لـ`android/digitech-gimbal/inceleme/original.apk`: الحزمة `com.openfcc.advcali121v3`، الإصدار `1.21.4`، الحجم 25,060 بايت، SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`. بيان المصدر الحالي `com.digitech.gimbal`، `1.25.3`؛ ليس إثبات إعادة بناء APK. فُحصت الأزواج الـ23 في DEX وJava المحفوظ وsmali الحالي دون اختبار جهاز.

`calibrate` مسار واحد يتضمن التحضير وتغيير الوضعية؛ الطراز/firmware والوضع المطلوب غير محسومين. `observe_progress` رسائل داخل المسار، لا استعلام مستقل مثبت. `cancel` طلب STOP بالتطبيق ولا يثبت إيقاف الجهاز. الوضع الرأسي مرحلة لا قدرة إضافية. شروط وضع المصنع لإصلاح 40021 Gimbal IMU المنفصل لا تُورث هنا.

يبقى اختلاف Mini 4K بين `WA1617` و`WM1617` دون دمج تلقائي. Mini 3 Pro معطل سطح المكتب ومعروف في مسار Android المشترك؛ Lito 1 `WA152` سجل Android فقط. تُراجع الأصول والاعتماديات وحقوق التوزيع قبل النقل، ولا تُنشر APK أو الأوامر الخام. مواضع المصدر وبصماته في `advanced_calibration_review` ضمن [الكتالوج](../src/drone_service/reference_catalog.json).

</div>
