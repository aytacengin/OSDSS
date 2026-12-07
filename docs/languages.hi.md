# भाषाएँ और हर अपडेट की पहली जाँच

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.ar.md)

</div>

Welcome page, technical guides, model table, contribution/support/security, roadmap, changelog, PR templates, project rules और issue forms अंग्रेज़ी, तुर्की, सरल चीनी, हिन्दी और अरबी में हैं। ऊपर का चयन उसी page/form का अनुवाद खोलता है।

1. संपादन से पहले `python tools/check_languages.py` चलाएँ; missing/stale translations प्रकाशन से पहले ठीक करें।
2. English source और चारों अनुवाद एक बदलाव में अपडेट करें। व्यवहार, counts, examples, prerequisites और limits समान रहें; forms भी साथ बदलें।
3. नया page family पाँच paths सहित `docs/translation-status.json` में दर्ज करें; ऊपर navigation और संबंधित docs के समान-भाषा links रखें।
4. Review के बाद हर family पर `python tools/record_translation_review.py PAGE_ID`, form पर `form:FORM_ID` चलाएँ। यह hashes रिकॉर्ड करता है, अनुवाद या अर्थ की जाँच नहीं; अधूरा अनुवाद छिपाने के लिए न चलाएँ।
5. Language check और relevant tests दोहराएँ। GitHub Actions इसे package tests से पहले चलाता है; प्रकाशन में सफल होना चाहिए।

Checker missing files/navigation, broken doc links और review के बाद बदला content पकड़ता है। अर्थ/गुणवत्ता human review माँगते हैं; community सुधार स्वागत हैं।

संदर्भ इंटरफ़ेस और कैटलॉग लेबल 12 भाषाओं में हैं: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`। GitHub दस्तावेज़/फ़ॉर्म पाँच भाषाओं में हैं; मौजूदा PCB नियंत्रण अंग्रेज़ी/तुर्की में हैं। CLI मदद अंग्रेज़ी में है; तकनीकी लॉग अपनी स्रोत भाषा में रहते हैं। डिफ़ॉल्ट डेस्कटॉप इंटरफ़ेस सभी उपलब्ध COM और USB/LibUSB कनेक्शन सूचीबद्ध करता है। सूची बनाना या ताज़ा करना केवल खोज है; इससे मॉडल या फर्मवेयर क्वेरी नहीं भेजी जाती। सटीक कनेक्शन चुनकर **जोड़ें** दबाने पर केवल उसी उपकरण का मॉडल और फर्मवेयर पूछा जाता है और पहचान को 59-प्रोफ़ाइल कैटलॉग से मिलाया जाता है। चुना कनेक्शन टूटने या गायब होने पर किसी दूसरे उपकरण पर नहीं जाता। कनेक्शन का सूचीबद्ध होना उपकरण समर्थन का प्रमाण नहीं; उसे चुनना भौतिक पहचान या दूरस्थ स्रोत को सत्यापित नहीं करता, न लिखने या गति की अनुमति देता है। `--demo` चार ऑफ़लाइन नमूनों का उपयोग करता है; स्क्रीनशॉट/self-check हार्डवेयर नहीं खोजते। [इंटरफ़ेस गाइड](../examples/reference-ui/README.hi.md).

Module/operation IDs, model codes, status values, commands और filenames स्थिर रखें; scripts translated labels की जगह keys लें। Original licenses सुरक्षित रखें। Arabic prose RTL और commands LTR रहें। सभी बारह catalogs में समान keys हों; भाषा बदलाव device communication न बदलें।

## कमांड और API उदाहरण

```bash
python tools/check_languages.py
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```
