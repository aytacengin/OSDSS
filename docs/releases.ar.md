# إصدارات المصدر وسطح المكتب

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · **العربية**

</div>

يضيف Alpha.5 أيقونة طائرة OSDSS الموحدة إلى ملفي Windows التنفيذيين وعناوين النوافذ وشريط المهام. توجد ملفات SVG وPNG وICO متعدد الدقات الأصلية في `assets/branding`. تبقى لغات الواجهة الاثنتا عشرة ولغات الوثائق الخمس.


<div dir="rtl">

يتضمن المشروع مكتبة Python وتطبيق الفني الأصلي باستخدام Qt وتطبيق العميل أحادي الملف **`customer.exe`** لنظام Windows x64. يستخدم الفني حزمة OSDSS الرئيسية؛ وينزّل العميل `customer.exe` وحده ويفتحه. قد يتطلب تجهيز دعم USB موافقة مسؤول Windows أو إعادة التشغيل. توزّع الملفات التجريبية عبر [GitHub Releases](https://github.com/aytacengin/OSDSS/releases)؛ راجع ملفات الإصدار المطابق وملاحظات التحقق. ليست هذه إصدارات مستقرة أو دليلًا على توافق العتاد. راجع [دليل USB Bridge](usb-bridge.ar.md).

عنوان تنزيل العميل المضبوط هو [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). تستضيف GitHub Releases الملف التنفيذي وملفات المصدر المقابلة. راجع [دليل USB Bridge](usb-bridge.ar.md) لنشر مسار الموقع والتحقق منه.

افحص اللغات قبل كل تعديل وإصدار وحدّث النصوص الخمسة المتأثرة معاً.

استخدم `Unreleased` في CHANGELOG أثناء التطوير، وانشر عند وجود تقدم متماسك مختبر، لا عند كل commit. قد تتغير API في `0.x` ويجب شرح ذلك. افحص التثبيت النظيف والاختبارات والملفات والترجمات المضمنة وأمثلة التوثيق والـcommit المحدد للوسم. تحتاج ادعاءات العتاد أدلة طراز/firmware مستقلة.

تتضمن ملاحظات الإصدار الرقم والتغييرات الملموسة والميزات المنفذة ونطاقها وتوافق الطراز/firmware والأدلة أو عدم وجود عمليات عتاد، وروابط الاختبارات والمنصات وتقارير الأجهزة المنفصلة والحدود والبيئات غير المختبرة وتغييرات API/الإعدادات للترقية ونسبة المساهمات.

لقطة المصدر ليست حزمة firmware مختبرة؛ ZIP الذي يولده GitHub أرشيف ملفات، لا تطبيق تنفيذي.

</div>
