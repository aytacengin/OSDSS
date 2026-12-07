# 电池引脚参考图

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

OSDSS 原创图按从左到右的顺序显示有标注的触点。正对电池，连接器位于上方。接线前请核对电池版本。

| 型号 | 触点（从左到右） |
| --- | --- |
| [DJI Mavic 2 Pro / Zoom](mavic-2-pro-zoom.png) | <bdi dir="ltr">+ · + · + · + · SDA · SCL · GND · GND · GND · GND</bdi> |
| [DJI Mavic Air](mavic-air.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Air 2](mavic-air-2.png) | <bdi dir="ltr">+ · + · + · + · SCL · SDA · GND · GND · GND · GND</bdi> |
| [DJI Mini 2](mini-2.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |
| [DJI Mavic Mini](mavic-mini.png) | <bdi dir="ltr">SCL · GND · + · + · GND · SDA</bdi> |

## CP2112 连接概览

![CP2112 连接概览](cp2112-connection.svg)

OSDSS 原创示意图显示 USB → CP2112 及 SDA/SCL/GND 信号连接。这是逻辑示意图，不是照片或实际引脚顺序图。请按适配器标签及电池专用图核对实际引脚。逻辑/上拉电平必须适合电池；不能假定所有适配器均具有 Silicon Labs 评估板的内置上拉电阻。 [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

连接指南还提供八种电池版本的制造商来源链接、标称电压及充电电压上限。这些是规格，不是外部电源设置。所有外部供电值仍未验证（`null`）；Mini 2 的来源差异已明确记录。请匹配准确的电池标签与版本，不要将列出的充电上限直接施加到端子。 [battery-specs.json](battery-specs.json).
