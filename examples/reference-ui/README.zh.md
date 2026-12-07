# 参考界面与实验性服务

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/examples/reference-ui/README.ar.md)

</div>

无需连接飞行器即可浏览所有机型的文件夹并下载固件。刷写按钮只在已连接机型的固件旁显示。所有飞行器配置都可以打开参数页。读取设备参数表，然后双击支持的数值设置进行编辑。OSDSS 检查当前值、设备范围和写入确认，再回读结果。新增机型可编辑设备报告的摇杆响应、灵敏度和相机横滚设置。操作完成后进度达到 100%。

固件刷写工具支持本地完整固件包和从机型目录下载的固件。传输前会检查本地包中记录的机型、版本和 ARB 等级。Mini 2 SE 和 Mini 3 使用 Mini 系列的旧版更新协议。Mavic 3 Classic 使用单独的配置。新增的三条传输路径已通过模拟设备测试，本版本尚未在这三款真机上测试安装。

本地选择的固件包和目录中的固件包都显示在固件列表中。点击对应行的刷写按钮即可开始在已连接的飞行器上安装。进度窗口以百分比显示进度，完成后点击完成即可关闭。

即使 Spark 在第三个数据块中返回版本信息，连接面板也能读取其固件版本和 ARB 级别。侧栏已移除“设备模式”。支持的机型仍可通过顶部栏中的按钮进入或退出工厂模式。

未连接设备时仍显示服务卡片。仅在连接受支持的飞行器后，点击卡片才能启动设备操作。可用菜单由当前机型配置决定。

切换模块时，顶部栏会保留飞行器及其连接信息。点击圆形箭头可重新识别设备。仅当已连接的飞行器支持工厂模式时，才会显示进入和退出按钮。此版本尚无法切换模式。 视觉和 ToF 传感器校准功能正在开发中。

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。点击一次“标准云台校准”即可依次执行两个阶段。窗口以百分比显示进度。飞行器确认完成后，点击“完成”即可关闭窗口。

当前机型的云台菜单中，第一张卡片用于启动标准或高级云台校准。下方的错误代码卡片随机型变化。除 Spark、Mavic Pro 和 Mavic Air 外，目录中的所有机型均显示 40021。使用标准校准的机型显示 40011（Spark 除外）。以下 15 款机型显示合并的 10016 / 10017 相机错误卡片 — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

PCB/PDF 工作区不显示无人机连接选择器、连接刷新/连接按钮及维修操作按钮。无需连接无人机即可查看文件。型号筛选、PCB/PDF 标签页、展开/还原控件和 coder 页脚链接仍可使用；返回维修模块时保留已选的无人机连接。

![PCB / PDF](pcb-preview/preview-zh.png)

Alpha.5 为两个 Windows EXE、窗口标题和任务栏条目添加统一的 OSDSS 无人机图标。原创 SVG、PNG 和多分辨率 ICO 位于 `assets/branding`。应用继续支持 12 种界面语言，文档支持五种语言。


Python/PySide6 界面提供 **12 种界面语言、用于识别的 60 个无人机代码配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。

OSDSS 通过 COM 或 LibUSB 自动识别 DJI 无人机，并在固定顶栏显示型号和端口。连接期间只检查端口是否仍然存在。USB 设备列表位于客户的 USB Bridge 界面。 `--demo` 列出目录中的所有飞行器配置；截图和自检模式不探测硬件。


已有本地 Windows x64 alpha 测试包。GitHub 上尚未发布 OSDSS 维修应用的稳定 EXE 版本。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。

Alpha.8 将主维修应用构建为单个 **`OSDSS-Service-Test.exe`**。Python/Qt DLL、PCB/PDF 文件、应用源码、许可证声明及构建信息均已嵌入，此构建不需要单独的 `_internal` 文件夹。客户仍使用独立的 **`customer.exe`** 连接向导。Windows USB 驱动仍需明确安装，可能需要管理员批准或重启。包括 alpha.7 在内的旧版文件夹式构建仍需要配套文件；仅复制其 EXE 不会将其转换成单文件构建。

