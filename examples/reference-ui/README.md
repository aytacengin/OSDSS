# Reference interface and experimental services

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

The Python/PySide6 interface has **12 UI languages, four aircraft profiles and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented.

![Gray and turquoise reference interface](preview-en.png)

The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for WM231/WM232/WM162/WA140, and center the WM162 gimbal. These operations are experimental; no model/firmware combination is hardware-verified in OSDSS.

Experimental classic Joint/Linear calibration is callable for WM231, WM232, WM162 and WA140 with motion confirmation. Its final result reports completed observation, not verified calibration; no terminal calibration-success evidence is available.

A normal firmware-transfer engine is available in Python source for WM231/WM232/WM162/WA140, with separate transfer/install/version results. Its 22 offline tests are not hardware verification. It is not connected to an embedded firmware UI in this update.

Startup does not connect to hardware. Open the service controls, choose serial or LibUSB, discover devices and explicitly select an endpoint. Parameter writes require the current value and write confirmation; gimbal centering requires motion confirmation. Each operation uses the existing CLI dispatcher and closes its connection. Backend/protocol error messages remain English.

The board module opens the local clickable PCB widget. Its controls support English/Turkish; other interface languages use English PCB controls. Model/language/module selection, inspection and the session log also work.

Clone or download the repository and run from its root; the example is not included in the Python wheel:

```bash
python -m pip install ".[board-ui,transport]"
python examples/reference-ui/main.py --language en
```

The default language is `tr`. Add `--demo` to disable device service actions and use the sample session. The window and `--language` support `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`.

Save a preview with the same Qt widgets and code. Fonts, operating system and DPI may cause small differences:

```bash
python examples/reference-ui/main.py --screenshot reference-ui-en.png --language en
```

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

The calibration-firmware catalog and registration/download backend are available; the initial catalog is empty. No embedded flashing workflow is claimed in this update. [Calibration firmware catalog](../../assets/gimbal-calibration-firmware/README.md).

No service EXE has been published. The complete 11-module service application still requires additional backends and integration.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)
