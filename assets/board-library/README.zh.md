# 电路板资料库

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/board-library/README.ar.md)

</div>

提供的集合包含 **48 个原样文件：29 个 PCB、19 个 PDF，共 82,277,594 字节**。全部 48 个文件均已用实际解析器读取。原文件夹标签和逐文件 SHA-256 保存在 [manifest.json](manifest.json)。

打开 PCB 模块，选择机型，然后在 PCB 或 PDF 标签页中选择文件。若已连接配置不能唯一对应某个集合，初始机型为空，PCB 标签页不列出文件。已连接配置只关联一个集合时，可预选该集合。之后的设备检测更新不会覆盖用户的选择。

机型列表包含清单中的全部 `model_label`，也包括未分配配置的集合，如 `DJI 4P IMU`。列表同时按机型和文档类型筛选。某类型无文件时显示空列表提示；切换机型或标签页会清除先前文档，不会自动打开文件。

需要时无需选择库中项目即可打开本地 PCB/PDF：会切换到对应标签页，并将来源标为本地文件。PDF 保留上一页/下一页控制。库控件支持 12 种语言，底层 PCB 组件控件仍仅支持英语/土耳其语。

机型选择仅是文档筛选，不改变物理设备的服务配置。文件夹名称表示来源集合，而非已验证的机型或电路板版本。配置关联是明确的文件夹名称映射；解读图纸前请核对电路板版本。

PCB/PDF 文件包含在仓库及源码 ZIP 中。打开下方集合文件夹即可访问单个文件。不包含外部查看器 EXE，也不需要 FlexBV。

| 集合 | PCB | PDF |
| --- | --- | --- |
| [DJI 4P IMU](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%204P%20IMU) | 1 | 1 |
| [DJI Mavic Air2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2) | 8 | 2 |
| [DJI Mavic Air2S](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air2S) | 2 | 1 |
| [DJI Mavic Air3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Air3) | 0 | 1 |
| [DJI Mavic Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic%20Pro) | 2 | 1 |
| [DJI Mavic2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic2) | 2 | 1 |
| [DJI Mavic3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3) | 5 | 4 |
| [DJI Mavic3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mavic3%20Pro) | 1 | 1 |
| [DJI Mini1](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini1) | 1 | 3 |
| [DJI Mini2](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini2) | 1 | 1 |
| [DJI Mini3](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3) | 1 | 1 |
| [DJI Mini3 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini3%20Pro) | 1 | 1 |
| [DJI Mini4 Pro](https://github.com/aytacengin/OSDSS/tree/main/assets/board-library/DJI%20Mini4%20Pro) | 4 | 1 |

[PCB/PDF](../../docs/board-documents.zh.md) · [BoardWidget](../../docs/pcb-widget.zh.md)
