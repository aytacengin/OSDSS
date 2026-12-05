# Reference interface and experimental services

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

The Python/PySide6 interface has **12 UI languages, four aircraft profiles and 11 module groups**. It reads local profile metadata and now opens the existing normal-service backend. Not all module operations are implemented.


Windows x64 test build: [v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1). This alpha includes implemented services; the complete 11-module application still requires additional backends and integration.

Download the [Windows x64 ZIP](https://github.com/aytacengin/OSDSS/releases/download/v0.1.0-alpha.1/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip), extract the entire folder and open `OSDSS-Service-Test.exe`. Keep `_internal` and every accompanying file together. The package includes DLLs, `LICENSES/`, `application-source.zip` and `build-manifest.json`; `SHA256SUMS.txt` is available beside the release ZIP. OS device drivers remain separate.

![Gray and turquoise reference interface](preview-en.png)

The service panel can read the aircraft model, read camera serial numbers for Air 2/Air 2S, read/count/list/back up parameters and write supported numeric parameters for WM231/WM232/WM162/WA140, and center the WM162 gimbal. These operations are experimental; no model/firmware combination is hardware-verified in OSDSS.

Experimental classic Joint/Linear calibration is callable for WM231, WM232, WM162 and WA140 with motion confirmation. Its final result reports completed observation, not verified calibration; no terminal calibration-success evidence is available.

The embedded Firmware panel lists packages for the selected aircraft and ARB level, with Download and Flash actions. The normal transfer engine supports four experimental trial profiles (WM231/WM232/WM162/WA140) and reports transfer, installation and version verification separately. Offline tests do not establish hardware compatibility.

Startup does not connect to hardware. Open the service controls, choose serial or LibUSB, discover devices and explicitly select an endpoint. Parameter writes require the current value and write confirmation; gimbal centering requires motion confirmation. Each operation uses the existing CLI dispatcher and closes its connection. Technical logs retain their source language.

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

The calibration-firmware catalog is initially empty, so there are no package rows to download or flash yet. Refreshing the catalog and downloading files are explicit actions. Downloads verify exact size and SHA-256; Flash also requires explicit device selection and confirmation that the model and ARB match. ARB is not read automatically. [Calibration firmware catalog](../../assets/gimbal-calibration-firmware/README.md).

Before transfer, the runtime reads and checks the actual aircraft model. Transfer completion alone is not success: transfer, installation and version-verification evidence remain separate. In `--demo`, Firmware shows local operation metadata instead of this panel and performs no network/device action.

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

Build the same Windows x64 test package from the repository root with Python 3.11:

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

Output: `.test-output/windows-release/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip`. `--prepare-only` prepares metadata/licenses; it does not produce an EXE.
