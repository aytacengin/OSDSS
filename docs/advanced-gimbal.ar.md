# المعايرة المتقدمة للجيمبال

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · **العربية**

</div>

تستخدم ملفات الطائرات الـ23 التي يتعرف عليها مرجع Android دليل الوضع نفسه. عندما تطلب الطائرة الوضع الرأسي، يوضح الرسم المتحرك كيفية رفع مقدمتها. يبين الرسم الأيمن الوضع المطلوب تثبيته. يُقدّر التقدم من المراحل التي تبلغ عنها الطائرة. تعرض هذه المعاينة إعادة تشغيل حدث طلب الوضع.

![دليل الوضع للمعايرة المتقدمة](images/calibration/advanced-gimbal-ar.png)

<div dir="rtl">

ينقل `advanced_gimbal_service` مسار المعايرة المشترك في مرجع Android إلى محرك Python قابل للاستدعاء. وهو منفصل عن `gimbal_service.center_gimbal` و**تجريبي، دون أي تحقق على جهاز أو firmware داخل OSDSS**. لا ينفذ إصلاح 10016. تميز [سجلات الطرازات](model-matrix.ar.md) بين التعرف في المصدر والتنفيذ وأدلة الاختبار.

## بيئة الاتصال

يستخدم مرجع Android خدمة relay محلية موجودة على وحدة التحكم عند **`127.0.0.1:40007`**. يشير هذا العنوان إلى الجهاز الذي يشغل العميل، ولا يعني طائرة متصلة بمنفذ COM أو USB مباشر في الحاسوب. تشغيل الأمر على حاسوب عادي لا ينشئ خدمة وحدة التحكم فيه. يجب أن تتوفر بيئة relay المحلية المناسبة مسبقاً؛ لا يثبت OSDSS الخدمة ولا ينشئ إعادة توجيه منافذ بعيدة.

وحدة التحكم وسيط نقل لخدمة الطائرة هنا، ولم يُضف ملف خدمة لوحدة تحكم. يستقبل المحرك إطارات DUML الخام عبر محول مفتوح مسبقاً؛ وتتولى طبقة relay تغليف TCP. لا يدخل هذا المسار وضع المصنع تلقائياً، ولا يعيد الاتصال بعد تغيير الوضع، ولا يرث شروط إصلاح 40021 المنفصل.

## سطر الأوامر

شغّل الأمر فقط داخل بيئة relay الموجودة على وحدة التحكم والمبيّنة أعلاه. لا يقبل هذا الأمر المستقل `--kind` أو `--locator`:

</div>
<div dir="ltr">

```bash
python -m drone_service service advanced-gimbal --profile mini-3-pro --confirm-motion --confirm-controller-relay --timeout 180
```

</div>
<div dir="rtl">

يتوفر مسار المعايرة المتقدمة لرموز الطائرات الـ23 التي يتعرّف عليها تطبيق Android. شغّل مرحّل وحدة التحكم المحلي المصرّح به على `127.0.0.1:40007`، وافتح المعايرة المتقدمة للمثبّت واتبع تعليمات وضعية الطائرة. لا تتضمن قائمة Android طائرة Spark. ما زال التحقق العملي لكل موديل وإصدار برنامج ثابت مطلوبًا.

يؤكد `--confirm-motion` الحركة الفعلية و`--confirm-controller-relay` بيئة relay المحلية المطلوبة. `--timeout` مدة إجمالية موجبة ومحدودة بالثواني، افتراضياً 180. تُرسل الأحداث فوراً كسطور JSON على stderr والنتيجة النهائية كائن JSON واحد على stdout. رمز الخروج 0 للنجاح و3 لفشل العملية و130 للإلغاء. يوقف Ctrl+C المراقبة فقط.

يستخدم relay مكتبة socket القياسية في Python، ولا يحتاج اعتماد pip إضافياً. لم تُنقل سواقات Android USB-host وطبقة الأذونات لـRC-N1. قبل البدء أغلق DJI Fly، وضع الطائرة المرتبطة أفقياً ومستوية وساكنة وأوقف محركاتها واترك مجال حركة الجيمبال خالياً، وفق متطلبات المصدر.

## واجهة Python وتعليمات الوضعية

استخدم رمز الطائرة المحدد بدقة. يؤدي `confirm_motion=False` أو رمز متوقع غير معروف في المصدر إلى `ValueError` قبل أي I/O. يقرأ المحرك هوية الطائرة قبل بدء المعايرة ويطلب تطابقاً تاماً مع `expected_model`؛ هذا ليس مصادقة أو تحققاً من توافق firmware. يجب أن يوفر النقل `read(size)` / `write(frame)` بمهل محدودة، وطريقة عاملة `drain_input()` أو `reset_input_buffer()`، وألا يشترك فيه قارئ آخر بالتزامن.

يستخدم المثال مدير سياق relay. يطلب الاستدعاء حركة فعلية؛ وعلى التطبيق المضيف عرض التعليمات للشخص الذي يمسك الطائرة.

</div>
<div dir="ltr">

