# Board library

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

Three Phantom 3 Professional KiCad layouts cover the central ESC board, flight controller and upper gimbal board. Select a component or a pad to inspect its net. [Source](https://github.com/o-gs/dji-hardware-schematics/tree/902279deb1b3cce274eb6b09b6e64cebd5117484)

The supplied collection contains **51 unchanged files: 32 PCB and 19 PDF, totaling 85,100,331 bytes**. All 51 were read with the real parser. Original folder paths and per-file SHA-256 values are preserved in [manifest.json](manifest.json).

Open the PCB module, select a model, then choose a file from the PCB or PDF tab. Without a uniquely matched connected profile, the initial model selection is empty and the PCB tab shows no files. A connected profile associated with exactly one collection can preselect it. A later detection update does not override the user’s selection.

The model list uses readable aircraft names from every manifest `model_label`; original folder paths remain unchanged. Model and document type jointly filter the list. A type with no files shows an empty-state message; changing the model or tab clears the previous document and does not open a file automatically.

Open a local PCB/PDF without a library selection if needed: the matching tab is selected and the source is marked Local file. PDF pages retain previous/next controls. Library controls have 12 languages; the underlying PCB widget controls remain English/Turkish.

In the application’s PCB module, successfully opening a file hides the file list to give the document more space. Files shows or hides the list; changing the model or PCB/PDF tab shows it again. Expand view hides the main top bar, service menu and general heading. The board model/type controls, Files and Restore view buttons, and coder footer remain visible; Restore view returns to the normal layout. The PCB canvas uses a light gray background with contrasting component, pin and connection highlights.

Model selection is only a document filter and does not change the physical service profile. Display names use readable aircraft model names; source folder names and the basis for model identification remain in the manifest. Check the board revision before interpreting a drawing.

The maintainer identified the original `DJI 4P IMU` PCB/PDF pair as **DJI Phantom 4 Pro — IMU (P02073.05)**. The manifest records `source_model_label`, `model_basis: maintainer_identified`, `board_code: P02073.05` and the `phantom-4-professional` association for document filtering. Original paths, filenames and SHA-256 values are unchanged.

The PCB/PDF files are included in the repository and its source ZIP. Open a collection folder below to access individual files. No external viewer EXE is included; FlexBV is not required.

| Collection | PCB | PDF |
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

[PCB/PDF](../../docs/board-documents.md) · [BoardWidget](../../docs/pcb-widget.md)
