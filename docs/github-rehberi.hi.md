# GitHub पर परियोजना प्रबंधन

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.ar.md)

</div>

GitHub source, बदलाव, tests और बातचीत रखता है। Code में files/welcome, Issues में bugs/proposals/questions/tests, Pull requests में code proposals, Actions में automatic checks, Releases में चुने versions, Commits में इतिहास है।

संबंधित issue के comment box में उत्तर दें। प्रकार समझें, जरूरत पर commit, OS, model/firmware और actual result पूछें; बिना review पुष्टि न करें। उचित labels लगाएँ; fix का commit/PR दें और परिणाम के अनुसार बंद करें। [Reply drafts](reply-templates.hi.md) अपने आप नहीं भेजे जाते। Assistant समझा या draft कर सकता है; किसी issue पर कोई विशेष उत्तर भेजने की स्पष्ट अनुमति दें। Auto-reply/monitoring bot स्थापित नहीं है।

Contributor fork/clone/branch बनाकर PR देता है। Description, diff और tests देखें, जरूरत पर revision माँगें और merge करें। PR मुख्य code अपने आप नहीं बदलता; password/admin access देना जरूरी नहीं।

Actions → Offline tests में green सफलता, red failure, running अधूरा परिणाम है। ये वास्तविक drone नहीं जोड़ते; hardware report अलग है। Language job पहले चलता है, पाँचों docs साथ रहें।

`0.1.0`, `0.1.1`, `0.2.0` शुरुआती increment, fix और बड़ा बदलाव दिखा सकते हैं। `1.0.0` स्थिर API/scope का लक्ष्य है, सभी devices का समर्थन नहीं। अभी `0.1.0.dev0` development है, stable release नहीं; हर commit का release जरूरी नहीं। एक मॉडल और छोटा कार्य चुनें, सार्वजनिक tracking, स्पष्ट newcomer tasks, reproducible setup और उपयोगी उत्तर रखें।