```python
from drone_service.advanced_gimbal_service import calibrate_advanced_gimbal
from drone_service.controller_relay import open_controller_relay

def report(event):
    print(event.kind, event.message, event.progress_percent)

with open_controller_relay() as transport:
    result = calibrate_advanced_gimbal(
        transport,
        expected_model="WM162",
        confirm_motion=True,
        on_event=report,
        cancelled=lambda: False,
        timeout=180.0,
    )
print(result.to_dict())
```

</div>
<div dir="rtl">

يتلقى `on_event` كائن `AdvancedGimbalEvent` بحقول `kind` و`message` و`stage` و`state` و`progress_percent`؛ ويمكن أن تكون الثلاثة الأخيرة `None`. تشمل الأحداث `detecting` و`starting` و`running` و`vertical_required` و`keep_still` و`completed`. عند `vertical_required` اعرض تعليمات المصدر لوضع الطائرة رأسياً/إلى أعلى؛ وعند `keep_still` اعرض تعليمات إبقائها ساكنة. تحل هذه الاستدعاءات محل رسائل شاشة Android. طباعة الحدث وحدها لا تحرك الطائرة ولا تتحقق من وضعيتها.

يوقف `cancelled()` وCtrl+C المراقبة فقط. **لا يُرسل أمر Stop إلى الجهاز، والإلغاء ليس تأكيداً لتوقف الجيمبال.** يبقى `device_stop_confirmed=False`؛ وإذا كان أمر البدء ربما أُرسل، يوضح `calibration_may_continue` هذا الاحتمال. وقد ينهي خطأ في callback المراقبة مع استمرار المعايرة.

## النتائج والاختبارات

يتضمن `AdvancedGimbalResult.to_dict()` الحقول `ok` و`status` و`expected_model` و`model_code` و`trigger_sent` و`ack_received` و`ack_code` و`calibration_completed` و`device_stop_confirmed` و`calibration_may_continue` و`progress_percent` و`stage` و`state` و`message` و`elapsed_seconds`، إضافة إلى حقول أدلة الهوية/الحالة الخام. راجع بيانات التعريف وأخفها قبل نشر النتائج علناً.

يتطلب النجاح حالة عمل جديدة تليها حالة اكتمال. حزمة الخمول/الاكتمال وحدها أو الحركة أو طلب الوضع الرأسي ليست كافية. المهلة الإجمالية الافتراضية 180 ثانية، ولا تمددها حالات الانتظار بلا نهاية. تشمل النتائج الأخرى `cancelled` و`model_mismatch` و`identity_timeout` و`start_timeout` و`link_lost` و`movement_timeout` و`timeout` و`device_failed` و`transport_error` و`callback_error`.

تفحص الاختبارات دون جهاز الإطارات المصطنعة والتعليمات والاكتمال والإلغاء والأخطاء، ولا تثبت نجاح معايرة طائرة فعلية. رسائل CLI وcallback حالياً بالإنجليزية، وهذا الدليل متاح بخمس لغات.

## هوية المصدر وحدود الطرازات

APK المقدم مطابق لـ`android/digitech-gimbal/inceleme/original.apk`: الحزمة `com.openfcc.advcali121v3`، الإصدار `1.21.4`، 25,060 بايت، SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`. بيان المصدر الحالي `com.digitech.gimbal`، الإصدار `1.25.3`؛ إنه إصدار مختلف، وليس إثبات بناء APK نفسه بصورة قابلة للتكرار. ينقل محرك Python المسار المراجع دون تضمين واجهة Android أو APK.

تحتوي APK DEX وJava المحفوظة وsmali الحالية على 23 سجل تعرف مسمى ومسار مشترك. تغير فروع الطراز الاسم المعروض أساساً؛ ويمكن للمصدر الأصلي المتابعة مع جهاز مجهول يستجيب. يتطلب OSDSS رمزاً متوقعاً صريحاً معروفاً. السجلات الـ23 ليست قائمة توافق مثبت على الأجهزة، والغياب عن المصدر لا يثبت عدم التوافق.

يستبعد تنفيذ سطح المكتب المنفصل عشرة رموز طائرات منها Air 2 وAir 2S وMini 3 Pro، ويختار JointCoarse لستة رموز Mavic 3 مسجلة وDevMode لبقية الرموز الأساسية المفعلة. لا تحدد تلك القرارات دعم مسار Android relay. تقارير المصدر عن نجاح WM265E في 2026-09-03 وفشل WA151 في 2026-09-04 مشاهدات تاريخية دون firmware دقيق وسجلات خام مراجعة، وليست تحققاً في OSDSS.

يبقى اختلاف Mini 4K بين `WA1617` وAndroid `WM1617` دون حل أو اسم بديل تلقائي. يتعرف Android على Mini 3 Pro `WM162` رغم استبعاده سطح المكتب. Lito 1 `WA152` سجل من Android وحده. تبقى مواقع المصدر وبصماته ونتائج الطرق في `advanced_calibration_review` داخل [كتالوج المراجع](../src/drone_service/reference_catalog.json).

</div>
