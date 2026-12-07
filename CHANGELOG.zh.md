# 变更日志

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CHANGELOG.ar.md)

</div>

设备卡片会显示已连接机型的照片（如有）。高级校准菜单根据检测到的机型启用。进度可测量时会显示百分比。校准结束后，点击“完成”即可关闭窗口。

如果飞行器的固件记录提供防回滚级别（ARB），连接面板会显示该值。

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。校准窗口显示当前步骤、用时和回复数。

OSDSS 通过 COM 或 LibUSB 自动识别 DJI 无人机，并在固定顶栏显示型号和端口。连接期间只检查端口是否仍然存在。USB 设备列表位于客户的 USB Bridge 界面。

客户端启动时会获取八位连接码。技术人员输入后，由技术人员的电脑建立互联网隧道，客户端连接该隧道。授权共享选定的 USB 设备前，请核对两端的配对码。

全部 60 个无人机配置均可使用常规云台校准。执行所选的 Joint 或 Linear 步骤前，软件会检查无人机身份和云台连接。Spark 可能报告 WM100A。每种机型和固件的实际完成情况需要实机测试。 零点居中会等待云台确认进入后才启动；拒绝或超时会显示在界面中。

指南列出的 18 款机型可使用高级校准。启动本地遥控器中继 `127.0.0.1:40007`，然后按照姿态提示操作。Spark 使用常规校准。

Alpha.8 — 主 Windows 构建默认生成单个 `OSDSS-Service-Test.exe`，嵌入应用 DLL、PCB/PDF 文件、源码、许可证声明及构建信息。客户仍使用独立的 `customer.exe` 连接向导。两种单文件包都不能替代 Windows USB 驱动及服务的明确安装；仍可能需要管理员批准或重启。

Alpha.8 — 修正 USB Bridge 准备失败时的会话状态：被阻止的配对尝试不再错误地保持活动状态或禁用安装与重试，已输入的代码和错误提示仍然保留。明确两台电脑均需各自角色的 USB 支持，客户等待界面不能证明隧道已连接；仍需客户批准并明确连接所选设备。

Alpha.7 — PCB/PDF 工作区不显示无人机连接选择器、连接刷新/连接按钮及维修操作按钮。无需连接无人机即可查看文件。型号筛选、PCB/PDF 标签页、展开/还原控件和 coder 页脚链接仍可使用；返回维修模块时保留已选的无人机连接。

Alpha.6 列出 USB Nexus 报告的所有 USB 设备，不再按 DJI 厂商筛选。即使只有一个设备，也必须手动选择；刷新会重新加载列表。所选设备消失时不会改用其他设备。USB 串口适配器可能以其底层 USB 设备显示；单独的 COM 端口不是可共享的 USB 设备。未出现在 USB Nexus 清单中的 Windows 设备无法通过此列表共享。列出设备不代表 DJI 服务兼容性。共享仍需批准所选技术人员。

## 尚未发布

<!-- usb-bridge:start -->
- Alpha.5 为两个 Windows EXE、窗口标题和任务栏条目添加统一的 OSDSS 无人机图标。原创 SVG、PNG 和多分辨率 ICO 位于 `assets/branding`。应用继续支持 12 种界面语言，文档支持五种语言。
- 技术人员的下载和复制链接按钮使用 [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe)。EXE 直接由 djiservicetool.com 提供，不重定向到 GitHub。将链接发送给客户，由客户下载并打开单个文件。首次使用时选择**准备并继续**，完成 Windows 批准或要求的重启。
- 主桌面工作区改为手动选择 COM/USB/LibUSB：枚举时不查询设备，点击连接后仅查询所选端点，连接丢失不会回退到其他设备，远程来源标签必须有证据支持。
- 在干净的 Windows Sandbox 中，Microsoft Visual C++ 的 Minimum 和 Additional 组件耗时 242 秒成功安装，因此仅将该安装的等待上限从 180 秒增至 600 秒以避免过早超时，安全检查保持不变，也未终止安装程序。
- Alpha.4 提供单文件客户连接向导 `customer.exe`，技术人员面板链接到同一版本的 EXE。技术人员继续使用完整 OSDSS 维修软件包及 USB Bridge 工作区。保留客户批准、12 种界面语言及 `coder: aytacengin` 页脚。USB 支持准备由用户明确启动，仍可能需要 Windows 批准或重启。[USB Bridge 指南](docs/usb-bridge.zh.md)
- 修复 Python 3.13 上存在活动连接时的 USB Bridge 关闭问题：先关闭活动数据流，再等待监听器结束，避免关闭超时。
- 软件、Sandbox 和虚拟设备检查与实体无人机兼容性分开报告。尚未在硬件上验证任何 OSDSS 机型与固件组合。
<!-- usb-bridge:end -->


- 为明确选择的 TI bq40z50 配置新增实验性普通 BMS 重启功能。现场读取的身份及固件信息必须符合 R2 协议，且控制器须已具备服务访问权限；不会向已封锁、未知或不受支持的控制器发送重启请求。界面要求确认，并区分命令传输与已验证的重启；不会自动重试结果不明的请求。尚未实现 Unseal 和 PF 清除，硬件兼容性仍未验证。[电池服务](docs/battery-service.zh.md)。

