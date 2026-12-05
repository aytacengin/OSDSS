# परीक्षण

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

हर कार्य शुरू करने और प्रकाशित करने से पहले `python tools/check_languages.py` चलाएँ। पाँच भाषाएँ, navigation और review records जाँचे जाते हैं; अर्थ की समीक्षा अलग जरूरी है। GitHub Actions language check के बाद package tests चलाता है।

पूरे suite के लिए `python -m pip install ".[boards,board-ui,transport]"`। Push/PR पर Windows/Linux और Python 3.11/3.13 में installed package जाँचा जाता है ताकि missing package data भी दिखे। Coverage: profiles, exact models, अलग capabilities, immutable catalog, CLI, translations, local documents, PDF/SVG, PCB net relationships और offscreen Qt clicks। Simulated connections से सामान्य serial/LibUSB adapters, model checks, camera reads, parameter metadata/write acknowledgments/readback और gimbal-centering states भी जाँचे जाते हैं। वास्तविक drone नहीं चलाया जाता और user desktop नियंत्रित नहीं होता। Tests पास होना hardware compatibility का प्रमाण नहीं; इन सामान्य सेवाओं में firmware flashing और battery communication लागू नहीं हैं।

[सामान्य सेवा मार्गदर्शिका](normal-services.hi.md) में लागू प्रयोगात्मक entry points हैं। Parameter CLI केवल WM231, WM232, WM162 और WA140 के लिए है; gimbal centering केवल WM162 reference test context तक सीमित है। OSDSS में किसी मॉडल/फ़र्मवेयर संयोजन का वास्तविक उपकरण पर सत्यापन नहीं हुआ है। पूर्ण 10016 मरम्मत, सामान्य UI/EXE, flashing और battery workflows लागू नहीं हैं; advanced calibration का अलग experimental relay entry point है। Hardware test के लिए अलग model/firmware-specific plan और उचित उपकरण चाहिए; contributor इसे स्थानीय रूप से चलाता है, GitHub test host पर नहीं। Preconditions और वास्तविक परिणाम दर्ज करें; timeout या अनिश्चित परिणाम को उसी रूप में बताएँ। Report में commit/OS/dependencies, model/revision/firmware, संबंधित battery/controller, module/operation, preconditions/expected और actual outcome/timeout/uncertainty, evidence type और limits लिखें।

Capture से पहले USB topology फिर खोजें; पुराना address/hub न लें। Mode change में address/PID/endpoints/COM बदल सकते हैं। Identity को supporting device info और physical topology से जाँचें; COM नाम या generic serial अकेले पर्याप्त नहीं। Reconnect के बाद target traffic मौजूद हो; चलती recorder process या PCAP header सफलता नहीं।

Recorder जाँचने के लिए firmware/patch बार-बार न करें; existing recordings, offline tests और उचित read-only diagnostics लें। Acknowledgement completion नहीं। Private data और distribution rights review से पहले raw captures न प्रकाशित करें। Synthetic fixtures को चिह्नित करें; वे hardware compatibility सिद्ध नहीं करते।

## कमांड और API उदाहरण

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```

Experimental advanced calibration अब Android स्रोत से आए engine और controller पर मौजूद `127.0.0.1:40007` relay का उपयोग करता है। CLI trial profiles WM231, WM232, WM162 और WA140 हैं; यह hardware support का दावा नहीं। भौतिक स्थिति के निर्देश events से आते हैं। Cancel केवल निगरानी रोकता है, device stop की पुष्टि नहीं; device-side `cancel` planned है। OSDSS में किसी model/firmware combination का hardware verification नहीं हुआ। [उन्नत कैलिब्रेशन गाइड](advanced-gimbal.hi.md)।
