# रोडमैप

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

यह क्रम है, delivery date का वादा नहीं। समर्थन reviewed evidence और योगदानकर्ताओं की उपलब्धता पर बढ़ेगा।

**पूरा आधार:** सार्वजनिक repository/GPLv3, 11 module definitions, controllers रहित 59 aircraft code profiles, offline CLI/validation/tests, पाँच-भाषा docs/forms और पहले चलने वाली language check, ASCII पहचान, निजी files बाँटे बिना local PDF/PCB index, 12 catalog languages। [पहला test run](https://github.com/aytacengin/OSDSS/actions/runs/47543513334) सफल; shared transport contracts और synthetic identity/reconnect model मौजूद हैं।

**पहला integration:** DJI Service Tool का एक read-only component, origin, dependencies और redistribution rights देखें। Real LibUSB/COM drivers बनाएँ; एक exact model/firmware चुनें; identity, timeout, disconnect/reconnect लिखें। Reproducible offline tests और अलग hardware report दें।

**बाकी मॉड्यूल:** standard gimbal/completion evidence; advanced Android workflow, mode, progress, cancel; model-specific factory enter/exit और verification; diagnostics और repair के बाद clearing; पहले parameter reads फिर अलग writes; स्वतंत्र Vision/ToF; पहले firmware version फिर original package update। NFZ/altitude और FCC में supported settings/authorized interfaces पहले देखें। Board model/revision/format/rights mapping, battery/controller profiles और read-only adapters, अन्य runtime messages की translations बाकी हैं।

**पहली library release:** clean installation, स्पष्ट API/model/firmware scope, changelog, limitations और evidence, optional PCB component सहित source/library। पूरा UI और EXE बाद में बनेंगे और जाँचे जाएँगे। `0.1.0.dev0` development है, stable service release नहीं।

PCB clicks, exact net highlights, logical links, layers, search/pan/zoom पूरे हैं। Side/mirroring और अतिरिक्त formats का सत्यापन बाकी है।
