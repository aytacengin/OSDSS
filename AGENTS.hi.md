# परियोजना कार्य नियम

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

भाषा संगति उपयोगकर्ता की सर्वोच्च प्राथमिकता है। हर कार्य से पहले `docs/languages.md` पढ़ें और `python tools/check_languages.py` चलाएँ; missing/stale translations प्रकाशन से पहले सुधारें।


पाँचों पाठ review करके `python tools/record_translation_review.py PAGE_ID` से hashes दर्ज करें; यह अनुवाद नहीं करता। पुराना पाठ छिपाने के लिए hashes न बदलें। Commit/publish से पहले language check और संबंधित tests दोहराएँ; शेष कमी साफ बताएँ।

API IDs, model codes, executable commands और original licenses सुरक्षित रखें। Docs पाँच, catalog labels बारह, PCB controls दो भाषाओं में हैं; runtime translation या hardware support बढ़ा-चढ़ाकर न बताएँ। दायरा DJI aircraft है। Native PCB घटक और प्रयोगात्मक सामान्य serial/LibUSB service runtime उपलब्ध हैं। चुने हुए parameter कार्य और WM162 gimbal centering चलाने योग्य हैं; OSDSS में किसी मॉडल/फ़र्मवेयर संयोजन का वास्तविक उपकरण पर सत्यापन नहीं हुआ है। पूर्ण 10016 मरम्मत, सामान्य application UI और EXE packaging भविष्य का काम हैं। कार्यान्वयन की उपलब्धता और hardware compatibility को अलग रखें। दूसरे contributors का काम अनावश्यक न बदलें।

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](docs/advanced-gimbal.hi.md)।