![浅灰色与青绿色参考界面](preview-zh.png)

登记卡片中的计算机名称和位置均为虚构示例数据。

服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 目录中的所有机型 读取、计数、列出、备份参数及写入支持的数值参数。这些操作具有实验性质；各机型配置按操作和固件版本记录实机验证结果。



为识别出的无人机打开服务控件，并明确启动所需操作。参数写入仍需当前值及写入确认；云台运动需要确认。服务引擎保持各自机型限制，并关闭操作连接。技术日志保留源语言。

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 51 个随附文件（32 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](../../assets/board-library/README.zh.md)

在应用的 PCB 模块中，成功打开文件后会隐藏文件列表，为文档腾出空间。“文件”可显示或隐藏列表；切换机型或 PCB/PDF 标签页会重新显示列表。“展开视图”隐藏主顶部栏、服务菜单和通用标题。电路板机型/类型控件、“文件”和“恢复视图”按钮及 coder 页脚保持可见；“恢复视图”返回普通布局。PCB 画布采用浅灰背景，以及对比清晰的元件、引脚和连接高亮。

克隆或下载仓库，在根目录运行；Python wheel 包不包含此示例：

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language zh
```

默认语言为 `tr`。添加 `--demo` 可禁用设备服务操作并使用演示会话。窗口和 `--language` 支持：`en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`。

使用同一套 Qt 组件和代码保存预览。字体、操作系统及 DPI 可能造成细微差异：

```bash
python examples/reference-ui/main.py --screenshot reference-ui-zh.png --language zh
```

<!-- usb-bridge:start -->
## USB Bridge

技术人员使用主 OSDSS 维修应用中的 USB Bridge。客户下载并打开单个 **`customer.exe`** 文件，启动简洁的连接向导。所需应用组件包含在文件中，并支持 12 种界面语言。USB 支持准备仍由用户明确启动，可能需要 Windows 管理员批准或重启。

配置的客户下载地址是 [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe)。EXE 与对应源码文件由 GitHub Releases 托管。网站部署与验证请参阅 [USB Bridge 指南](../../docs/usb-bridge.zh.md)。

客户连接无人机、准备 USB 支持、发送临时连接码并批准匹配的技术人员请求。USB Nexus 报告的所有 USB 设备均会列出，不再按 DJI 厂商筛选。即使只有一台设备，也必须手动选择；重新连接后请刷新列表。仅与获准的技术人员共享所选设备。

用户明确启动后，OSDSS 管理随包 USB 组件的安装；可能需要 Windows 管理员批准或重启。USB Nexus 提供配对 USB 传输，Cloudflare 提供临时互联网隧道。OSDSS 的两种模式都支持 12 种界面语言；GitHub 文档提供五种语言。连接成功不证明无人机维修成功或机型与固件兼容。

[USB Bridge 安装与源码构建](../../docs/usb-bridge.zh.md) · [测试版下载](https://github.com/aytacengin/OSDSS/releases)
返回维修模块。OSDSS 会自动识别已连接的无人机。如果 USB 标识发生变化，请核对新连接后再继续。

高级校准使用位于 `127.0.0.1:40007` 的独立遥控器中继。实际维修操作仍需相应的确认。
<!-- usb-bridge:end -->

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

打开固件页面或点击刷新时，应用会读取 Google 云端硬盘中与当前飞行器型号对应的文件夹。文件先按 ARB 数值排序，再按版本排序。点击刷写后，应用会下载所选固件包，核对 SHA-256 以及包内的机型、版本和 ARB，然后在支持的设备上开始更新。下载、传输和安装进度均以百分比显示。

类别列和筛选器可以区分云台校准包和标准固件。校准包的文件名中只需包含 `Calibration`。目录从固件包头部读取机型、版本及该版本的 ARB 数值，文件名无需包含 ARB。无法读取 ARB 时，表格显示“未读取”，文件仍可下载。 [校准固件目录](../../assets/gimbal-calibration-firmware/README.zh.md).

传输前，运行引擎读取并检查实际无人机型号。仅传输完成不算成功：传输、安装及版本验证证据保持独立。在 `--demo` 下，Firmware 显示本地操作元数据而不打开此面板，也不执行网络/设备操作。

[GPLv3](../../LICENSE) · [Qt/PySide6](https://doc.qt.io/qtforpython-6/licenses.html)

在仓库根目录使用 Python 3.11 构建相同的 Windows x64 测试包：

```bash
python -m pip install -r tools/windows-build-requirements.txt
python tools/build_windows.py
```

默认可执行文件输出：`.test-output/windows-release/dist/OSDSS-Service-Test.exe`。主程序构建默认采用单文件打包。`--prepare-only` 仅准备元数据/许可证，不生成 EXE。

“日志与更新”提供持久本地操作记录、自动诊断报告及 GitHub 源码修订检查。仅实际读取后才记录已安装固件；中央接收器已于 2026-12-06 部署。 [诊断与更新检查](../../docs/diagnostics.zh.md).
正式桌面客户端要求登记和自动报告，以改进系统并调查服务错误。首次屏幕说明发送至 djiservicetool.com 的计算机/位置及诊断字段；完成登记即接受当前说明。也可以选择退出。服务工具在本地接受后开放；离线使用时报告等待连接。 国家和城市列表可离线使用。土耳其仅列出 81 个省，不含区县或街区；其他国家保留原有数据范围。

主窗口的登记卡片显示已保存的计算机名称、国家/城市及本地登记状态。“编辑”打开表单，保存后卡片刷新。“登记已完成”表示已在本地接受当前说明，并不确认服务器已收到数据。

电池面板现通过选定的 CP2112 适配器读取 32 个标准 SBS 字段；只有明确选择芯片/参考配置时才读取四个电芯寄存器。面板显示实际值、不可用字段及读取错误，提供本地 JSON/CSV 导出和五张原始电池引脚图。派生比值和电芯差值是测量结果，不是健康判定；通用 SBS 读取仍不提供固件版本，硬件兼容性尚未验证。 [电池指南](../../docs/battery-service.zh.md).

独立的实验性重启仅适用于 `bq40z50`：须明确确认、重新读取并匹配 TI bq40z50-R2 身份/固件，且设备已有 UNSEALED/FULL ACCESS 服务访问权限。密封锁定、未知或不支持的状态不会收到重启请求。只发送一次请求，不自动重试；传输确认不能证明已经重启（`unverified` 或 `unknown`）。不包含 Unseal、PF 清除或密钥传输流程。测试仅为模拟，未进行实机验证，也不代表支持所有 DJI 电池；设备自报身份无法区分报告相同身份的定制固件。

**重启 BMS 芯片**按钮仅在 `bq40z50` 配置下显示；确认默认选择**否**，操作由后台工作线程执行。重启身份检查会单独记录实际固件响应，不改变通用 SBS 读取结果。

PCB 默认使用 Assembly（元件布局）视图，绘制来源元件外形直线/圆弧、支持的圆形/矩形焊盘及其记录的尺寸/旋转，并在存在时绘制第 28 层闭合板框。Routing（走线）显示数字来源图层路径。不支持的焊盘形状保留小型屏幕标记。原始坐标和虚线逻辑网络连接保持不变；不推断照片、元件值/BOM 或正反面身份。查看器控件仍为英语/土耳其语。

面板有四个标签页：测量值、读取历史、电池连接图和 CP2112 连接指南。历史保存当前会话最近 200 次手动读取，可手动清除；更换适配器或读取配置时也会清除。断开后电池可能被更换，因此这不是持久的电池身份/历史数据库。当前快照可通过 JSON 或 CSV 按钮保存。

连接指南将八种版本的制造商电压规格与尚未验证的外部电源设置分开展示。

向左/向右旋转将 PCB 视图旋转 90° 并适应窗口；适应窗口保留所选角度。来源坐标与网络关系不变。Assembly/Routing 切换保留旋转；成功打开新 PCB 后重置为 0°。
