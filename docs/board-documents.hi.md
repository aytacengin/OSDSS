# बोर्ड योजनाएँ और PCB संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

PCB मॉड्यूल में मॉडल चयन, अलग PCB/PDF टैब और दिए गए 48 फ़ाइलों (29 PCB, 19 PDF) के लिए एम्बेडेड व्यूअर है। मॉडल चयन केवल दस्तावेज़ छाँटता है; जुड़े ड्रोन का सर्विस प्रोफ़ाइल नहीं बदलता। स्थानीय फ़ाइल खोलना और PDF पेज बदलना उपलब्ध हैं। फ़ोल्डर नाम स्रोत संग्रह के संकेत हैं; बोर्ड रिविज़न की संगतता सत्यापित नहीं है। [लाइब्रेरी और फ़ाइलें](../assets/board-library/README.hi.md)

ऐप के PCB मॉड्यूल में फ़ाइल सफलतापूर्वक खुलने पर दस्तावेज़ को अधिक जगह देने के लिए फ़ाइल सूची छिप जाती है। फ़ाइलें से सूची दिखाई या छिपाई जा सकती है; मॉडल या PCB/PDF टैब बदलने पर फिर दिखती है। व्यू बढ़ाएँ मुख्य शीर्ष पट्टी, सर्विस मेनू और सामान्य शीर्षक छिपाता है। बोर्ड मॉडल/प्रकार नियंत्रण, फ़ाइलें और सामान्य व्यू बटन तथा coder फ़ुटर दिखाई देते रहते हैं; सामान्य व्यू मूल लेआउट लौटाता है। PCB कैनवास में हल्का ग्रे बैकग्राउंड और स्पष्ट कंट्रास्ट वाले घटक, पिन तथा कनेक्शन हाइलाइट हैं।

परियोजना अनुरक्षक ने मूल `DJI 4P IMU` PCB/PDF जोड़ी को **DJI Phantom 4 Pro — IMU (P02073.05)** के रूप में पहचाना। manifest में `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` और दस्तावेज़ फ़िल्टर के लिए `phantom-4-professional` संबंध दर्ज है। मूल पथ, फ़ाइल नाम और SHA-256 मान नहीं बदले।

स्थानीय XZZPCB V1.0 boardview और PDF पढ़े जाते हैं; FlexBV, Android, GUI या device connection जरूरी नहीं। नाम/मॉडल/revision संकेत और content decoding अलग हैं। `.[boards]` cipher, PDFium और PNG dependencies देता है; basic catalog निर्भरता-मुक्त है। [श्रेय](../THIRD_PARTY_NOTICES.hi.md)।

`board-index` filenames खोजता है, executable छोड़ता है और relative paths देता है; upload, बदलाव या viewer launch नहीं करता। `board-read` JSON में components, pin names/coordinates, net IDs/names, test pads, SHA-256, counts, coverage और warnings हैं। `--geometry` supported lines/arcs देता है। Query matching और linked records चुनती है; counts/coverage मूल फ़ाइल के, `selection` filtered परिणाम का है।

`.pcb` सार्वभौमिक format नहीं; असमर्थित header/layout स्पष्ट अस्वीकार होते हैं। Coordinates मूल frame में mil इकाई रखते हैं। Side, mirroring और split-board pairing अज्ञात हैं। Labels verified BOM नहीं; vias, embedded images और annotation tails पूरे decode नहीं होते। अनुपस्थित data गढ़ा नहीं जाता।

`board-render` static SVG देता है; query बिना scale बदले highlight करती है और decoded layers साथ दिखते हैं। Pin/line markers निर्माण आकार नहीं; missing wires, pad sizes या outlines अनुमानित नहीं। SVG electrical schematic या interactive viewer नहीं। मौजूदा output overwrite नहीं होता।

PDF page 1 से शुरू; PNG overwrite नहीं। बड़ी page के लिए scale घटाएँ। Text extraction OCR या connectivity inference नहीं; image-only PDF बिना text भी render होती है। [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html) उपयोग होता है। [Native PCB घटक](pcb-widget.hi.md) अलग से clicks, shared nets और layer controls देता है।

2026-12-05 जाँच में 29 PCB से 51,204 component records, 170,779 pins और 28,137 nets decode हुए; nonzero pin-net IDs संबंधित file में मिले। Duplicate boards एक ही वास्तविक भाग दोहरा सकते हैं। सभी 19 single-page PDF पढ़ीं और PNG बनी; 18 में extractable text नहीं था। मूल फ़ाइलें अपरिवर्तित रहीं। यह उसी collection की parsing/rendering का प्रमाण है, सार्वभौमिक समर्थन या drawing correctness का नहीं। Public tests synthetic हैं।

दिया गया संग्रह अपरिवर्तित फ़ाइल हैश और मूल फ़ोल्डर पथों के साथ `assets/board-library` में है। लाइब्रेरी स्पष्ट ड्रोन मॉडल नाम दिखाती है, जिनमें अनुरक्षक द्वारा पहचाना Phantom 4 Pro IMU शामिल है। बाहरी व्यूअर EXE शामिल नहीं है। उपयोगकर्ता अपने स्थानीय संग्रह भी पढ़ सकते हैं।

## कमांड और API उदाहरण

```bash
python -m pip install ".[boards]"
```

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

```bash
python -m drone_service board-read "my-boards/board.pcb"
python -m drone_service board-read "my-boards/board.pcb" --query GND
python -m drone_service board-read "my-boards/board.pcb" --geometry
```

```python
from drone_service.board_reader import read_board, search_board

board = read_board("my-boards/board.pcb")
print(board["counts"])
matches = search_board(board, "GND", limit=20)
print(matches["counts"], matches["truncated"])
```

```bash
python -m drone_service board-render "my-boards/board.pcb" "board-preview.svg" --query GND
```

```bash
python -m drone_service board-read "my-boards/board.pdf" --page 1
python -m drone_service board-read "my-boards/board.pdf" --page 1 --query R1
python -m drone_service board-render "my-boards/board.pdf" "preview.png" --page 1 --scale 2
```

PCB अब Assembly (घटक लेआउट) दृश्य में खुलता है: स्रोत की घटक-आकृति रेखाएँ/चाप, दर्ज आकार/घुमाव वाले समर्थित गोल/आयताकार पैड और उपलब्ध बंद layer-28 बोर्ड सीमा दिखाई जाती है। Routing संख्यात्मक स्रोत लेयर पथ दिखाता है। असमर्थित पैड आकार छोटा स्क्रीन चिह्न रहते हैं। मूल निर्देशांक और टूटी रेखा वाले तार्किक नेट संबंध बने रहते हैं; फ़ोटो, घटक मान/BOM या आगे/पीछे की पहचान अनुमानित नहीं होती। व्यूअर कंट्रोल अंग्रेज़ी/तुर्की में ही हैं।

बाएँ/दाएँ घुमाना PCB दृश्य को 90° घुमाकर फ़िट करता है; फ़िट चुना कोण रखता है। स्रोत निर्देशांक और नेट संबंध नहीं बदलते। Assembly/Routing बदलने पर घुमाव बना रहता है; नया PCB सफलतापूर्वक खुलने पर 0° हो जाता है।
