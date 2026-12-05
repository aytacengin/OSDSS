# تعليمات العمل بالمشروع

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · **العربية**

</div>

<div dir="rtl">

اتساق اللغات أولوية المستخدم العليا. اقرأ `docs/languages.md` وشغّل `python tools/check_languages.py` قبل كل مهمة، وأصلح الترجمات الناقصة أو القديمة قبل النشر.

بعد مراجعة النصوص الخمسة، سجل البصمات بـ`python tools/record_translation_review.py PAGE_ID`؛ الأمر لا يترجم. لا تحدّث البصمات لإخفاء نص قديم. أعد فحص اللغات والاختبارات المناسبة قبل commit أو النشر، وبيّن أي نقص بصدق.

احفظ IDs والرموز والأوامر التنفيذية والتراخيص الأصلية. الوثائق بخمس لغات، والفهرس باثنتي عشرة، وPCB بلغتين؛ لا تدّع تغطية تشغيل أو عتاد أوسع. النطاق طائرات DJI. يوجد مكوّن PCB أصلي وتنفيذ تجريبي لخدمات الاتصال العادية عبر serial/LibUSB. يمكن استدعاء عمليات معلمات مختارة وتوسيط جيمبال WM162؛ لا يوجد في OSDSS أي طراز/firmware موثّق باختبار عتاد فعلي. ما زال إصلاح 10016 الكامل والواجهة العامة وتغليف EXE عملاً لاحقاً. افصل وجود التنفيذ عن توافق العتاد. لا تغيّر عمل المساهمين الآخرين دون حاجة.

</div>
