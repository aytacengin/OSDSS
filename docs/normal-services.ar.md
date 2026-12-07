# خدمات الجهاز العادية

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.hi.md) · **العربية**

</div>

![تقدم المعايرة الكلاسيكية](images/calibration/gimbal-classic-ar.png)

قرأ OSDSS الرقم التسلسلي وإصدار البرنامج الثابت عبر منفذ COM على طائرة DJI Spark ‏(WM100A) بالإصدار `01.00.1000`. أكد الجيمبال اكتمال معايرة المحور بعد 13 ثانية ومعايرة هول الخطية بعد 27 ثانية. تعرض النافذة الخطوة الحالية والوقت المنقضي وعدد الردود.

<div dir="rtl">

تحتوي المكتبة الآن على برامج اتصال فعلية لـserial/COM وLibUSB، وقراءة الطراز، وعمليات المعلمات بحسب الفهرس، وتنفيذ محدد النطاق لتوسيط الجيمبال. هذه مسارات برمجية قابلة للاستدعاء؛ ولا تثبت الاختبارات دون جهاز توافق العتاد لطراز/firmware معين. لا توفر هذه الخدمات العادية إصلاح 10016 الكامل. يوضَّح مسار relay المتقدم المنفصل أدناه.

## التثبيت واختيار الجهاز

</div>
<div dir="ltr">

```bash
python -m pip install -e ".[transport]"
python -m drone_service service devices --kind serial
python -m drone_service service devices --kind libusb
```

</div>
<div dir="rtl">

تثبت الإضافة `transport` الحزم `pyserial` و`pyusb` و`libusb-package`. يتبع اختيار الواجهة الأصلية أولاً ترتيب PyUSB النظامي: `libusb1` ثم `openusb` ثم `libusb0`. إن لم تُحمّل أي منها تُجرّب `libusb_package.get_libusb1_backend()`. وإذا لم يوفر المساران واجهة عاملة يبلغ `USBBackendUnavailable` غياب الدعم الأصلي. تثبيت حزمة لا تحتوي مكتبة أصلية قابلة للاستخدام غير كافٍ. لا تُستبدل الواجهة المختارة لمجرد فشل فتح الجهاز لاحقاً.

يوفر ذلك مكتبة أصلية في فضاء المستخدم عندما تتاح، ولا يثبت برنامج تشغيل USB للنظام أو يغير ربطه أو الأذونات. تكتشف الواجهات النهايات وتفتح المحدد المختار صراحة فقط؛ وسرد النهايات لا يفتح جلسة خدمة. تُحفظ الواجهة المقدمة صراحة، ولا يؤدي حقن `usb_core` للاختبار إلى اكتشاف تلقائي للواجهة الأصلية.

استبدل `COM3` أدناه بالمحدد الدقيق الذي يظهر في الاكتشاف، واختر ملف الطائرة الفعلية. في أوامر serial/LibUSB العادية أدناه، تحتاج كل عملية عدا `devices` إلى `--kind` و`--locator` و`--profile`؛ يقرأ التنفيذ الطراز ويرفض عدم التطابق قبل العملية المطلوبة. فحص الطراز ليس مصادقة ولا دليلاً على توافق firmware. القيمة الافتراضية لـ`--timeout` ثانيتان، ولـ`--baudrate` في الاتصال التسلسلي 115200. تبقى مساعدة CLI وأخطاؤها بالإنجليزية.

## قراءة المعلومات وحفظ نسخة محلية

</div>
<div dir="ltr">

```bash
python -m drone_service service info --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service camera-serial --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-count --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-read 0 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-list --limit 100 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-backup parameters.json --limit 100 --kind serial --locator COM3 --profile mavic-air-2
```

</div>
<div dir="rtl">

تستعلم هذه الأمثلة من الجهاز؛ كما يكتب `parameters-backup` ملف JSON محلياً ويرفض استبدال ملف موجود. الفهرس `0` مثال قراءة فقط وليس إعداداً موصى به. يحدد `--limit` عدد المعلمات المقروءة، والقيمة الافتراضية 100. تشمل استعلامات هوية الكاميرا حالياً Air 2 (`WM231`، الملف `mavic-air-2`) وAir 2S (`WM232`، الملف `air-2s`). راجع [المصدر والصور المرجعية الفعلية](air-camera-files.ar.md).

## كتابة معلمة رقمية واحدة

السطر التالي يوضح الصيغة بعناصر نائبة بدلاً من إعداد محدد للجهاز:

</div>
<div dir="ltr">

```text
python -m drone_service service parameters-write INDEX VALUE --expected CURRENT --confirm-write --kind serial --locator COM3 --profile mavic-air-2
```

</div>
<div dir="rtl">

