# OpenSource Drone Service Software (OSDSS)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/README.ar.md)

</div>

无需连接飞行器即可浏览所有机型的文件夹并下载固件。刷写按钮只在已连接机型的固件旁显示。所有飞行器配置都可以打开参数页。读取设备参数表，然后双击支持的数值设置进行编辑。OSDSS 检查当前值、设备范围和写入确认，再回读结果。新增机型可编辑设备报告的摇杆响应、灵敏度和相机横滚设置。操作完成后进度达到 100%。

打开固件页面或点击刷新时，应用会读取 Google 云端硬盘中与当前飞行器型号对应的文件夹。文件先按 ARB 数值排序，再按版本排序。点击刷写后，应用会下载所选固件包，核对 SHA-256 以及包内的机型、版本和 ARB，然后在支持的设备上开始更新。下载、传输和安装进度均以百分比显示。

类别列和筛选器可以区分云台校准包和标准固件。校准包的文件名中只需包含 `Calibration`。目录从固件包头部读取机型、版本及该版本的 ARB 数值，文件名无需包含 ARB。无法读取 ARB 时，表格显示“未读取”，文件仍可下载。

固件刷写工具支持本地完整固件包和从机型目录下载的固件。传输前会检查本地包中记录的机型、版本和 ARB 等级。Mini 2 SE 和 Mini 3 使用 Mini 系列的旧版更新协议。Mavic 3 Classic 使用单独的配置。新增的三条传输路径已通过模拟设备测试，本版本尚未在这三款真机上测试安装。

本地选择的固件包和目录中的固件包都显示在固件列表中。点击对应行的刷写按钮即可开始在已连接的飞行器上安装。进度窗口以百分比显示进度，完成后点击完成即可关闭。

未连接设备时仍显示服务卡片。仅在连接受支持的飞行器后，点击卡片才能启动设备操作。可用菜单由当前机型配置决定。

切换模块时，顶部栏会保留飞行器及其连接信息。点击圆形箭头可重新识别设备。仅当已连接的飞行器支持工厂模式时，才会显示进入和退出按钮。此版本尚无法切换模式。 视觉和 ToF 传感器校准功能正在开发中。

设备卡片会显示已连接机型的照片（如有）。高级校准菜单根据检测到的机型启用。进度可测量时会显示百分比。校准结束后，点击“完成”即可关闭窗口。

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。点击一次“标准云台校准”即可依次执行两个阶段。窗口以百分比显示进度。飞行器确认完成后，点击“完成”即可关闭窗口。

当前机型的云台菜单中，第一张卡片用于启动标准或高级云台校准。下方的错误代码卡片随机型变化。除 Spark、Mavic Pro 和 Mavic Air 外，目录中的所有机型均显示 40021。使用标准校准的机型显示 40011（Spark 除外）。以下 15 款机型显示合并的 10016 / 10017 相机错误卡片 — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

Alpha.5 为两个 Windows EXE、窗口标题和任务栏条目添加统一的 OSDSS 无人机图标。原创 SVG、PNG 和多分辨率 ICO 位于 `assets/branding`。应用继续支持 12 种界面语言，文档支持五种语言。


<div dir="ltr">

```text
  ___  ____  ____  ____  ____
 / _ \/ ___||  _ \/ ___|/ ___|
| | | \___ \| | | \___ \___ \
| |_| |___) | |_| |___) |___) |
 \___/|____/|____/|____/|____/

 DJI DRONE SERVICE / OPEN SOURCE
```

</div>

**当前专注于 DJI 无人机。遥控器及其他品牌目前不在项目范围内。**

**共享知识，让无人机可以维修，一起打造人人可用的免费工具。**


| 无人机代码配置 | 独立模块 | 目录标签语言 |
| --- | --- | --- |
| **60** 条参考记录 | **11** 个维修模块 | **12** 种语言 |

[全部机型记录](docs/model-matrix.zh.md) · [连接架构](docs/architecture.zh.md) · [高级云台参考](docs/advanced-gimbal.zh.md) · [电路板读取工具](docs/board-documents.zh.md)

