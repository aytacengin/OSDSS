# 板图与 PCB 参考

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 51 个随附文件（32 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](../assets/board-library/README.zh.md)

在应用的 PCB 模块中，成功打开文件后会隐藏文件列表，为文档腾出空间。“文件”可显示或隐藏列表；切换机型或 PCB/PDF 标签页会重新显示列表。“展开视图”隐藏主顶部栏、服务菜单和通用标题。电路板机型/类型控件、“文件”和“恢复视图”按钮及 coder 页脚保持可见；“恢复视图”返回普通布局。PCB 画布采用浅灰背景，以及对比清晰的元件、引脚和连接高亮。

维护者将原始 `DJI 4P IMU` PCB/PDF 文件对识别为 **DJI Phantom 4 Pro — IMU (P02073.05)**。清单记录 `source_model_label`、`model_basis: maintainer_identified`、`board_code: P02073.05`，以及用于文档筛选的 `phantom-4-professional` 关联。原始路径、文件名和 SHA-256 均未改变。

读取本地 XZZPCB V1.0 boardview 和 PDF，无需 FlexBV、Android、界面或设备连接。文件名/型号/修订提示与内容解析分开。`.[boards]` 安装格式解码、PDFium 和 PNG 依赖；基本目录无运行依赖。[第三方说明](../THIRD_PARTY_NOTICES.zh.md)。

`board-index` 搜索文件名，排除可执行文件并报告相对路径；不上传、修改文档或启动查看器。`board-read` JSON 包含组件、引脚名称/坐标、net ID/名称、测试点、SHA-256、计数、覆盖范围和警告。`--geometry` 添加支持的线/弧。查询返回匹配及关联记录；计数/覆盖描述原文件，`selection` 描述过滤结果。

`.pcb` 不是统一格式，未知头部/布局会被拒绝。坐标保留源坐标系，单位 mil。正反面、镜像、分板配对未知；标签不等于已验证 BOM。过孔、内嵌图像及注释尾部未完整解码，不编造缺失字段。

`board-render` 输出静态 SVG，可高亮查询而不改变比例；所有已解析层叠加。引脚/线条是显示符号，不是制造尺寸；不推断缺失线路、焊盘尺寸或组件外形。SVG 不是电路原理图或交互查看器，不覆盖现有输出。

PDF 页码从 1 开始；PNG 不覆盖文件，大页可减小比例。提取文字不是 OCR，也不推断电气连通；纯图像 PDF 即使无文本仍可渲染。使用 [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html)。可选[原生 PCB 组件](pcb-widget.zh.md)另提供点击、共同 net 和层控制。

2026-12-05 检查：29 个 PCB 共解析 51,204 个组件记录、170,779 个引脚和 28,137 个 net；非零 pin-net ID 在各文件内解析成功。重复板文件可能重复计数同一实体。19 个单页 PDF 全部读取并导出 PNG，18 个没有可提取文本；原文件未改。它只验证该集合的解析/渲染，不证明通用支持或原图正确。公开测试使用合成文件。

随附集合位于 `assets/board-library`，文件散列及原始文件夹路径保持不变。库中显示易读的飞行器机型名称，包括维护者识别的 Phantom 4 Pro IMU。未包含外部查看器 EXE。用户也可读取自己的本地集合。

## 命令与 API 示例

```bash
python -m pip install ".[boards]"
```

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

```bash
python -m drone_service board-read "my-boards/board.pcb"
python -m drone_service board-read "my-boards/board.pcb" --query GND
python -m drone_service board-read "my-boards/board.pcb" --geometry
```

```python
from drone_service.board_reader import read_board, search_board

board = read_board("my-boards/board.pcb")
print(board["counts"])
matches = search_board(board, "GND", limit=20)
print(matches["counts"], matches["truncated"])
```

```bash
python -m drone_service board-render "my-boards/board.pcb" "board-preview.svg" --query GND
```

```bash
python -m drone_service board-read "my-boards/board.pdf" --page 1
python -m drone_service board-read "my-boards/board.pdf" --page 1 --query R1
python -m drone_service board-render "my-boards/board.pdf" "preview.png" --page 1 --scale 2
```

PCB 默认使用 Assembly（元件布局）视图，绘制来源元件外形直线/圆弧、支持的圆形/矩形焊盘及其记录的尺寸/旋转，并在存在时绘制第 28 层闭合板框。Routing（走线）显示数字来源图层路径。不支持的焊盘形状保留小型屏幕标记。原始坐标和虚线逻辑网络连接保持不变；不推断照片、元件值/BOM 或正反面身份。查看器控件仍为英语/土耳其语。

向左/向右旋转将 PCB 视图旋转 90° 并适应窗口；适应窗口保留所选角度。来源坐标与网络关系不变。Assembly/Routing 切换保留旋转；成功打开新 PCB 后重置为 0°。
