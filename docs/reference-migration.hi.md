# मुख्य संदर्भ और स्थानांतरण

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

DJI Service Tool मुख्य संदर्भ है: connection/protocol, model registry, gimbal और parameter editor। OSDSS मूल app import/execute नहीं करता; नाम/कोड metadata और वास्तु सीख उपयोग करता है। Python AST literals से चुनी घोषणाएँ: 57 मुख्य और 2 अतिरिक्त Android aircraft codes, controllers बाहर। Hash, code differences और board filename hints [catalog](../src/drone_service/reference_catalog.json) में हैं; अपुष्ट mapping `unmapped` है। सभी historical backups/binaries/analysis folders का audit नहीं हुआ।

Android folder और APK अलग versions हैं। Recognition, साझा flow और operation boundaries जाँचे; desktop exclusions तथा source-reported tests अलग हैं। [विवरण](advanced-gimbal.hi.md)। Android UI, APK या device commands migrate नहीं हुए।

हर घटक का file/author, permission/license, vendor binaries सहित dependencies, अलग किए जाने वाले UI/activation/account/payment संबंध, model/firmware assumptions, offline tests और अलग hardware evidence लिखें। Source/behavior/compatibility review से पहले command implementation न लें; attribution रखें।

निजी PDF/PCB संग्रह वहीं index होता है, वितरित नहीं। Viewer license दस्तावेज़ साझा करने की अनुमति नहीं। फोटो, layout और electrical schematic अलग हैं; filename/extension content या revision सिद्ध नहीं करते।

DJI Battery Killer example में EXE/DLL मिले, source/document inventory में source code नहीं। व्यवहार, supported batteries और redistribution rights तय नहीं; implementation/binary शामिल नहीं। [dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) संबंधित open-source उदाहरण है, मुख्य codebase या dependency नहीं।