استبدل `INDEX` و`VALUE` و`CURRENT` وفق التعريف والقيمة الحالية المقروءين من الجهاز الفعلي. يتحقق العميل من القيمة الحالية المتوقعة والنوع المعروف والحدود التي يبلغها الجهاز وإقرار الكتابة وإعادة القراءة. تدعم الكتابة الأعداد الصحيحة الموقعة وغير الموقعة من 8/16/32 بت وfloat32. لا تدعم كتابة أعداد 64 بت أو double أو النصوص أو البيانات الثنائية الحرة، ولا الاستعادة الجماعية. تُتاح عمليات المعلمات في CLI للملفات المعلنة `WM231` و`WM232` و`WM162` و`WA140` فقط؛ وتُرفض الملفات الأخرى قبل اكتشاف الجهاز. بروتوكول المعلمات تجريبي؛ لم يُوثق أي اقتران دقيق لطراز/firmware باختبار عتاد.

## توسيط الجيمبال

يحرك `gimbal-center` الجيمبال ويتطلب `--confirm-motion`. يقتصر CLI على `mini-3-pro` / `WM162`، وهو سياق اختبارات المرجع، ويبقى تجريبياً:

</div>
<div dir="ltr">

```bash
python -m drone_service service gimbal-center --confirm-motion --kind serial --locator COM3 --profile mini-3-pro
```

</div>
<div dir="rtl">

هذه عملية توسيط عادية لنقطة الصفر، وليست معايرة تلقائية عامة أو متقدمة أو مسح خطأ 10016. يلزم ظهور حالة عمل جديدة ثم حالة اكتمال نهائية؛ حزمة اكتمال قديمة أو مرور الوقت وحده لا يعني النجاح. عند الإلغاء أو الفشل تُحاول عملية إيقاف الجلسة التي دخلت. تفصل النتيجة `calibration_completed` عن `ok` النهائي ونتيجة `stop`. التحقق على العتاد ما زال معلقاً.

للتوسيط مهل مستقلة افتراضياً: 5 ثوانٍ للدخول بالأمر، و180 ثانية للتقدم النشط، وثانيتان للإيقاف. يضبط `--timeout` في CLI الاتصال واستعلام الطراز، وليس مدة التوسيط الكاملة. يمكن لمستدعي Python تحديد `enter_timeout` و`active_timeout` و`stop_timeout` مستقلاً.

## واجهات Python والحدود

- `live_transport.SerialBackend` و`LibUSBBackend`: اكتشاف واختيار/فتح صريحان وI/O بمهلة وإغلاق. يوفر `LegacyTransportAdapter` عقد الاتصال المفتوح مسبقاً الذي تستخدمه الخدمة.
- `identity.read_aircraft_identity`: يقرأ الطراز ويفحصه؛ لا يصادق الجهاز الفيزيائي ولا يتحقق من إعادة الاتصال أو انتقال الوضع.
- `parameter_service.ParameterClient`: `count` و`definition` و`read` و`read_all` و`backup_json` و`write`. تعيد القراءة سجلات `ParameterRecord` غير قابلة للتعديل، تشمل التعريف والبايتات الخام والقيمة المفككة؛ تستخدم واجهة الكتابة السجل الحالي المتوقع.
- `gimbal_service.center_gimbal`: اتصال مفتوح حصرياً ومهل محدودة، مع استدعاءات تقدم/سجل و`cancel_requested` اختياري. يلزم `drain_input()` أو `reset_input_buffer()` لفصل الجلسات؛ يرفض غيابهما أو فشل التفريغ. يجب أن تكون قراءات وكتابات الاتصال نفسه محدودة زمنياً.

تستخدم الاختبارات اتصالات محاكاة وملفات مرجعية محلية. تفحص التحليل ومعالجة الأخطاء وشروط الكتابة وإعادة القراءة وانتقالات التوسيط دون تشغيل طائرة. لا تتضمن هذه الخدمات GUI أو EXE أو أتمتة وضع المصنع أو مسار إقلاع/كتابة أقسام. [البنية](architecture.ar.md)، [الاتصال](transport-and-modes.ar.md)، [الاختبارات](testing.ar.md).

يتوفر مسار المعايرة المتقدمة لرموز الطائرات الـ23 التي يتعرّف عليها تطبيق Android. شغّل مرحّل وحدة التحكم المحلي المصرّح به على `127.0.0.1:40007`، وافتح المعايرة المتقدمة للمثبّت واتبع تعليمات وضعية الطائرة. لا تتضمن قائمة Android طائرة Spark. ما زال التحقق العملي لكل موديل وإصدار برنامج ثابت مطلوبًا. [دليل المعايرة المتقدمة](advanced-gimbal.ar.md).

تتضمن الإضافة `transport` الآن `libusb-package` كخيار بديل بعد واجهات PyUSB النظامية الموجودة. وتتوفر حزمة fastboot مستقلة من Google Platform-Tools 33.0.3 لويندوز x86 مع مكتبات DLL المرافقة والإشعارات الأصلية. لا يثبت أي منهما برامج تشغيل USB للنظام أو يكمل إصلاح 10016؛ وتتوفر ملفات Air المرجعية، بما فيها `libusbex.exe`، منفصلة؛ ولم يُنفذ محول تشغيلها في OSDSS. [ملفات Air المساعدة وتفاصيلها](../assets/tools/windows-x86/air-camera-service/README.ar.md). [ملفات Fastboot](../assets/tools/windows-x86/fastboot/README.ar.md).

</div>