- 静态检查了提供的 2021 年 6 月 13 日及 26 日版 Battery Killer 服务处理程序。Unseal、Clear PF 和 Reset Chip 包含设备写入逻辑；单独的 Reset 操作重置 CP2112 桥接器。已记录所检查处理程序缺少的芯片/固件匹配与设备状态验证。这些是静态分析结果，不代表 OSDSS 新增了服务功能或硬件支持。[参考功能对照](docs/battery-service.zh.md#battery-killer-service-review)。

- 电池面板现通过选定的 CP2112 适配器读取 32 个标准 SBS 字段；只有明确选择芯片/参考配置时才读取四个电芯寄存器。面板显示实际值、不可用字段及读取错误，提供本地 JSON/CSV 导出和五张原始电池引脚图。派生比值和电芯差值是测量结果，不是健康判定；固件版本仍不可用，硬件兼容性尚未验证。 [电池指南](docs/battery-service.zh.md).

- PCB 默认使用 Assembly（元件布局）视图，绘制来源元件外形直线/圆弧、支持的圆形/矩形焊盘及其记录的尺寸/旋转，并在存在时绘制第 28 层闭合板框。Routing（走线）显示数字来源图层路径。不支持的焊盘形状保留小型屏幕标记。原始坐标和虚线逻辑网络连接保持不变；不推断照片、元件值/BOM 或正反面身份。查看器控件仍为英语/土耳其语。

- PCB 查看采用浅灰画布。成功打开文件后隐藏文件列表；“文件”可恢复列表，切换机型/类型时也会重新显示。“展开视图”隐藏通用导航，同时保留电路板控件、“恢复视图”和 coder 页脚。

- 根据维护者确认，将原始 DJI 4P IMU PCB/PDF 文件对识别为 DJI Phantom 4 Pro — IMU (P02073.05)。已规范易读的机型名称；来源路径、文件名和文件散列保持不变。

电路板库现在通过机型选择分别在 PCB/PDF 标签页列出文件。清单中每个集合都可选择，包括没有服务配置的集合。选择仅筛选文档，与已连接飞行器的服务配置独立；更换机型/类型时会清除旧文档，不会自动打开其他文件。 文字与间距更加紧凑，较小窗口中的 PCB 控件可滚动。


“日志与更新”提供持久本地操作记录、自动诊断报告及 GitHub 源码修订检查。仅实际读取后才记录已安装固件；中央接收器已于 2026-12-06 部署。 [诊断与更新检查](docs/diagnostics.zh.md). 正式桌面客户端要求登记和自动报告，以改进系统并调查服务错误。首次屏幕说明发送至 djiservicetool.com 的计算机/位置及诊断字段；完成登记即接受当前说明。也可以选择退出。服务工具在本地接受后开放；离线使用时报告等待连接。

主窗口的登记卡片显示已保存的计算机名称、国家/城市及本地登记状态。“编辑”打开表单，保存后卡片刷新。“登记已完成”表示已在本地接受当前说明，并不确认服务器已收到数据。

以前的分享同意或跳过登记不代表接受新说明。现有资料会保留，但必须接受一次当前说明后才能使用服务工具。初次登记时，退出、X 或 Escape 会关闭应用而不表示接受。取消后续编辑会保留已保存资料。

使用登记提供离线可搜索列表，含 250 个国家或地区及 155,262 条位置记录，国家名称支持全部 12 种界面语言。土耳其现在仅列出 81 个省，不含区县或街区；其他 249 个国家或地区未变更。26 个国家或地区没有城市记录；计算机名称和国家必填，有城市列表时也必须选城市；旧值保留供检查。

Python/PySide6 界面提供 **12 种界面语言、用于识别的 60 个无人机代码配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。 服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 WM231/WM232/WM162/WA140 读取、计数、列出、备份参数及写入支持的数值参数；并对 WM162 执行云台回中。这些操作具有实验性质；各机型配置按操作和固件版本记录实机验证结果。 校准固件目录初始为空，因此尚无可下载或刷写的包记录。刷新目录及下载均需用户主动操作。下载验证精确大小和 SHA-256；刷写还要求明确选择设备并确认机型/ARB 匹配。不会自动读取 ARB。 已有本地 Windows x64 alpha 测试包。GitHub 上尚未发布 OSDSS 维修应用的稳定 EXE 版本。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。 [界面指南](examples/reference-ui/README.zh.md).

默认桌面界面列出所有可用的 COM 和 USB/LibUSB 连接。列出或刷新仅枚举连接，不发送机型或固件查询。选择确切连接并点击**连接**后，才查询该设备的机型与固件，并将其身份与 59 项配置目录匹配。如果所选连接断开或不存在，不会回退到其他设备。列出连接不代表设备受支持；选择连接不验证实体身份或远程来源，也不授权写入或运动。 `--demo` 保留四个离线样例；截图和自检模式不探测硬件。

WM231、WM232、WM162 和 WA140 可在运动确认后调用实验性经典 Joint/Linear 校准。最终结果仅表示观察已完成，并非校准已验证；目前缺少校准成功结束的终态证据。

内嵌 Firmware 面板按所选无人机和 ARB 级别列出包，并提供下载和刷写操作。常规传输引擎涵盖四个实验性试用配置（WM231/WM232/WM162/WA140），分别报告传输、安装和版本验证结果。离线测试不证明硬件兼容性。 运行引擎在传输前检查实际无人机型号；ARB 仍由用户声明，仅传输完成不等于安装成功。

新增独立 Windows x86 Air 参考工具包，含 `fastboot.exe`、`libusbex.exe`、`libusb0.dll` 和两个 Android 配套 DLL。Air 2 与 Air 2S 页面提供直接下载。本次仅发布文件，不增加设备流程或 Mini 映射。

`transport` 可选依赖现在会在既有 PyUSB 系统后端之后尝试 `libusb-package`。另提供 Google Platform-Tools 33.0.3 Windows x86 fastboot 工具包，含配套 DLL 和原始声明。二者均不安装操作系统 USB 驱动或完成 10016 修复；包括 `libusbex.exe` 的 Air 参考文件单独提供，OSDSS 执行适配器尚未实现。 [Air 辅助文件与详情](assets/tools/windows-x86/air-camera-service/README.zh.md). [Fastboot 文件](assets/tools/windows-x86/fastboot/README.zh.md) · [常规服务指南](docs/normal-services.zh.md).

语言检查器现在也要求 `assets/` 下的 Markdown 文档登记五种语言，并新增未登记 asset README 的回归测试。

Mini 3 Pro（`WM162`）和 Mini 4 Pro（`WA140`）还在 `camera-service-firmware-v1` 发布中提供独立、未修改的 `.sig` 固件下载。文件超过 100 MiB，不包含在 `git clone` 或 Download ZIP 中。它们不是 E1E 镜像，也不是完整的 10016 修复；文件身份不证明厂家签名真实性或实机兼容性。

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.zh.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.zh.md)

