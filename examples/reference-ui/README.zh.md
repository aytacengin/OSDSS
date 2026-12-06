# 参考界面与实验性服务

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

Python/PySide6 界面提供 **12 种界面语言、用于识别的 59 个无人机代码配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。

默认界面使用只读身份查询自动探测已连接的 DJI 端点，并匹配 59 项配置目录。启动时不预设机型；多个或未知设备需要处理。识别出的端点预填到服务控件中，执行操作时暂停轮询。识别不授权写入，也不证明硬件兼容性。`--demo` 使用四个离线样例；截图/自检模式禁用硬件探测。


已有本地 Windows x64 alpha 测试包。GitHub 上未发布 OSDSS 应用 EXE 版本。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。

使用本地构建的 `OSDSS-Service-Test-0.1.0-alpha.2-windows-x64.zip`：完整解压文件夹并打开 `OSDSS-Service-Test.exe`。保留 `_internal` 和所有配套文件在一起。包内包含 DLL、`LICENSES/`、`application-source.zip` 和 `build-manifest.json`；`SHA256SUMS.txt` 生成在本地 ZIP 旁。操作系统设备驱动程序需另行具备。

![浅灰色与青绿色参考界面](preview-zh.png)

登记卡片中的计算机名称和位置均为虚构示例数据。

服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 WM231/WM232/WM162/WA140 读取、计数、列出、备份参数及写入支持的数值参数；并对 WM162 执行云台回中。这些操作具有实验性质；OSDSS 尚无机型/固件组合经过实机验证。

WM231、WM232、WM162 和 WA140 可在运动确认后调用实验性经典 Joint/Linear 校准。最终结果仅表示观察已完成，并非校准已验证；目前缺少校准成功结束的终态证据。

内嵌 Firmware 面板按所选无人机和 ARB 级别列出包，并提供下载和刷写操作。常规传输引擎涵盖四个实验性试用配置（WM231/WM232/WM162/WA140），分别报告传输、安装和版本验证结果。离线测试不证明硬件兼容性。

为识别出的无人机打开服务控件，并明确启动所需操作。参数写入仍需当前值及写入确认；云台运动需要确认。服务引擎保持各自机型限制，并关闭操作连接。技术日志保留源语言。

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 48 个随附文件（29 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](../../assets/board-library/README.zh.md)

在应用的 PCB 模块中，成功打开文件后会隐藏文件列表，为文档腾出空间。“文件”可显示或隐藏列表；切换机型或 PCB/PDF 标签页会重新显示列表。“展开视图”隐藏主顶部栏、服务菜单和通用标题。电路板机型/类型控件、“文件”和“恢复视图”按钮及 coder 页脚保持可见；“恢复视图”返回普通布局。PCB 画布采用浅灰背景，以及对比清晰的元件、引脚和连接高亮。

克隆或下载仓库，在根目录运行；Python wheel 包不包含此示例：

```bash
python -m pip install ".[boards,board-ui,transport]"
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

输出：`.test-output/windows-release/OSDSS-Service-Test-0.1.0-alpha.2-windows-x64.zip`。`--prepare-only` 仅准备元数据/许可证，不生成 EXE。

“日志与更新”提供持久本地操作记录、自动诊断报告及 GitHub 源码修订检查。仅实际读取后才记录已安装固件；中央接收器已于 2026-12-06 部署。 [诊断与更新检查](../../docs/diagnostics.zh.md).
正式桌面客户端要求登记和自动报告，以改进系统并调查服务错误。首次屏幕说明发送至 djiservicetool.com 的计算机/位置及诊断字段；完成登记即接受当前说明。也可以选择退出。服务工具在本地接受后开放；离线使用时报告等待连接。 国家和城市列表可离线使用。土耳其仅列出 81 个省，不含区县或街区；其他国家保留原有数据范围。

主窗口的登记卡片显示已保存的计算机名称、国家/城市及本地登记状态。“编辑”打开表单，保存后卡片刷新。“登记已完成”表示已在本地接受当前说明，并不确认服务器已收到数据。
