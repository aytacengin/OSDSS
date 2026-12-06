# 电池引脚参考图

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/battery-pinouts/README.ar.md)

</div>

从所提供的 BatteryKiller 参考程序中提取的五张原始 PNG 引脚图。请使用下列链接打开或下载对应机型的图片。

| 机型 | PNG | 大小（字节） | 原始来源标题 |
| --- | --- | ---: | --- |
| DJI Mavic 2 Pro / Zoom | [打开 / 下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-2-pro-zoom.png) | 200233 | `Mavic 2 pro/zoom` |
| DJI Mavic Air | [打开 / 下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air.png) | 204379 | `Mavic Air 1` |
| DJI Air 2 | [打开 / 下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-air-2.png) | 201061 | `Mavic Air 2` |
| DJI Mini 2 | [打开 / 下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mini-2.png) | 168149 | `Mavic 2 mini` |
| DJI Mavic Mini | [打开 / 下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/battery-pinouts/mavic-mini.png) | 259639 | `Mavic 1 mini` |

[manifest.json](manifest.json) 记录各图片的大小、SHA-256、原始托管资源项、来源可执行文件散列，以及来源界面中的标签页/控件关联。PNG 数据流在两个参考可执行文件中逐字节相同，提取时未重新编码。

易读机型名称按项目目录规范化，原始来源标题保留于上表。“Mavic 2 mini”显示为 DJI Mini 2，“Mavic 1 mini”显示为 DJI Mavic Mini。

机型/配置关联仅用于识别来源图片，不代表已验证所有电池版本的兼容性或成功的硬件通信。本文件夹包含参考图片、文档及元数据，不含可执行文件、DLL 或电池控制流程。

## CP2112 连接概览

![CP2112 连接概览](cp2112-connection.svg)

OSDSS 原创示意图显示 USB → CP2112 及 SDA/SCL/GND 信号连接。这是逻辑示意图，不是照片或实际引脚顺序图。请按适配器标签及电池专用图核对实际引脚。逻辑/上拉电平必须适合电池；不能假定所有适配器均具有 Silicon Labs 评估板的内置上拉电阻。 [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

连接指南还提供八种电池版本的制造商来源链接、标称电压及充电电压上限。这些是规格，不是外部电源设置。所有外部供电值仍未验证（`null`）；Mini 2 的来源差异已明确记录。请匹配准确的电池标签与版本，不要将列出的充电上限直接施加到端子。 [battery-specs.json](battery-specs.json).
