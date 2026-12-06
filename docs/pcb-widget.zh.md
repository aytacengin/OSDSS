# 可嵌入 Python 的 PCB 组件

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/pcb-widget.ar.md)

</div>

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 48 个随附文件（29 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](../assets/board-library/README.zh.md)

在应用的 PCB 模块中，成功打开文件后会隐藏文件列表，为文档腾出空间。“文件”可显示或隐藏列表；切换机型或 PCB/PDF 标签页会重新显示列表。“展开视图”隐藏主顶部栏、服务菜单和通用标题。电路板机型/类型控件、“文件”和“恢复视图”按钮及 coder 页脚保持可见；“恢复视图”返回普通布局。PCB 画布采用浅灰背景，以及对比清晰的元件、引脚和连接高亮。

元件标签默认采用 Auto：总览时隐藏，放大后显示不重叠的标签。Always/Off 可显示或隐藏所有标签；悬停或选中元件的名称仍可读。文字保持屏幕显示大小，不随缩放变大。打开电路板时自动适配可用区域；调整窗口大小会保留用户选择的缩放。

可选原生 PySide6 `QWidget` 已直接嵌入参考界面的 PCB 模块，也可在其他 Python 宿主中复用；无需浏览器、HTML 服务器或 FlexBV。`.[board-ui]` 安装 XZZ 与 PySide6 Essentials，PDF 另用 `.[boards,board-ui]`。基本目录和 `BoardModel` 不导入 Qt。控件仅英语/土耳其语，不能等同于十二语言目录。

精简 Debian/Ubuntu 需 `libegl1` 和 `libopengl0`。`QT_QPA_PLATFORM=offscreen` 仅用于无头测试，真实交互仍需显示环境。宿主持有 `QApplication`、窗口和布局；导入不启动窗口或事件循环。`load_file` 显式同步加载，大文件可暂时阻塞 GUI。先解析再替换，因此无效输入保留旧板。宿主处理错误，在布局有尺寸后调用 `fit_board()`；QWidget 操作属于 GUI 线程。EXE 打包未验证。

点击组件标签选择组件及其各 net，不把组件视为把不同 net 短接。点击引脚或详情中的引脚只选准确 net，高亮关联引脚/标签，虚线表示共同 net。搜索组件引用、存储标签或 net 名，同名仍保持独立 ID；最多显示 100 项及总数。

数字源层可单独切换，但层号不是已验证正反面。引脚层/面未知，因此始终可见。拖空白处平移，滚轮缩放，可适配/清除，选择不重置缩放；可关闭逻辑连线。

API：`select_component(component_id)`, `select_pin("pin:0")`, `select_net(net_id)`, `set_layer_visible(layer_id, bool)`。ID 仅对当前文件有效；net 0 和未解析 net 不生成推测连线。`BoardModel` 可脱离 Qt；连线包含源/目标 pin ID 与准确 net ID，不是恢复的铜走线。坐标保留，标签放在实际引脚平均位置，无引脚组件不编造位置。面、镜像、via 和注释保持[读取器限制](board-documents.zh.md)。

合成测试覆盖真实 offscreen 点击、层控制、搜索/详情、重新加载、无效输入、同名记录及不同/未分配 net。已加载本地 IMU 805 引脚/8 层和 Mavic 3 11,898 引脚/14 层；原文档未改。这不验证电气正确性、板修订兼容、完整应用或 EXE。

## 命令与 API 示例

```bash
python -m pip install ".[board-ui]"
```

```python
from drone_service.board_widget import BoardWidget

# The host already owns QApplication, its main window and layout.
viewer = BoardWidget(parent=your_panel, language="tr")
your_layout.addWidget(viewer)
viewer.load_file("local-boards/board.pcb")
viewer.selection_changed.connect(handle_board_selection)
```

```python
from drone_service.board_model import BoardModel

model = BoardModel.from_file("local-boards/board.pcb")
print(model.layers)
result = model.search("GND")
net = next(item for item in result["items"] if item["kind"] == "net")
selection = model.select_net(net["id"])
print(selection["component_ids"], selection["links"])
```

PCB 默认使用 Assembly（元件布局）视图，绘制来源元件外形直线/圆弧、支持的圆形/矩形焊盘及其记录的尺寸/旋转，并在存在时绘制第 28 层闭合板框。Routing（走线）显示数字来源图层路径。不支持的焊盘形状保留小型屏幕标记。原始坐标和虚线逻辑网络连接保持不变；不推断照片、元件值/BOM 或正反面身份。查看器控件仍为英语/土耳其语。

向左/向右旋转将 PCB 视图旋转 90° 并适应窗口；适应窗口保留所选角度。来源坐标与网络关系不变。Assembly/Routing 切换保留旋转；成功打开新 PCB 后重置为 0°。
