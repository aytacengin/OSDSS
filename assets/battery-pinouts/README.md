# Battery pinout references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

Original OSDSS drawings show the labelled contacts from left to right, looking at the battery with the connector at the top. Check the exact battery revision before wiring.

| Model | Contacts, left to right |
| --- | --- |
| [DJI Mavic 2 Pro / Zoom](mavic-2-pro-zoom.png) | <bdi dir="ltr">+ · + · + · + · SDA · SCL · GND · GND · GND · GND</bdi> |
| [DJI Mavic Air](mavic-air.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Air 2](mavic-air-2.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Mini 2](mini-2.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |
| [DJI Mavic Mini](mavic-mini.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |

## CP2112 connection overview

![CP2112 connection overview](cp2112-connection.svg)

The original OSDSS diagram shows USB → CP2112 and the SDA/SCL/GND signal connections. It is a schematic illustration, not a photograph or physical pin-order drawing. Verify actual pins against the adapter labels and the battery-specific diagram. The logic/pull-up level must suit the battery; built-in pull-ups on the Silicon Labs evaluation board must not be assumed on every adapter. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

The connection guide also offers eight battery variants with manufacturer-source links, nominal voltage and charging-voltage limits. These are specifications, not external power-supply settings. Every external-supply value remains unverified (`null`); the Mini 2 source discrepancy is recorded explicitly. Match the exact battery label and revision; do not apply a listed charging limit directly to the terminals. [battery-specs.json](battery-specs.json).