[参与贡献](CONTRIBUTING.zh.md) · [设备配置](docs/device-profiles.zh.md) · [路线图](ROADMAP.zh.md) · [提出问题](https://github.com/aytacengin/OSDSS/issues/new/choose)

[![离线测试](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml/badge.svg)](https://github.com/aytacengin/OSDSS/actions/workflows/tests.yml)

这是一个由社区共同开发的开源 **Python 库和命令行工具集**，面向无人机诊断与维修。我们希望维修技术人员、开发者和研究人员分享实用知识，共同开发无需购买或激活密钥即可使用的工具。

项目以维护者此前开发的 **DJI Service Tool** 为主要技术参考。我们正将其中可复用的知识整理为独立模块、明确的设备配置和可重复的测试。

PCB 模块提供机型选择器、独立的 PCB/PDF 标签页，以及用于 51 个随附文件（32 个 PCB、19 个 PDF）的嵌入式查看器。机型选择仅筛选文档，不改变已连接飞行器的服务配置。仍可打开本地文件和翻阅 PDF。文件夹名称只是来源集合线索，尚未验证电路板版本兼容性。 [资料库与文件](assets/board-library/README.zh.md)


“日志与更新”提供持久本地操作记录、自动诊断报告及 GitHub 源码修订检查。仅实际读取后才记录已安装固件；中央接收器已于 2026-12-06 部署。 [诊断与更新检查](docs/diagnostics.zh.md). 正式桌面客户端要求登记和自动报告，以改进系统并调查服务错误。首次屏幕说明发送至 djiservicetool.com 的计算机/位置及诊断字段；完成登记即接受当前说明。也可以选择退出。服务工具在本地接受后开放；离线使用时报告等待连接。 国家和城市列表可离线使用。土耳其仅列出 81 个省，不含区县或街区；其他国家保留原有数据范围。

主窗口的登记卡片显示已保存的计算机名称、国家/城市及本地登记状态。“编辑”打开表单，保存后卡片刷新。“登记已完成”表示已在本地接受当前说明，并不确认服务器已收到数据。

<!-- usb-bridge:start -->
## USB Bridge

技术人员使用主 OSDSS 维修应用中的 USB Bridge。客户下载并打开单个 **`customer.exe`** 文件，启动简洁的连接向导。所需应用组件包含在文件中，并支持 12 种界面语言。USB 支持准备仍由用户明确启动，可能需要 Windows 管理员批准或重启。

配置的客户下载地址是 [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe)。EXE 与对应源码文件由 GitHub Releases 托管。网站部署与验证请参阅 [USB Bridge 指南](docs/usb-bridge.zh.md)。

客户连接无人机、准备 USB 支持、发送临时连接码并批准匹配的技术人员请求。USB Nexus 报告的所有 USB 设备均会列出，不再按 DJI 厂商筛选。即使只有一台设备，也必须手动选择；重新连接后请刷新列表。仅与获准的技术人员共享所选设备。

用户明确启动后，OSDSS 管理随包 USB 组件的安装；可能需要 Windows 管理员批准或重启。USB Nexus 提供配对 USB 传输，Cloudflare 提供临时互联网隧道。OSDSS 的两种模式都支持 12 种界面语言；GitHub 文档提供五种语言。连接成功不证明无人机维修成功或机型与固件兼容。

[USB Bridge 安装与源码构建](docs/usb-bridge.zh.md) · [测试版下载](https://github.com/aytacengin/OSDSS/releases)
返回维修模块。OSDSS 会自动识别已连接的无人机。如果 USB 标识发生变化，请核对新连接后再继续。

高级校准使用位于 `127.0.0.1:40007` 的独立遥控器中继。实际维修操作仍需相应的确认。
<!-- usb-bridge:end -->


## 参考界面

Python/PySide6 界面提供 **12 种界面语言、用于识别的 60 个无人机代码配置和 11 个模块组**。它读取本地配置元数据，现在也可打开现有常规服务引擎。模块中的操作尚未全部实现。

OSDSS 通过 COM 或 LibUSB 自动识别 DJI 无人机，并在固定顶栏显示型号和端口。连接期间只检查端口是否仍然存在。USB 设备列表位于客户的 USB Bridge 界面。 `--demo` 列出目录中的所有飞行器配置；截图和自检模式不探测硬件。

服务面板可读取无人机型号和 Air 2/Air 2S 相机序列号；对 目录中的所有机型 读取、计数、列出、备份参数及写入支持的数值参数。这些操作具有实验性质；各机型配置按操作和固件版本记录实机验证结果。



[![浅灰色与青绿色参考界面](examples/reference-ui/preview-zh.png)](examples/reference-ui/README.zh.md)

[界面指南](examples/reference-ui/README.zh.md). 已有本地 Windows x64 alpha 测试包。GitHub 上尚未发布 OSDSS 维修应用的稳定 EXE 版本。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。

## 当前进展

可以通过 COM 或 LibUSB 读取设备标识、查询相机和操作参数。 [服务命令与 API](docs/normal-services.zh.md)

`transport` 可选依赖现在会在既有 PyUSB 系统后端之后尝试 `libusb-package`。另提供 Google Platform-Tools 33.0.3 Windows x86 fastboot 工具包，含配套 DLL 和原始声明。二者均不安装操作系统 USB 驱动或完成 10016 修复；包括 `libusbex.exe` 的 Air 参考文件单独提供，OSDSS 执行适配器尚未实现。 [Air 辅助文件与详情](assets/tools/windows-x86/air-camera-service/README.zh.md). [Fastboot 文件](assets/tools/windows-x86/fastboot/README.zh.md) · [常规服务指南](docs/normal-services.zh.md).

指南列出的 18 款机型可使用高级校准。启动本地遥控器中继 `127.0.0.1:40007`，然后按照姿态提示操作。Spark 使用常规校准。 [高级校准指南](docs/advanced-gimbal.zh.md)

**Air 2 / Air 2S 文件与代码：**现已提供按机型区分的参考镜像下载和只读相机身份查询函数。Air 2（`WM231`）使用 `factory.img` 参考文件；Air 2S（`WM232`）使用 `cali.img`。这些内容并非完整的 10016 修复实现。[下载与 API](docs/air-camera-files.zh.md) 。

摄像头维护文件现按设备存放在 `assets/camera-service` 下的四个文件夹：`dji-air-2/`、`dji-air-2s/`、`dji-mini-3-pro/`、`dji-mini-4-pro/`。Air 文件夹包含各自的 `factory.img` / `cali.img` 归档和相同的 163,840 字节 `e1e-bootarea.img.pro.enc` 启动/恢复参考。Mini 文件夹包含对应机型的 `mini3p.cali` / `mini4p.cali` JSON 模板，不是 E1E 启动镜像。这些是参考文件，不证明自动 10016 修复或硬件兼容性。

Mini 3 Pro（`WM162`）和 Mini 4 Pro（`WA140`）还在 `camera-service-firmware-v1` 发布中提供独立、未修改的 `.sig` 固件下载。文件超过 100 MiB，不包含在 `git clone` 或 Download ZIP 中。它们不是 E1E 镜像，也不是完整的 10016 修复；文件身份不证明厂家签名真实性或实机兼容性。

[DJI Mini 3 Pro (WM162)](assets/camera-service/dji-mini-3-pro/README.zh.md) · [DJI Mini 4 Pro (WA140)](assets/camera-service/dji-mini-4-pro/README.zh.md)

Python 包还提供 60 条无人机代码配置、11 个模块定义、本地板图工具及离线测试。模块名称和状态标签有 12 种语言。目录与板图命令离线工作；明确选择的 `service` 命令可以连接所选无人机。

已实现操作在声明范围内标记为 `experimental`，其他操作仍为 `planned` 或 `unsupported`。OSDSS 中尚无硬件验证通过的操作。机型出现在目录中**不代表兼容性承诺**；完整的 10016 修复仍未实现。

## 按维修领域划分模块

| 模块 | 规划中的操作 | 当前实现情况 |
| --- | --- | --- |
| `gimbal_calibration` | 针对具体机型进行云台校准 | 按机型校准 |
| `advanced_gimbal_calibration` | 多阶段校准与进度；停止监测 | 四个 CLI 试用配置的实验性 Android 来源 relay 流程；设备中止仍待实现 |
| `device_modes` | 查询模式、进入工厂模式、返回正常模式 | 按机型记录声明及排除项；硬件实现待完成 |
| `gimbal_errors` | 读取错误；维修后清除符合条件的错误 | 仅有功能定义 |
| `parameters` | 读取参数；写入受支持的参数 | 实时读取、受支持的数值写入及回读 |
| `nfz_altitude` | 查看有文档说明的地理区域和高度设置，并研究受支持的配置方式 | 研究阶段的定义 |
| `fcc` | 查看有文档说明的无线电区域设置，并研究受支持的配置方式 | 研究阶段的定义 |
| `vision_tof` | 视觉传感器校准；ToF 传感器校准 | 仅有功能定义 |
| `firmware` | 读取版本；受支持的原厂固件更新流程 | WM231, WM232, WM162, WA140, WM1615, WM163, WM2605, WM1605, WM260, WM261, WM160, WM161, WA1617, WM265E, WM265T, WM265M, WM630, WM170, WM169, WA233, WA234, WA150, WA141, WA521, WA020, WA520 |
| `board_schematics` | 按机型和电路板版本查找原理图、电路板图像及 PCB 参考资料 | 本地 XZZ PCB 读取与搜索、PDF 文本、PCB SVG 和 PDF PNG 导出；机型对应关系尚待验证 |
| `battery` | 只读 CP2112/SBS 测量、电芯配置、JSON/CSV 报告、引脚图库及有条件的 BMS 重启 | TI bq40z50-R2 实验性重启；通用 SBS 读取不提供固件版本；未声明硬件兼容性 |

配置相关工作仅涉及受支持且经授权的接口，并遵守适用的运行限制。目前没有实现限制绕过、固件补丁或任意设备命令发送功能。

## 每个机型使用独立配置

每个机型都有独立的 JSON 文件，逐项声明模块和操作，包括状态、经过验证的准确固件版本及测试证据。

目录共有 60 个飞行器代码配置，包括原始资料中的 59 个代码及 Matrice 4T（WA345T）。 [完整记录及未解决的代码差异](docs/model-matrix.zh.md)

| 状态 | 含义 |
| --- | --- |
| `planned` | 计划研究或开发，尚不声称支持 |
| `experimental` | 实现处于实验阶段，需说明范围和限制 |
| `verified` | 对指定固件版本有经过审查的测试证据 |
| `unsupported` | 此配置不支持该操作，需说明原因 |

参数读取和写入必须分别验证。视觉传感器校准成功，并不说明 ToF 校准也受支持。某个机型或固件版本的测试结果不能自动用于其他机型或版本。

```text
src/drone_service/
├── profiles/           # 每个机型一个 JSON 文件
├── modules/            # 独立的维修领域模块
├── locales/            # 12 种语言的模块和状态标签
├── catalog.py          # 模块注册表
├── profiles.py         # 配置加载和验证
└── __main__.py         # 离线目录命令
tests/                  # 无需无人机的测试
docs/                   # 测试、架构与贡献指南
```

## 安装与试用

需要 **Python 3.11 或更新版本以及 Git**。试用当前目录功能不需要无人机、USB 驱动或外部服务。

```bash
git clone https://github.com/aytacengin/OSDSS.git
cd OSDSS
python -m venv .venv
```

Windows 命令提示符中使用 `.venv\Scripts\activate` 激活环境；Linux/macOS 中使用 `source .venv/bin/activate`。在 PowerShell 中，也可以直接将下面的 `python` 替换为 `.venv\Scripts\python.exe`。

```bash
python -m pip install -e ".[boards]"
python -m drone_service profiles
python -m drone_service modules
python -m drone_service profile mini-3-pro
python -m drone_service check-profiles
python -m drone_service --language zh modules
python -m unittest discover -s tests -v
```

在 Python 中使用：

```python
from drone_service import load_profile

device = load_profile("mini-3-pro")
reading = device.capability("parameters", "read")
writing = device.capability("parameters", "write")
print(device.name)
print(reading.status, writing.status)  # experimental experimental
```

## 一起开发实用功能

本地电路板文档搜索示例：

```bash
python -m drone_service board-index "path/to/collection" --query PP003675
```

此命令搜索本地文件名。使用 `board-read` 可读取受支持的 XZZ PCB 元件、引脚和网络或 PDF 页面；使用 `board-render` 可将 PCB 视图导出为 SVG 或将 PDF 页面导出为 PNG。文件留在本地，机型与电路板版本仍需单独验证。详见[电路板文档说明](docs/board-documents.zh.md)。

模块和状态标签保留了原参考项目的 12 种语言。项目介绍提供英语、土耳其语、简体中文、印地语和阿拉伯语版本。全部项目文档和 issue 表单也提供这五种语言，每次更新先检查语言；命令行帮助、操作描述和错误信息仍为英语。详见[语言与翻译范围](docs/languages.zh.md)。

欢迎贡献 Python 代码、机型文档、测试数据、翻译，以及已有维修知识的审查。改进库和离线测试不需要拥有无人机。

请先阅读[贡献指南](CONTRIBUTING.zh.md)，再查看 [`good first issue`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22good%20first%20issue%22) 或 [`help wanted`](https://github.com/aytacengin/OSDSS/issues?q=is%3Aissue%20is%3Aopen%20label%3A%22help%20wanted%22)。投入较大改动之前，请先通过 issue 讨论范围。

**适合第一次贡献的任务：** 改进一个机型的文档、添加针对性的回归测试，或协助将参考项目中的一个模块迁移到本库。请说明已检查的内容以及仍未确定的部分。

## 测试与可信度

- GitHub Actions 在 Windows 和 Linux 上，使用 Python 3.11 和 3.13 运行离线测试。
- 实现相应功能后，贡献者按照有记录的流程，在自己的设备上进行硬件测试。
- 测试报告应记录机型、固件、代码版本、操作和实际结果。
- 离线测试通过不代表硬件操作已得到验证。详见[测试指南](docs/testing.zh.md)。

## 社区与许可证

本项目依据 **[GNU GPL v3](LICENSE)** 免费提供。许可证允许商业使用；分发受该许可证约束的修改版代码时，须履行相应的源代码共享义务。贡献出于自愿，不保证完成日期或回复时间。

欢迎使用英语或土耳其语参与讨论。请参阅[行为准则](CODE_OF_CONDUCT.zh.md)、[支持指南](SUPPORT.zh.md)和[安全政策](SECURITY.zh.md)。

这是独立的社区项目，与 DJI 没有关联，也未获得其认可。产品名称用于标识目标机型。

[按机型记录的 10016 摄像头修复参考](docs/error-10016.zh.md).

电池面板现通过选定的 CP2112 适配器读取 32 个标准 SBS 字段；只有明确选择芯片/参考配置时才读取四个电芯寄存器。面板显示实际值、不可用字段及读取错误，提供本地 JSON/CSV 导出和五张原始电池引脚图。派生比值和电芯差值是测量结果，不是健康判定；通用 SBS 读取仍不提供固件版本，硬件兼容性尚未验证。 [电池指南](docs/battery-service.zh.md).

独立的实验性重启仅适用于 `bq40z50`：须明确确认、重新读取并匹配 TI bq40z50-R2 身份/固件，且设备已有 UNSEALED/FULL ACCESS 服务访问权限。密封锁定、未知或不支持的状态不会收到重启请求。只发送一次请求，不自动重试；传输确认不能证明已经重启（`unverified` 或 `unknown`）。不包含 Unseal、PF 清除或密钥传输流程。测试仅为模拟，未进行实机验证，也不代表支持所有 DJI 电池；设备自报身份无法区分报告相同身份的定制固件。

四标签页电池面板包括状态标志、派生测量、JSON/CSV 导出、当前会话最近 200 次手动读取、五张机型图及原创 CP2112 示意图。更换适配器/配置会清除历史。

连接指南将八种版本的制造商电压规格与尚未验证的外部电源设置分开展示。
