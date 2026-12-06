# बोर्ड लाइब्रेरी

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

दिए गए संग्रह में **48 अपरिवर्तित फ़ाइलें हैं: 29 PCB और 19 PDF, कुल 82,277,594 बाइट**। सभी 48 फ़ाइलें वास्तविक पार्सर से पढ़ी गई हैं। मूल फ़ोल्डर लेबल और प्रत्येक फ़ाइल का SHA-256 [manifest.json](manifest.json) में है।

PCB मॉड्यूल खोलें, मॉडल चुनें, फिर PCB या PDF टैब से फ़ाइल चुनें। जुड़े प्रोफ़ाइल का किसी एक संग्रह से स्पष्ट मेल न हो तो शुरुआत में मॉडल चयन खाली और PCB फ़ाइल सूची खाली होती है। जुड़े प्रोफ़ाइल का केवल एक संग्रह से संबंध हो तो वह पहले चुना जा सकता है। बाद में उपकरण पहचान अपडेट उपयोगकर्ता का चयन नहीं बदलते।

मॉडल सूची में manifest के सभी `model_label` हैं, जिनमें `DJI 4P IMU` जैसे बिना प्रोफ़ाइल वाले संग्रह भी हैं। सूची मॉडल और दस्तावेज़ प्रकार दोनों से छँटती है। किसी प्रकार की फ़ाइल न हो तो खाली सूची संदेश दिखता है; मॉडल या टैब बदलने पर पिछला दस्तावेज़ हटता है और कोई फ़ाइल स्वतः नहीं खुलती।

ज़रूरत होने पर लाइब्रेरी चयन के बिना स्थानीय PCB/PDF खोल सकते हैं: उचित टैब चुना जाता है और स्रोत स्थानीय फ़ाइल दिखता है। PDF के पिछले/अगले पेज नियंत्रण रहते हैं। लाइब्रेरी नियंत्रण 12 भाषाओं में हैं; नीचे के PCB विजेट नियंत्रण अंग्रेज़ी/तुर्की में ही रहते हैं।

मॉडल चयन केवल दस्तावेज़ फ़िल्टर है; यह भौतिक उपकरण का सर्विस प्रोफ़ाइल नहीं बदलता। फ़ोल्डर नाम स्रोत संग्रह बताते हैं, सत्यापित ड्रोन मॉडल या बोर्ड रिविज़न नहीं। प्रोफ़ाइल संबंध स्पष्ट फ़ोल्डर-नाम मैपिंग हैं; ड्रॉइंग समझने से पहले बोर्ड रिविज़न जाँचें।

PCB/PDF फ़ाइलें रिपॉज़िटरी और उसके स्रोत ZIP में शामिल हैं। अलग फ़ाइलों के लिए नीचे संग्रह फ़ोल्डर खोलें। बाहरी व्यूअर EXE शामिल नहीं है; FlexBV आवश्यक नहीं है।

| संग्रह | PCB | PDF |
| --- | --- | --- |
| [DJI 4P IMU](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Mavic Air2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Mavic Air2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Mavic Air3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mini1](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.hi.md) · [BoardWidget](../../docs/pcb-widget.hi.md)
