# Battery pinout references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

Five original PNG pinout diagrams from the supplied BatteryKiller reference binaries. Use the links below to open or download the diagram for the indicated model.

| Model | PNG | Size (bytes) | Original source caption |
| --- | --- | ---: | --- |
| DJI Mavic 2 Pro / Zoom | [Open / download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-2-pro-zoom.png) | 200233 | `Mavic 2 pro/zoom` |
| DJI Mavic Air | [Open / download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air.png) | 204379 | `Mavic Air 1` |
| DJI Air 2 | [Open / download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air-2.png) | 201061 | `Mavic Air 2` |
| DJI Mini 2 | [Open / download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mini-2.png) | 168149 | `Mavic 2 mini` |
| DJI Mavic Mini | [Open / download](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-mini.png) | 259639 | `Mavic 1 mini` |

[manifest.json](manifest.json) records each image’s size, SHA-256, original managed-resource entry, source executable hashes and source UI tab/control association. The PNG streams match byte-for-byte in both supplied reference executables and were extracted without re-encoding.

Readable model names follow the project catalog; original source captions are preserved above. In particular, “Mavic 2 mini” is shown as DJI Mini 2, and “Mavic 1 mini” as DJI Mavic Mini.

Model/profile associations identify the source diagram only. They do not establish compatibility with every battery revision or successful hardware communication. This folder contains reference images and their documentation/metadata; no executable, DLL or battery-control workflow is included.

## CP2112 connection overview

![CP2112 connection overview](cp2112-connection.svg)

The original OSDSS diagram shows USB → CP2112 and the SDA/SCL/GND signal connections. It is a schematic illustration, not a photograph or physical pin-order drawing. Verify actual pins against the adapter labels and the battery-specific diagram. The logic/pull-up level must suit the battery; built-in pull-ups on the Silicon Labs evaluation board must not be assumed on every adapter. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

The connection guide also offers eight battery variants with manufacturer-source links, nominal voltage and charging-voltage limits. These are specifications, not external power-supply settings. Every external-supply value remains unverified (`null`); the Mini 2 source discrepancy is recorded explicitly. Match the exact battery label and revision; do not apply a listed charging limit directly to the terminals. [battery-specs.json](battery-specs.json).
