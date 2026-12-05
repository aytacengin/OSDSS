# परीक्षण

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/testing.ar.md)

</div>

हर कार्य शुरू करने और प्रकाशित करने से पहले `python tools/check_languages.py` चलाएँ। पाँच भाषाएँ, navigation और review records जाँचे जाते हैं; अर्थ की समीक्षा अलग जरूरी है। GitHub Actions language check के बाद package tests चलाता है।

पूरे suite के लिए `python -m pip install ".[boards,board-ui]"`। Push/PR पर Windows/Linux और Python 3.11/3.13 में installed package जाँचा जाता है, ताकि missing package data भी दिखे। Coverage: profiles, exact models, अलग capabilities, immutable catalog, CLI, translations, local documents, PDF/SVG, exact net relationships और offscreen Qt clicks। User desktop नियंत्रित नहीं होता; calibration/flashing/parameter writes/battery communication नहीं जाँचे जाते।

Device adapter न होने से hardware procedure अभी उपलब्ध नहीं। भविष्य के PR में model-specific plan चाहिए; contributor अपने उपकरण पर चलेगा, GitHub host पर उसका drone नहीं जुड़ा है। Report में commit/OS/dependencies, model/revision/firmware, संबंधित battery/controller, module/operation, preconditions/expected और actual outcome/timeout/uncertainty, evidence type और limits लिखें।

Capture से पहले USB topology फिर खोजें; पुराना address/hub न लें। Mode change में address/PID/endpoints/COM बदल सकते हैं। Identity को supporting device info और physical topology से जाँचें; COM नाम या generic serial अकेले पर्याप्त नहीं। Reconnect के बाद target traffic मौजूद हो; चलती recorder process या PCAP header सफलता नहीं।

Recorder जाँचने के लिए firmware/patch बार-बार न करें; existing recordings, offline tests और उचित read-only diagnostics लें। Acknowledgement completion नहीं। Private data और distribution rights review से पहले raw captures न प्रकाशित करें। Synthetic fixtures को चिह्नित करें; वे hardware compatibility सिद्ध नहीं करते।

## कमांड और API उदाहरण

```bash
python -m unittest discover -s tests -v
python -m drone_service check-profiles
```
