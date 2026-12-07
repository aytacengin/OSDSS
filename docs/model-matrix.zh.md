# DJI 机型与校准参考

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.ar.md)

</div>

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。点击一次“标准云台校准”即可依次执行两个阶段。窗口以百分比显示进度。飞行器确认完成后，点击“完成”即可关闭窗口。

当前机型的云台菜单中，第一张卡片用于启动标准或高级云台校准。下方的错误代码卡片随机型变化。除 Spark、Mavic Pro 和 Mavic Air 外，目录中的所有机型均显示 40021。使用标准校准的机型显示 40011（Spark 除外）。以下 15 款机型显示合并的 10016 / 10017 相机错误卡片 — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

指南列出的 18 款机型可使用高级校准。启动本地遥控器中继 `127.0.0.1:40007`，然后按照姿态提示操作。Spark 使用常规校准。 [高级校准指南](advanced-gimbal.zh.md)。

来源报告 WM265E 在 2026-09-03 Joint Coarse 维修成功，但缺准确固件/已审原始日志；WA151 在 2026-09-04 yaw 未居中，试验失败。此结果不自动适用于 Android 或其他固件。

| 机型 / 配置 | 代码 | Android 高级校准 | 桌面高级校准 | 工厂模式 | 固件更新 |
| --- | --- | --- | --- | --- | --- |
| [DJI Agras MG-1](../src/drone_service/profiles/agras-mg-1.json) | `MG1` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Agras MG-1S](../src/drone_service/profiles/agras-mg-1s.json) | `MG1S` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Air 2](../src/drone_service/profiles/mavic-air-2.json) | `WM231` | 已识别；共享流程 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Air 2S](../src/drone_service/profiles/air-2s.json) | `WM232` | 已识别；共享流程 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Air 3](../src/drone_service/profiles/air-3.json) | `WA233` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Air 3S](../src/drone_service/profiles/air-3s.json) | `WA234` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Avata](../src/drone_service/profiles/avata.json) | `WM169` | 未列出 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Avata 2](../src/drone_service/profiles/avata-2.json) | `WA520` | 未列出 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Avata 360](../src/drone_service/profiles/avata-360.json) | `WA530` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI FPV](../src/drone_service/profiles/fpv.json) | `WM170` | 未列出 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Flip](../src/drone_service/profiles/flip.json) | `WA141` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Inspire 1](../src/drone_service/profiles/inspire-1.json) | `WM600` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Inspire 1 Pro](../src/drone_service/profiles/inspire-1-pro.json) | `WM610` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Inspire 2](../src/drone_service/profiles/inspire-2.json) | `WM620` | 未列出 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Inspire 3](../src/drone_service/profiles/inspire-3.json) | `WM630` | 未列出 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Lito 1](../src/drone_service/profiles/lito-1.json) | `WA152` | 已识别；共享流程 | 无注册记录 | 项目记录标注支持 | 无映射 |
| [DJI Lito X1](../src/drone_service/profiles/lito-x1.json) | `WA151` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Matrice 100](../src/drone_service/profiles/matrice-100.json) | `MAT100` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Matrice 200](../src/drone_service/profiles/matrice-200.json) | `MAT200` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Matrice 4T](../src/drone_service/profiles/matrice-4t.json) | `WA345T` | — | — | 项目记录标注支持 | — |
| [DJI Matrice 600](../src/drone_service/profiles/matrice-600.json) | `MAT600` | 未列出 | 启用：DevMode | 来源启用 | 无映射 |
| [DJI Mavic 2](../src/drone_service/profiles/mavic-2.json) | `WM240` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mavic 2 Enterprise](../src/drone_service/profiles/mavic-2-enterprise.json) | `WM245` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mavic 2 Enterprise (RTK)](../src/drone_service/profiles/mavic-2-enterprise-rtk.json) | `WM247` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mavic 2 Enterprise Dual](../src/drone_service/profiles/mavic-2-enterprise-dual.json) | `WM246` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mavic 3](../src/drone_service/profiles/mavic-3.json) | `WM260` | 已识别；共享流程 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 3 Classic](../src/drone_service/profiles/mavic-3-classic.json) | `WM2605` | 已识别；共享流程 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 3 Enterprise](../src/drone_service/profiles/mavic-3-enterprise.json) | `WM265E` | 未列出 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 3 Multispectral](../src/drone_service/profiles/mavic-3-multispectral.json) | `WM265M` | 未列出 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 3 Pro](../src/drone_service/profiles/mavic-3-pro.json) | `WM261` | 已识别；共享流程 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 3 Thermal](../src/drone_service/profiles/mavic-3-thermal.json) | `WM265T` | 未列出 | 启用：Joint Coarse | 来源启用 | 路径已定义 |
| [DJI Mavic 4 Pro](../src/drone_service/profiles/mavic-4-pro.json) | `WA341` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Mavic Air](../src/drone_service/profiles/mavic-air.json) | `WM230` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mavic Mini](../src/drone_service/profiles/mavic-mini.json) | `WM160` | 已识别；共享流程 | 启用：DevMode | 来源禁用 | 路径已定义 |
| [DJI Mavic Pro](../src/drone_service/profiles/mavic-pro.json) | `WM220` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |
| [DJI Mini 2](../src/drone_service/profiles/mini-2.json) | `WM161` | 已识别；共享流程 | 启用：DevMode | 来源禁用 | 路径已定义 |
| [DJI Mini 2 SE](../src/drone_service/profiles/mini-2-se.json) | `WM1615` | 已识别；共享流程 | 启用：DevMode | 来源禁用 | 路径已定义 |
| [DJI Mini 3](../src/drone_service/profiles/mini-3.json) | `WM163` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Mini 3 Pro](../src/drone_service/profiles/mini-3-pro.json) | `WM162` | 已识别；共享流程 | 禁用：DevTool | 来源启用 | 路径已定义 |
| [DJI Mini 4 Pro](../src/drone_service/profiles/mini-4-pro.json) | `WA140` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k.json) | `WA1617` | 未列出 | 启用：DevMode | 来源禁用 | 路径已定义 |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k-wm1617.json) | `WM1617` | 已识别；共享流程 | 无注册记录 | 项目记录标注不支持 | 无映射 |
| [DJI Mini 5 Pro](../src/drone_service/profiles/mini-5-pro.json) | `WA150` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Mini SE](../src/drone_service/profiles/mini-se.json) | `WM1605` | 已识别；共享流程 | 启用：DevMode | 来源禁用 | 路径已定义 |
| [DJI Neo](../src/drone_service/profiles/neo.json) | `WA521` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Neo 2](../src/drone_service/profiles/neo-2.json) | `WA020` | 已识别；共享流程 | 启用：DevMode | 来源启用 | 路径已定义 |
| [DJI Phantom 3 4K](../src/drone_service/profiles/phantom-3-4k.json) | `WM325` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced-p3s.json) | `P3S` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced.json) | `WM322` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional-p3x.json) | `P3X` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional.json) | `WM323` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard-p3c.json) | `P3C` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard.json) | `WM321` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 Advanced](../src/drone_service/profiles/phantom-4-advanced.json) | `WM332` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 Multispectral](../src/drone_service/profiles/phantom-4-multispectral.json) | `WM336` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 Pro 2.0](../src/drone_service/profiles/phantom-4-pro-2-0.json) | `WM335` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 Professional](../src/drone_service/profiles/phantom-4-professional.json) | `WM331` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 RTK](../src/drone_service/profiles/phantom-4-rtk.json) | `WM334` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Phantom 4 Standard](../src/drone_service/profiles/phantom-4-standard.json) | `WM330` | 未列出 | 启用：DevMode | 来源启用 | USB 路径禁用 |
| [DJI Spark](../src/drone_service/profiles/spark.json) | `WM100` / `WM100A` | 未列出 | 禁用：DevTool | 来源禁用 | 路径已定义 |

Air 2/WM231、Air 2S/WM232、Mini 3 Pro/WM162：桌面禁用，Android 已识别且共享流程。Mini 4K 的 WA1617/WM1617 不自动合并。Lito 1/WA152 仅 Android 注册。Mavic 3 Cine 仅家族集合，无独立配置。工厂/固件栏是来源状态；USB 禁用不等于所有更新方式不可用。路径、hash 与定位见[参考目录](../src/drone_service/reference_catalog.json)和[校准说明](advanced-gimbal.zh.md)。
