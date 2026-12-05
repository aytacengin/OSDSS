# 参考界面与实验性服务

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Python/PySide6 界面提供 **12 种界面语言、四个无人机配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。


Windows x64 测试版本：[v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1)。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。

下载 [Windows x64 ZIP](https://github.com/aytacengin/OSDSS/releases/download/v0.1.0-alpha.1/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip)，完整解压文件夹并打开 `OSDSS-Service-Test.exe`。保留 `_internal` 和所有配套文件在一起。包内包含 DLL、`LICENSES/`、`application-source.zip` 和 `build-manifest.json`；发布 ZIP 旁提供 `SHA256SUMS.txt`。操作系统设备驱动程序需另行具备。

![灰色与青绿色参考界面](preview-zh.png)

服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 WM231/WM232/WM162/WA140 读取、计数、列出、备份参数及写入支持的数值参数；并对 WM162 执行云台回中。这些操作具有实验性质；OSDSS 尚无机型/固件组合经过实机验证。

WM231、WM232、WM162 和 WA140 可在运动确认后调用实验性经典 Joint/Linear 校准。最终结果仅表示观察已完成，并非校准已验证；目前缺少校准成功结束的终态证据。

内嵌 Firmware 面板按所选无人机和 ARB 级别列出包，并提供下载和刷写操作。常规传输引擎涵盖四个实验性试用配置（WM231/WM232/WM162/WA140），分别报告传输、安装和版本验证结果。离线测试不证明硬件兼容性。

启动时不连接硬件。打开服务控件，选择串口或 LibUSB，搜索设备并明确选择端点。写参数需要当前值及写入确认；云台回中需要运动确认。每次操作使用现有 CLI 调度器，并关闭连接。技术日志保留其源语言。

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

校准固件目录初始为空，因此尚无可下载或刷写的包记录。刷新目录及下载均需用户主动操作。下载验证精确大小和 SHA-256；刷写还要求明确选择设备并确认机型/ARB 匹配。不会自动读取 ARB。 [校准固件目录](../../assets/gimbal-calibration-firmware/README.zh.md).

传输前，运行引擎读取并检查实际无人机型号。仅传输完成不算成功：传输、安装及版本验证证据保持独立。在 `--demo` 下，Firmware 显示本地操作元数据而不打开此面板，也不执行网络/设备操作。

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

在仓库根目录使用 Python 3.11 构建相同的 Windows x64 测试包：

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

输出：`.test-output/windows-release/OSDSS-Service-Test-0.1.0-alpha.1-windows-x64.zip`。`--prepare-only` 仅准备元数据/许可证，不生成 EXE。
