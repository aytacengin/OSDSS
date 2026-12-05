# 参考界面与实验性服务

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Python/PySide6 界面提供 **12 种界面语言、四个无人机配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。

![灰色与青绿色参考界面](preview-zh.png)

服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 WM231/WM232/WM162/WA140 读取、计数、列出、备份参数及写入支持的数值参数；并对 WM162 执行云台回中。这些操作具有实验性质；OSDSS 尚无机型/固件组合经过实机验证。

WM231、WM232、WM162 和 WA140 可在运动确认后调用实验性经典 Joint/Linear 校准。最终结果仅表示观察已完成，并非校准已验证；目前缺少校准成功结束的终态证据。

Python 源码提供 WM231/WM232/WM162/WA140 的常规固件传输引擎，分别报告传输/安装/版本结果。22 项离线测试不代表实机验证。此次更新尚未将其接入内嵌固件界面。

启动时不连接硬件。打开服务控件，选择串口或 LibUSB，搜索设备并明确选择端点。写参数需要当前值及写入确认；云台回中需要运动确认。每次操作使用现有 CLI 调度器，并关闭连接。后端/协议错误消息仍为英语。

电路板模块可打开本地可点击 PCB 组件。控件支持英语/土耳其语；其他界面语言使用英语 PCB 控件。机型/语言/模块选择、详情查看及会话日志同样可用。

克隆或下载仓库，在根目录运行；Python wheel 包不包含此示例：

```bash
python -m pip install ".[board-ui,transport]"
python examples/reference-ui/main.py --language zh
```

默认语言为 `tr`。添加 `--demo` 可禁用设备服务操作并使用演示会话。窗口和 `--language` 支持：`en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`。

使用同一套 Qt 组件和代码保存预览。字体、操作系统及 DPI 可能造成细微差异：

```bash
python examples/reference-ui/main.py --screenshot reference-ui-zh.png --language zh
```

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

已提供校准固件目录及登记/下载引擎；初始目录为空。此次更新不宣称已实现内嵌刷写流程。 [校准固件目录](../../assets/gimbal-calibration-firmware/README.zh.md).

尚未发布维修 EXE。完整覆盖 11 个模块的维修应用仍需补充服务引擎及集成。

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)
