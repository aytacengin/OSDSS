# 电路板资料库

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

三个 Phantom 3 Professional KiCad 布局分别对应中央电调板、飞控板和云台上板。选择元件或焊盘即可查看对应网络。 [来源](https://github.com/o-gs/dji-hardware-schematics/tree/902279deb1b3cce274eb6b09b6e64cebd5117484)

随附集合包含 **51 个未修改文件：32 个 PCB、19 个 PDF，共 85,100,331 字节**。全部 51 个文件均已使用实际解析器读取。原始文件夹路径及逐文件 SHA-256 保留在 [manifest.json](manifest.json) 中。

打开 PCB 模块，选择机型，然后在 PCB 或 PDF 标签页中选择文件。若已连接配置不能唯一对应某个集合，初始机型为空，PCB 标签页不列出文件。已连接配置只关联一个集合时，可预选该集合。之后的设备检测更新不会覆盖用户的选择。

机型列表使用清单中每个 `model_label` 的易读飞行器名称，原始文件夹路径保持不变。列表同时按机型和文档类型筛选。某类型无文件时显示空列表提示；切换机型或标签页会清除先前文档，不会自动打开文件。

需要时无需选择库中项目即可打开本地 PCB/PDF：会切换到对应标签页，并将来源标为本地文件。PDF 保留上一页/下一页控制。库控件支持 12 种语言，底层 PCB 组件控件仍仅支持英语/土耳其语。

在应用的 PCB 模块中，成功打开文件后会隐藏文件列表，为文档腾出空间。“文件”可显示或隐藏列表；切换机型或 PCB/PDF 标签页会重新显示列表。“展开视图”隐藏主顶部栏、服务菜单和通用标题。电路板机型/类型控件、“文件”和“恢复视图”按钮及 coder 页脚保持可见；“恢复视图”返回普通布局。PCB 画布采用浅灰背景，以及对比清晰的元件、引脚和连接高亮。

机型选择仅是文档筛选，不改变物理设备的服务配置。显示名称采用易读的飞行器机型名称；来源文件夹名称和机型识别依据保留在清单中。解读图纸前请核对电路板版本。

维护者将原始 `DJI 4P IMU` PCB/PDF 文件对识别为 **DJI Phantom 4 Pro — IMU (P02073.05)**。清单记录 `source_model_label`、`model_basis: maintainer_identified`、`board_code: P02073.05`，以及用于文档筛选的 `phantom-4-professional` 关联。原始路径、文件名和 SHA-256 均未改变。

PCB/PDF 文件包含在仓库及源码 ZIP 中。打开下方集合文件夹即可访问单个文件。不包含外部查看器 EXE，也不需要 FlexBV。

| 集合 | PCB | PDF |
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

[PCB/PDF](../../docs/board-documents.zh.md) · [BoardWidget](../../docs/pcb-widget.zh.md)