摄像头维护文件现按设备存放在 `assets/camera-service` 下的四个文件夹：`dji-air-2/`、`dji-air-2s/`、`dji-mini-3-pro/`、`dji-mini-4-pro/`。Air 文件夹包含各自的 `factory.img` / `cali.img` 归档和相同的 163,840 字节 `e1e-bootarea.img.pro.enc` 启动/恢复参考。Mini 文件夹包含对应机型的 `mini3p.cali` / `mini4p.cali` JSON 模板，不是 E1E 启动镜像。这些是参考文件，不证明自动 10016 修复或硬件兼容性。 [文件指南](docs/air-camera-files.zh.md).

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。各机型配置按操作和固件版本记录实机验证结果。[高级校准指南](docs/advanced-gimbal.zh.md)。

新增实验性的串口/COM、LibUSB 后端、明确的端点/机型检查及常规服务 CLI。四个声明配置提供索引参数读取/备份和受检查的数值写入；另有实验性 WM162 零点回中，要求新运行状态后完成，并报告取消与退出结果。[服务指南](docs/normal-services.zh.md)。

新增 Air 2 原始 `factory.img` 和 Air 2S 原始 `cali.img` 参考压缩包、独立机型记录及 SHA-256 清单。独立的 `camera_service.air2` / `camera_service.air2s` Python 模块提供只读摄像头标识查询和本地镜像标识检查；[文件指南](docs/air-camera-files.zh.md)提供五种语言。这些组件没有实现 10016 修复。

新增：离线 Python 目录/CLI；11 个模块和 60 个无人机代码配置；操作级状态/固件/证据；测试、GitHub Actions、贡献模板；全部文档/表单的五语言版本和导航；检测缺失或过期审阅的优先语言检查；ASCII 标识与 DJI 范围；新手指南；本地 PDF/PCB 索引搜索；十二语言目录；板图/电池定义；普通/高级云台分离；设备模式声明、来源与代码冲突；共享传输契约和合成重连模型。

增加 XZZPCB 组件/引脚/net 解码搜索与 SVG、PDF 文本/PNG、可选 `boards` 依赖、合成测试、本地集合验证及 OpenBoardView MIT 署名。原生 PySide6 组件提供点击 pin/组件、逻辑 net 连线和层切换。

Schema 2 分离来源与实现并明确模式前提；外部 schema 1 需迁移。基础连接、参数、云台及常规固件操作处于实验阶段；完整 10016 修复、高级校准的设备端中止及工厂模式自动化尚未实现。没有经过验证的机型/固件组合或稳定版本。已有本地界面和测试包；GitHub 上尚未发布 OSDSS 维修应用的稳定 EXE 版本。

四标签页电池面板包括状态标志、派生测量、JSON/CSV 导出、当前会话最近 200 次手动读取、五张机型图及原创 CP2112 示意图。更换适配器/配置会清除历史。

连接指南将八种版本的制造商电压规格与尚未验证的外部电源设置分开展示。

向左/向右旋转将 PCB 视图旋转 90° 并适应窗口；适应窗口保留所选角度。来源坐标与网络关系不变。Assembly/Routing 切换保留旋转；成功打开新 PCB 后重置为 0°。
