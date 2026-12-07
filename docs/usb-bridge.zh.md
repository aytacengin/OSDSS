# 用于远程无人机连接的 USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge 通过 USB Nexus，将客户选定的 USB 无人机连接到技术人员的电脑。技术人员随后使用 OSDSS 现有的设备检测和维修控件。它是连接基础设施，不会新增校准引擎，也不会改变各型号支持的操作。

本集成面向源代码修订版本 `5607c00f30049df88dad6d1fbc92449eb50ff681` 的 **USB Nexus 1.1.3**。OSDSS 通过官方 JSON API 命令与其本地服务通信。电脑配对和加密 USB 连接由 USB Nexus 负责。无需 AirForge 二进制文件或其修改版服务。

<!-- customer-preview:start -->
![客户连接向导 — 简体中文](images/usb-bridge/customer-zh.png)

第一步的离线预览，使用与 `customer.exe` 相同的 Qt 界面组件生成。
<!-- customer-preview:end -->


## 两台电脑的要求

- Windows x64、USB Nexus 服务及相应的 USB 驱动程序。请明确运行未经修改的上游安装程序：客户使用服务器角色共享设备，技术人员使用客户端角色访问远程设备。仅复制 `customer.exe` 不会安装这些依赖项。
- 两台电脑均可访问互联网。客户启动程序通过临时 Cloudflare 隧道公开本地转发端点；连接码包含隧道地址和随机访问令牌。技术人员的本地转发器通过 WSS 传输 USB Nexus TLS 连接。无需手动开放路由器端口或配置 cPanel 服务。隧道可用性依赖 Cloudflare；连接码不是永久的短数字客户 ID。
- 客户通过 USB 连接的无人机。客户设备列表仅显示 DJI USB 厂商 ID `0x2ca3`；该标识只是筛选条件，不能证明无人机型号。维修操作前，OSDSS 仍会读取并检查型号身份。

构建生成内嵌运行组件的 `customer.exe`，以及独立的 `licenses/` 和 `corresponding-source/` 目录。请分发整个文件夹，让接收者获得原始声明及对应源码。USB 支持安装程序仅在明确执行安装操作后运行；可能需要管理员批准或重新启动。

## 连接客户与技术人员

1. 客户打开 `customer.exe`，选择语言并通过 USB 连接无人机。简洁的向导窗口每次显示一个步骤。使用 **下一步** 继续；若缺少 USB 支持，安装步骤会提供明确启动内置安装程序的选项。
2. 如果只发现一个 DJI USB 设备，会自动选中；若有多个，客户需先选择目标无人机再继续。此步骤不会共享设备。
3. 下一步生成私密连接码。客户复制并发送给指定技术人员。不要将连接码粘贴到公开问题或日志中。
4. 技术人员打开 OSDSS 内的 USB Bridge 区域，输入连接码并请求连接。客户窗口自动进入显示技术人员请求及验证码的步骤。
5. 双方比较验证码。客户通过 **批准并共享无人机**，在一次明确操作中接受匹配的请求并允许该技术人员访问所选无人机。访问列表包含该技术人员的指纹，其他本地 USB 设备不会自动共享。
6. 技术人员刷新远程列表并连接共享的无人机。实际已连接状态与等待或连接中状态分开显示。客户窗口显示当前会话状态和 **结束连接**。
7. 技术人员返回维修工作区并运行 OSDSS 设备检测。现有型号检查以及写入或运动确认仍然适用。配对、USB 连接和完成无人机维修是不同的状态。

停止活动的无人机维修操作后，使用客户窗口中的 **结束连接** 或 OSDSS 中的 **结束会话**。正常清理会关闭隧道，并尝试撤销本会话的共享和连接。已有的可信电脑会保留。强制终止可能使 USB Nexus 服务状态残留；若无法确认清理完成，请检查 USB Nexus 中的共享设备和连接。使用期间保持客户窗口和 OSDSS 打开。技术人员可以在 OSDSS 模块间切换，而不结束 USB 会话。连接码一小时后过期；过期后如需新连接，请生成新代码。

## 连接能够证明什么

配对成功表示电脑之间已建立信任。USB 设备已连接表示 USB Nexus 连接已建立。两者都不能证明校准、固件安装或其他无人机操作成功。这些结果来自相应的 OSDSS 维修日志。

软件检查覆盖集成契约和故障处理。另一次检查使用临时身份，通过回环 TLS 连接两个未经修改的 USB Nexus 演示服务，验证了匹配码批准、共享前拒绝访问、指定电脑访问、模拟 USB 连接、断开与撤销共享。该检查没有安装驱动或操作物理 USB 设备。型号/固件兼容性仍需要使用真实 DJI 无人机进行双电脑测试。网络中断或无人机切换 USB 模式可能使连接断开；不要将没有完成结果理解为成功。

本地 WebSocket 转发测试也已通过。测试环境不信任证书链，因此未能验证经公共 Cloudflare 隧道的往返传输；没有关闭证书验证。公共互联网传输和真实无人机维修仍需端到端验证。

## 从源码运行与构建

在仓库根目录使用锁定的 Windows 构建环境，准备已验证依赖并构建客户应用。`--offline` 要求完整且已验证的缓存，不会下载文件。输出：`.test-output/usb-bridge-client/customer.exe`。依赖锁、构建脚本和源码保留在 GitHub，测试分发包列于 [Releases](https://github.com/aytacengin/OSDSS/releases)。

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_usb_bridge_client.py --offline
```

```powershell
python apps/usb-bridge-client/main.py --language zh
python apps/usb-bridge-client/main.py --self-check --language zh
```

## 源代码与许可证

[USB Nexus 源代码](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) 使用 GPL-3.0-or-later 许可证。依赖锁定记录列出所选上游软件包及其哈希值。原始源码归档和声明随客户分发包提供。驱动组件保留各自的上游声明。[第三方声明](../THIRD_PARTY_NOTICES.zh.md)。

[界面指南](../examples/reference-ui/README.zh.md) · [连接架构](architecture.zh.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)
