# बोर्ड योजनाएँ और PCB संदर्भ

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

PCB मॉड्यूल में मॉडल चयन, अलग PCB/PDF टैब और दिए गए 48 फ़ाइलों (29 PCB, 19 PDF) के लिए एम्बेडेड व्यूअर है। मॉडल चयन केवल दस्तावेज़ छाँटता है; जुड़े ड्रोन का सर्विस प्रोफ़ाइल नहीं बदलता। स्थानीय फ़ाइल खोलना और PDF पेज बदलना उपलब्ध हैं। फ़ोल्डर नाम स्रोत संग्रह के संकेत हैं; बोर्ड रिविज़न की संगतता सत्यापित नहीं है। [लाइब्रेरी और फ़ाइलें](../assets/board-library/README.hi.md)

स्थानीय XZZPCB V1.0 boardview और PDF पढ़े जाते हैं; FlexBV, Android, GUI या device connection जरूरी नहीं। नाम/मॉडल/revision संकेत और content decoding अलग हैं। `.[boards]` cipher, PDFium और PNG dependencies देता है; basic catalog निर्भरता-मुक्त है। [श्रेय](../THIRD_PARTY_NOTICES.hi.md)।

`board-index` filenames खोजता है, executable छोड़ता है और relative paths देता है; upload, बदलाव या viewer launch नहीं करता। `board-read` JSON में components, pin names/coordinates, net IDs/names, test pads, SHA-256, counts, coverage और warnings हैं। `--geometry` supported lines/arcs देता है। Query matching और linked records चुनती है; counts/coverage मूल फ़ाइल के, `selection` filtered परिणाम का है।

`.pcb` सार्वभौमिक format नहीं; असमर्थित header/layout स्पष्ट अस्वीकार होते हैं। Coordinates मूल frame में mil इकाई रखते हैं। Side, mirroring और split-board pairing अज्ञात हैं। Labels verified BOM नहीं; vias, embedded images और annotation tails पूरे decode नहीं होते। अनुपस्थित data गढ़ा नहीं जाता।

`board-render` static SVG देता है; query बिना scale बदले highlight करती है और decoded layers साथ दिखते हैं। Pin/line markers निर्माण आकार नहीं; missing wires, pad sizes या outlines अनुमानित नहीं। SVG electrical schematic या interactive viewer नहीं। मौजूदा output overwrite नहीं होता।

PDF page 1 से शुरू; PNG overwrite नहीं। बड़ी page के लिए scale घटाएँ। Text extraction OCR या connectivity inference नहीं; image-only PDF बिना text भी render होती है। [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html) उपयोग होता है। [Native PCB घटक](pcb-widget.hi.md) अलग से clicks, shared nets और layer controls देता है।

2026-12-05 जाँच में 29 PCB से 51,204 component records, 170,779 pins और 28,137 nets decode हुए; nonzero pin-net IDs संबंधित file में मिले। Duplicate boards एक ही वास्तविक भाग दोहरा सकते हैं। सभी 19 single-page PDF पढ़ीं और PNG बनी; 18 में extractable text नहीं था। मूल फ़ाइलें अपरिवर्तित रहीं। यह उसी collection की parsing/rendering का प्रमाण है, सार्वभौमिक समर्थन या drawing correctness का नहीं। Public tests synthetic हैं।

PDF फोटो, repair note या schematic हो सकती है; boardview अपने आप schematic नहीं। Model, board ID, hardware revision, document type, author/source, license और वितरण अनुमति अलग जाँचें। अनिश्चित revision की जगह समान model न चुनें। दिया गया संग्रह `assets/board-library` में अपरिवर्तित फ़ाइल हैश और मूल फ़ोल्डर लेबल के साथ है। बाहरी व्यूअर EXE शामिल नहीं है; उपयोगकर्ता अपना स्थानीय संग्रह भी पढ़ सकते हैं।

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
