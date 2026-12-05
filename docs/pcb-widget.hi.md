# Python में जोड़ा जा सकने वाला PCB घटक

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.zh.md) · **हिन्दी** · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.ar.md)

</div>

वैकल्पिक native PySide6 `QWidget` भविष्य के host interface का हिस्सा है, पूरा app या EXE नहीं। Browser, HTML server या FlexBV नहीं चाहिए। `.[board-ui]` XZZ और PySide6 Essentials देता है; PDF सहित `.[boards,board-ui]` लगाएँ। Basic catalog/`BoardModel` Qt import नहीं करते। Controls अंग्रेज़ी/तुर्की में हैं; 12 catalog languages अलग दायरा है।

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
