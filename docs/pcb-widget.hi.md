# Python में जोड़ा जा सकने वाला PCB घटक

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.ar.md)

</div>

PCB मॉड्यूल में मॉडल चयन, अलग PCB/PDF टैब और दिए गए 48 फ़ाइलों (29 PCB, 19 PDF) के लिए एम्बेडेड व्यूअर है। मॉडल चयन केवल दस्तावेज़ छाँटता है; जुड़े ड्रोन का सर्विस प्रोफ़ाइल नहीं बदलता। स्थानीय फ़ाइल खोलना और PDF पेज बदलना उपलब्ध हैं। फ़ोल्डर नाम स्रोत संग्रह के संकेत हैं; बोर्ड रिविज़न की संगतता सत्यापित नहीं है। [लाइब्रेरी और फ़ाइलें](../assets/board-library/README.hi.md)

ऐप के PCB मॉड्यूल में फ़ाइल सफलतापूर्वक खुलने पर दस्तावेज़ को अधिक जगह देने के लिए फ़ाइल सूची छिप जाती है। फ़ाइलें से सूची दिखाई या छिपाई जा सकती है; मॉडल या PCB/PDF टैब बदलने पर फिर दिखती है। व्यू बढ़ाएँ मुख्य शीर्ष पट्टी, सर्विस मेनू और सामान्य शीर्षक छिपाता है। बोर्ड मॉडल/प्रकार नियंत्रण, फ़ाइलें और सामान्य व्यू बटन तथा coder फ़ुटर दिखाई देते रहते हैं; सामान्य व्यू मूल लेआउट लौटाता है। PCB कैनवास में हल्का ग्रे बैकग्राउंड और स्पष्ट कंट्रास्ट वाले घटक, पिन तथा कनेक्शन हाइलाइट हैं।

घटक लेबल डिफ़ॉल्ट Auto में समग्र दृश्य पर छिपते हैं; ज़ूम करने पर बिना ओवरलैप वाले लेबल दिखते हैं। Always/Off से सभी लेबल दिखा या छिपा सकते हैं; hovered या चुने घटक का नाम पढ़ने योग्य रहता है। ज़ूम के साथ बढ़ने के बजाय टेक्स्ट अपना स्क्रीन आकार रखता है। बोर्ड खुलने पर उपलब्ध जगह में फिट होता है; विंडो आकार बदलने पर उपयोगकर्ता का ज़ूम सुरक्षित रहता है।

वैकल्पिक नेटिव PySide6 `QWidget` संदर्भ इंटरफ़ेस के PCB मॉड्यूल में सीधे जुड़ा है; अन्य Python ऐप में भी उपयोग हो सकता है। Browser, HTML server या FlexBV नहीं चाहिए। `.[board-ui]` XZZ और PySide6 Essentials देता है; PDF सहित `.[boards,board-ui]` लगाएँ। Basic catalog/`BoardModel` Qt import नहीं करते। Controls अंग्रेज़ी/तुर्की में हैं; 12 catalog languages अलग दायरा है।

Minimal Debian/Ubuntu को `libegl1`, `libopengl0` चाहिए। `QT_QPA_PLATFORM=offscreen` headless tests के लिए है; interactive host को display चाहिए। Host `QApplication`, window और layout रखता है। Import window/event loop नहीं खोलता। `load_file` explicit और synchronous है; बड़ी file GUI रोक सकती है। पहले parse होने से invalid file पुराना board नहीं हटाती। Host errors संभाले और आकार मिलने पर `fit_board()` बुलाए। QWidget काम GUI thread पर करें; EXE packaging जाँची नहीं।

Component label क्लिक से component और उसके अलग nets चुने जाते हैं; body अलग nets को short नहीं मानती। Pin या detail-list pin क्लिक exact net चुनता है; संबंधित pins/labels highlight होते हैं और dashed links साझा net बताते हैं। Search reference, stored label और net name देखती है; duplicate names अलग IDs हैं। अधिकतम 100 results और total count दिखते हैं।

Numeric source layers अलग toggle करें; numbers verified front/back नहीं। Pin layer/side अज्ञात होने से pins दिखते रहते हैं। खाली जगह drag से pan, wheel से zoom; fit/clear उपलब्ध, selection zoom नहीं बदलता। Logical links बंद कर सकते हैं।

API: `select_component(component_id)`, `select_pin("pin:0")`, `select_net(net_id)`, `set_layer_visible(layer_id, bool)`। IDs वर्तमान file तक सीमित हैं। Net 0 और unresolved nets में अनुमानित links नहीं। `BoardModel` Qt के बिना चलता है; links में source/target pin और exact net IDs हैं, recovered copper paths नहीं। Coordinates सुरक्षित हैं; label वास्तविक pins के औसत पर है, बिना pins कोई काल्पनिक स्थान नहीं। Side/mirroring/via/annotations की [reader सीमाएँ](board-documents.hi.md) लागू हैं।

Synthetic tests actual offscreen clicks, layers, search/details, reload, invalid input, duplicate names और distinct/unassigned nets जाँचते हैं। Local IMU 805 pins/8 layers और Mavic 3 11,898 pins/14 layers load हुए; स्रोत बदले नहीं। ये electrical correctness, revision compatibility, पूरा app या EXE प्रमाणित नहीं करते।

## कमांड और API उदाहरण

```bash
python -m pip install ".[board-ui]"
```

```python
from drone_service.board_widget import BoardWidget

# The host already owns QApplication, its main window and layout.
viewer = BoardWidget(parent=your_panel, language="tr")
your_layout.addWidget(viewer)
viewer.load_file("local-boards/board.pcb")
viewer.selection_changed.connect(handle_board_selection)
```

```python
from drone_service.board_model import BoardModel

model = BoardModel.from_file("local-boards/board.pcb")
print(model.layers)
result = model.search("GND")
net = next(item for item in result["items"] if item["kind"] == "net")
selection = model.select_net(net["id"])
print(selection["component_ids"], selection["links"])
```

PCB अब Assembly (घटक लेआउट) दृश्य में खुलता है: स्रोत की घटक-आकृति रेखाएँ/चाप, दर्ज आकार/घुमाव वाले समर्थित गोल/आयताकार पैड और उपलब्ध बंद layer-28 बोर्ड सीमा दिखाई जाती है। Routing संख्यात्मक स्रोत लेयर पथ दिखाता है। असमर्थित पैड आकार छोटा स्क्रीन चिह्न रहते हैं। मूल निर्देशांक और टूटी रेखा वाले तार्किक नेट संबंध बने रहते हैं; फ़ोटो, घटक मान/BOM या आगे/पीछे की पहचान अनुमानित नहीं होती। व्यूअर कंट्रोल अंग्रेज़ी/तुर्की में ही हैं।

बाएँ/दाएँ घुमाना PCB दृश्य को 90° घुमाकर फ़िट करता है; फ़िट चुना कोण रखता है। स्रोत निर्देशांक और नेट संबंध नहीं बदलते। Assembly/Routing बदलने पर घुमाव बना रहता है; नया PCB सफलतापूर्वक खुलने पर 0° हो जाता है।
