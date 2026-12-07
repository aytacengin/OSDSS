# 用于远程无人机连接的 USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge 将客户选择的 USB 无人机连接到技术人员的 OSDSS 维修工作区。**两种角色使用同一个 OSDSS 可执行文件。** 客户模式是简洁的连接向导；技术人员模式是现有维修应用。不单独分发 `customer.exe`。

随包 USB Nexus 1.1.3 CLI 通过本地 JSON API 提供配对 USB 传输。OSDSS 提供界面、依赖项安装和临时互联网传输。用户无需操作独立 USB Nexus 桌面。这是连接基础设施，不增加校准引擎或硬件兼容性声明。

<!-- customer-preview:start -->
![OSDSS 客户连接模式 — 简体中文](images/usb-bridge/customer-zh.png)

使用主 OSDSS 可执行文件相同 Qt 控件渲染的客户模式离线预览。
<!-- customer-preview:end -->

## 要求与首次准备

- 两台电脑均使用完整的 Windows x64 OSDSS 软件包。请将可执行文件、`_internal`、许可证及附带文件保存在一起。
- 客户打开 `OSDSS Customer Mode.cmd`，由其启动 `OSDSS-Service-Test.exe --customer`。技术人员正常启动 `OSDSS-Service-Test.exe` 并打开 USB Bridge。
- 选择**准备**，明确启动随包 USB 支持的安装。OSDSS 管理所需 USB 服务、驱动及 Microsoft 运行时组件；可能需要 Windows 管理员批准或重启。单独复制可执行文件不会安装驱动。
- 将客户的 DJI 无人机通过 USB 连接。设备列表按 DJI USB 厂商 ID `0x2ca3` 筛选；它表示候选设备，并不验证机型。OSDSS 在维修操作前仍检查实际机型身份。

两种模式均支持 12 种界面语言：`en`、`tr`、`zh`、`hi`、`ar`、`de`、`fr`、`it`、`ru`、`sw`、`th` 和 `zh_tw`。GitHub 文档有五种语言。第三方安装消息可能保留原始语言。

## 不同互联网连接

客户模式向外建立临时 Cloudflare 隧道，连接本地转发端点。私密连接码包含隧道地址和随机访问令牌。技术人员电脑上的 OSDSS 通过 WSS 转发 USB Nexus TLS 连接。客户模式提供该出站路径；仅安装原版 USB Nexus 不会提供通用 NAT/CGNAT 穿透。

此设计不需要手动转发路由器端口或 cPanel 服务，但依赖可用的出站互联网连接和 Cloudflare 隧道服务。连接码不是永久的简短数字客户 ID。证书验证保持启用。请私下传递连接码，勿写入公开 issue 或操作日志。

## 连接与结束

1. 在客户模式中连接无人机，选择**准备并继续**，完成必要的 Windows 安装批准。
2. 只有一个 DJI USB 候选设备时自动选择；多个设备时选择目标无人机。仅检测不会共享设备。
3. 创建临时代码并私下发送给技术人员。
4. 技术人员在主 OSDSS USB Bridge 面板输入代码并请求连接。
5. 比较两侧屏幕上的验证代码。客户批准匹配请求，并仅向该技术人员授予所选无人机的访问权限。
6. 技术人员刷新远程列表并连接共享设备。面板区分等待、连接中和已连接状态。
7. 返回维修工作区，运行正常的 OSDSS 设备检测。现有机型检查以及写入和运动确认仍适用。

结束连接前请停止活动中的无人机操作。客户模式的**结束连接**或技术人员面板的**结束会话**会关闭隧道，并尝试撤销本会话的共享及连接。已信任的对端记录保留。会话期间保持客户模式打开；技术人员可切换 OSDSS 模块而不中断 USB 会话。连接码一小时后到期。

强制退出可能在原生 USB 服务中留下状态。若无法确认清理完成，请在新会话前检查连接状态。丢失完成消息不证明无人机操作成功。

## 验证与当前限制

自动检查覆盖 API 处理、本地 TLS 配对、指定对端访问、二进制流传输及清理。两个原生 USB Nexus 演示进程验证了配对与模拟连接生命周期；这些不是实体设备测试。

较早的客户模式代码在干净 Windows Sandbox 中通过了 12 种语言自检及五种语言截图检查。独立 .NET ClientWebSocket 探针在正常 TLS 验证下通过了 30 字节公网 WSS 回显测试；这不证明打包 Python 应用完整的远程 USB 路径。宿主测试环境发生过证书链错误，未关闭验证。

虚拟 USB 设备成功在 Windows 中枚举，并通过五次 WinUSB 回显传输，共 4,450 字节。USB Nexus 未列出该导入的虚拟设备，因此未验证 OSDSS 客户设备选择或真实 DJI 操作。较早的原版服务安装在服务启动超时后需要重试。集成安装和合并后的可执行文件仍需独立的干净安装验证。

尚未在实体硬件上验证任何 OSDSS 无人机/机型/固件组合。配对、USB 连接和完成无人机维修操作是不同结果。

## 从源码运行与构建

构建电脑需要 Windows x64、Python 3.11 和 7-Zip。7-Zip 仅用于构建时解压已验证的上游安装包，客户无需安装。自定义位置可用 `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE` 指定。

在仓库根目录准备固定依赖并构建主 Windows 软件包：

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

从同一源码入口直接打开客户模式：

```powershell
python examples/reference-ui/main.py --customer --language zh
python examples/reference-ui/main.py --customer --self-check customer-check.json --language zh
```

主软件包包含客户模式所需的 USB 支持载荷与 cloudflared，以及原始声明、源码归档和构建清单。请分发完整软件包。可用测试包列于 [Releases](https://github.com/aytacengin/OSDSS/releases)。

## 源码与声明

集成针对 USB Nexus 1.1.3，源码提交为 `5607c00f30049df88dad6d1fbc92449eb50ff681`。未修改的 CLI 和完整上游源码保留 GPL-3.0-or-later 声明。USB 驱动、usbip-win2、cloudflared 和 Microsoft 运行时保留各自供应商许可证。无需 AirForge 可执行文件或修改后的服务。

[第三方声明](../THIRD_PARTY_NOTICES.zh.md) · [界面指南](../examples/reference-ui/README.zh.md) · [连接架构](architecture.zh.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
