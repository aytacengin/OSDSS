# परियोजना कार्य नियम

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

भाषा संगति उपयोगकर्ता की सर्वोच्च प्राथमिकता है। हर कार्य से पहले `docs/languages.md` पढ़ें और `python tools/check_languages.py` चलाएँ; missing/stale translations प्रकाशन से पहले सुधारें।


पाँचों पाठ review करके `python tools/record_translation_review.py PAGE_ID` से hashes दर्ज करें; यह अनुवाद नहीं करता। पुराना पाठ छिपाने के लिए hashes न बदलें। Commit/publish से पहले language check और संबंधित tests दोहराएँ; शेष कमी साफ बताएँ।

API IDs, model codes, executable commands और original licenses सुरक्षित रखें। Docs पाँच, catalog labels बारह, PCB controls दो भाषाओं में हैं; runtime translation या hardware support बढ़ा-चढ़ाकर न बताएँ। दायरा DJI aircraft है; native PCB है, पूरा UI/EXE/live adapters भविष्य में। दूसरे contributors का काम अनावश्यक न बदलें।
