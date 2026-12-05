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

Catalog codes: `tr`, `en`, `ru`, `hi`, `ar`, `de`, `zh`, `fr`, `it`, `sw`, `zh_tw`, `th`। `src/drone_service/locales/` में module/status labels बारह भाषाओं में हैं। CLI help, operation descriptions और validation errors English हैं; PCB controls English/Turkish। पाँच-भाषा docs पूरे runtime के अनुवाद का दावा नहीं।

Module/operation IDs, model codes, status values, commands और filenames स्थिर रखें; scripts translated labels की जगह keys लें। Original licenses सुरक्षित रखें। Arabic prose RTL और commands LTR रहें। सभी बारह catalogs में समान keys हों; भाषा बदलाव device communication न बदलें।

## कमांड और API उदाहरण

```bash
python tools/check_languages.py
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```
