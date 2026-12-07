# बोर्ड लाइब्रेरी

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

Phantom 3 Professional के तीन KiCad लेआउट केंद्रीय ESC बोर्ड, उड़ान नियंत्रक और गिम्बल के ऊपरी बोर्ड के लिए हैं। किसी घटक या पैड को चुनकर उसका नेट देखें। [स्रोत](https://github.com/o-gs/dji-hardware-schematics/tree/902279deb1b3cce274eb6b09b6e64cebd5117484)

दिए गए संग्रह में **51 अपरिवर्तित फ़ाइलें हैं: 32 PCB और 19 PDF, कुल 85,100,331 बाइट**। सभी 51 वास्तविक पार्सर से पढ़ी गईं। मूल फ़ोल्डर पथ और हर फ़ाइल के SHA-256 मान [manifest.json](manifest.json) में सुरक्षित हैं।

PCB मॉड्यूल खोलें, मॉडल चुनें, फिर PCB या PDF टैब से फ़ाइल चुनें। जुड़े प्रोफ़ाइल का किसी एक संग्रह से स्पष्ट मेल न हो तो शुरुआत में मॉडल चयन खाली और PCB फ़ाइल सूची खाली होती है। जुड़े प्रोफ़ाइल का केवल एक संग्रह से संबंध हो तो वह पहले चुना जा सकता है। बाद में उपकरण पहचान अपडेट उपयोगकर्ता का चयन नहीं बदलते।

मॉडल सूची manifest के प्रत्येक `model_label` से स्पष्ट ड्रोन नाम दिखाती है; मूल फ़ोल्डर पथ नहीं बदलते। सूची मॉडल और दस्तावेज़ प्रकार दोनों से छँटती है। किसी प्रकार की फ़ाइल न हो तो खाली सूची संदेश दिखता है; मॉडल या टैब बदलने पर पिछला दस्तावेज़ हटता है और कोई फ़ाइल स्वतः नहीं खुलती।

ज़रूरत होने पर लाइब्रेरी चयन के बिना स्थानीय PCB/PDF खोल सकते हैं: उचित टैब चुना जाता है और स्रोत स्थानीय फ़ाइल दिखता है। PDF के पिछले/अगले पेज नियंत्रण रहते हैं। लाइब्रेरी नियंत्रण 12 भाषाओं में हैं; नीचे के PCB विजेट नियंत्रण अंग्रेज़ी/तुर्की में ही रहते हैं।

ऐप के PCB मॉड्यूल में फ़ाइल सफलतापूर्वक खुलने पर दस्तावेज़ को अधिक जगह देने के लिए फ़ाइल सूची छिप जाती है। फ़ाइलें से सूची दिखाई या छिपाई जा सकती है; मॉडल या PCB/PDF टैब बदलने पर फिर दिखती है। व्यू बढ़ाएँ मुख्य शीर्ष पट्टी, सर्विस मेनू और सामान्य शीर्षक छिपाता है। बोर्ड मॉडल/प्रकार नियंत्रण, फ़ाइलें और सामान्य व्यू बटन तथा coder फ़ुटर दिखाई देते रहते हैं; सामान्य व्यू मूल लेआउट लौटाता है। PCB कैनवास में हल्का ग्रे बैकग्राउंड और स्पष्ट कंट्रास्ट वाले घटक, पिन तथा कनेक्शन हाइलाइट हैं।

मॉडल चयन केवल दस्तावेज़ फ़िल्टर है; यह भौतिक उपकरण का सर्विस प्रोफ़ाइल नहीं बदलता। प्रदर्शन नाम स्पष्ट ड्रोन मॉडल नाम हैं; स्रोत फ़ोल्डर नाम और मॉडल पहचान का आधार manifest में सुरक्षित हैं। ड्रॉइंग समझने से पहले बोर्ड रिविज़न जाँचें।

परियोजना अनुरक्षक ने मूल `DJI 4P IMU` PCB/PDF जोड़ी को **DJI Phantom 4 Pro — IMU (P02073.05)** के रूप में पहचाना। manifest में `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` और दस्तावेज़ फ़िल्टर के लिए `phantom-4-professional` संबंध दर्ज है। मूल पथ, फ़ाइल नाम और SHA-256 मान नहीं बदले।

PCB/PDF फ़ाइलें रिपॉज़िटरी और उसके स्रोत ZIP में शामिल हैं। अलग फ़ाइलों के लिए नीचे संग्रह फ़ोल्डर खोलें। बाहरी व्यूअर EXE शामिल नहीं है; FlexBV आवश्यक नहीं है।

| संग्रह | PCB | PDF |
| --- | --- | --- |
| [DJI Phantom 4 Pro — IMU (P02073.05)](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Air 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Air 2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Air 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mavic Mini](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini 2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini 3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini 3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini 4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.hi.md) · [BoardWidget](../../docs/pcb-widget.hi.md)
