# 板图与 PCB 参考

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/board-documents.ar.md)

</div>

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 48 个随附文件（29 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](../assets/board-library/README.zh.md)

读取本地 XZZPCB V1.0 boardview 和 PDF，无需 FlexBV、Android、界面或设备连接。文件名/型号/修订提示与内容解析分开。`.[boards]` 安装格式解码、PDFium 和 PNG 依赖；基本目录无运行依赖。[第三方说明](../THIRD_PARTY_NOTICES.zh.md)。

`board-index` 搜索文件名，排除可执行文件并报告相对路径；不上传、修改文档或启动查看器。`board-read` JSON 包含组件、引脚名称/坐标、net ID/名称、测试点、SHA-256、计数、覆盖范围和警告。`--geometry` 添加支持的线/弧。查询返回匹配及关联记录；计数/覆盖描述原文件，`selection` 描述过滤结果。

`.pcb` 不是统一格式，未知头部/布局会被拒绝。坐标保留源坐标系，单位 mil。正反面、镜像、分板配对未知；标签不等于已验证 BOM。过孔、内嵌图像及注释尾部未完整解码，不编造缺失字段。

`board-render` 输出静态 SVG，可高亮查询而不改变比例；所有已解析层叠加。引脚/线条是显示符号，不是制造尺寸；不推断缺失线路、焊盘尺寸或组件外形。SVG 不是电路原理图或交互查看器，不覆盖现有输出。

PDF 页码从 1 开始；PNG 不覆盖文件，大页可减小比例。提取文字不是 OCR，也不推断电气连通；纯图像 PDF 即使无文本仍可渲染。使用 [PDFium API](https://pypdfium2.readthedocs.io/en/stable/python_api.html)。可选[原生 PCB 组件](pcb-widget.zh.md)另提供点击、共同 net 和层控制。

2026-12-05 检查：29 个 PCB 共解析 51,204 个组件记录、170,779 个引脚和 28,137 个 net；非零 pin-net ID 在各文件内解析成功。重复板文件可能重复计数同一实体。19 个单页 PDF 全部读取并导出 PNG，18 个没有可提取文本；原文件未改。它只验证该集合的解析/渲染，不证明通用支持或原图正确。公开测试使用合成文件。

PDF 可能是照片、维修笔记或原理图；boardview 并不自动成为原理图。型号、板号、硬件修订、文档种类、作者/来源、许可与分发权需单独审查，不以相近型号代替未确认修订。提供的集合已包含在 `assets/board-library` 中，保留文件哈希及原文件夹标签。不包含外部查看器 EXE；用户也可读取自己的本地集合。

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
