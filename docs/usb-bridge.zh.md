# 用于远程无人机连接的 USB Bridge

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/usb-bridge.ar.md)

</div>

USB Bridge 将客户选择的 USB 无人机连接到技术人员的 OSDSS 维修工作区。**客户运行单个 `customer.exe` 文件，技术人员使用主 OSDSS 应用。** 仍需客户批准及对所选无人机的访问授权。

随包 USB Nexus 1.1.3 CLI 通过本地 JSON API 提供配对 USB 传输。OSDSS 提供界面、依赖项安装和临时互联网传输。用户无需操作独立 USB Nexus 桌面。这是连接基础设施，不增加校准引擎或硬件兼容性声明。

<!-- customer-preview:start -->
![OSDSS 客户连接模式 — 简体中文](images/usb-bridge/customer-zh.png)

客户连接向导的离线预览，使用 `customer.exe` 中打包的同一套 Qt 组件。
<!-- customer-preview:end -->

如果 Windows 在技术人员端安装期间要求重启，USB Bridge 会暂停安装和配对。请重启技术人员的电脑，重新打开 OSDSS，然后点击准备 USB 支持以继续。

## 要求与首次准备

技术人员的下载和复制链接按钮使用 [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe)。EXE 直接由 djiservicetool.com 提供，不重定向到 GitHub。将链接发送给客户，由客户下载并打开单个文件。首次使用时选择**准备并继续**，完成 Windows 批准或要求的重启。

- 在 alpha.8 构建格式中，技术人员运行单个 `OSDSS-Service-Test.exe`，其中嵌入应用 DLL、资源、源码、许可证及构建信息。客户使用独立的 `customer.exe` 连接向导。每台电脑仍需安装对应角色的 Windows USB 驱动及服务。
- 客户下载并直接打开 `customer.exe`。技术人员正常启动 `OSDSS-Service-Test.exe` 并打开 USB Bridge。
- 选择**准备**，明确启动随包 USB 支持的安装。OSDSS 管理所需 USB 服务、驱动及 Microsoft 运行时组件；可能需要 Windows 管理员批准或重启。单独复制可执行文件不会安装驱动。
- Alpha.6 列出 USB Nexus 报告的所有 USB 设备，不再按 DJI 厂商筛选。即使只有一个设备，也必须手动选择；刷新会重新加载列表。所选设备消失时不会改用其他设备。USB 串口适配器可能以其底层 USB 设备显示；单独的 COM 端口不是可共享的 USB 设备。未出现在 USB Nexus 清单中的 Windows 设备无法通过此列表共享。列出设备不代表 DJI 服务兼容性。共享仍需批准所选技术人员。

两种模式均支持 12 种界面语言：`en`、`tr`、`zh`、`hi`、`ar`、`de`、`fr`、`it`、`ru`、`sw`、`th` 和 `zh_tw`。GitHub 文档有五种语言。第三方安装消息可能保留原始语言。

## 客户界面一直等待时

请求连接前，请在**两台电脑上**准备 USB 支持：客户需要 USB Nexus 服务器角色，技术人员需要客户端角色和 Windows USB 导入驱动。客户生成连接码并不表示技术人员端已准备好。在发送连接码这一步，客户界面的等待提示表示尚未收到配对请求，不能证明互联网隧道已连接到技术人员端。

如果技术人员界面显示 `setup_required`，说明本地准备检查阻止了配对请求。选择**准备 USB 支持**，完成 Windows 批准和要求的重启，然后刷新状态并再次请求连接。仅在已输入的连接码仍有效时继续使用；过期后请客户生成新码。请求到达后，比较验证代码并取得客户批准，再明确选择并连接共享 USB 设备。

Alpha.8 会在配对开始前的准备检查失败时恢复安装和重试控件。失败的尝试不再被保留为活动会话，已输入的代码和错误提示仍然保留。这项修正不会自动批准客户请求或连接设备。

## 不同互联网连接

客户模式向外建立临时 Cloudflare 隧道，连接本地转发端点。私密连接码包含隧道地址和随机访问令牌。技术人员电脑上的 OSDSS 通过 WSS 转发 USB Nexus TLS 连接。客户模式提供该出站路径；仅安装原版 USB Nexus 不会提供通用 NAT/CGNAT 穿透。

此设计不需要手动转发路由器端口或 cPanel 服务，但依赖可用的出站互联网连接和 Cloudflare 隧道服务。连接码不是永久的简短数字客户 ID。证书验证保持启用。请私下传递连接码，勿写入公开 issue 或操作日志。

## 连接与结束

1. 在客户模式中连接无人机，选择**准备并继续**，完成必要的 Windows 安装批准。
2. 即使列表中只有一个设备，也请手动选择要共享的设备。
3. 创建临时代码并私下发送给技术人员。
4. 技术人员在主 OSDSS USB Bridge 面板输入代码并请求连接。
5. 比较两侧屏幕上的验证代码。客户批准匹配请求，并仅向该技术人员授予所选无人机的访问权限。
6. 技术人员刷新远程列表并连接共享设备。面板区分等待、连接中和已连接状态。
7. 返回维修工作区，刷新 COM 和 USB/LibUSB 列表，选择目标端点并点击**连接**。仅从该端点查询机型与固件。写入或运动仍需遵守现有检查与确认。

默认桌面界面列出所有可用的 COM 和 USB/LibUSB 连接。列出或刷新仅枚举连接，不发送机型或固件查询。选择确切连接并点击**连接**后，才查询该设备的机型与固件，并将其身份与 59 项配置目录匹配。如果所选连接断开或不存在，不会回退到其他设备。列出连接不代表设备受支持；选择连接不验证实体身份或远程来源，也不授权写入或运动。

在技术人员电脑上，刷新维修工作区的连接列表，选择目标 COM 或 USB/LibUSB 端点并点击**连接**。仅查询所选端点。**已验证的远程连接**标签需要关联桥接来源的证据；仅手动选择不足以证明来源，未验证时显示**来源未验证**。连接丢失时绝不将目标切换至其他设备。

高级校准仍需要独立且预先存在的遥控器 relay `127.0.0.1:40007`；选择 COM/LibUSB 连接或使用 USB Bridge 不会创建该 relay。刷写或模式切换可能改变 USB PID、接口或 COM 地址。不承诺跨越这些变化自动继续：请刷新列表、明确选择重新出现的连接，并在后续操作前检查其身份。远程传输可用不代表每个维修模块都能远程工作，也不证明机型与固件组合已通过硬件验证。

结束连接前请停止活动中的无人机操作。客户模式的**结束连接**或技术人员面板的**结束会话**会关闭隧道，并尝试撤销本会话的共享及连接。已信任的对端记录保留。会话期间保持客户模式打开；技术人员可切换 OSDSS 模块而不中断 USB 会话。连接码一小时后到期。

强制退出可能在原生 USB 服务中留下状态。若无法确认清理完成，请在新会话前检查连接状态。丢失完成消息不证明无人机操作成功。

## 验证与当前限制

自动检查覆盖 API 处理、本地 TLS 配对、指定对端访问、二进制流传输及清理。两个原生 USB Nexus 演示进程验证了配对与模拟连接生命周期；这些不是实体设备测试。

源码 `d3f3c0674adce2de23f32d22dc60b3e906ad310d` 的验证记录包括打包主 EXE 自检及全部 12 种客户模式语言检查。在 Windows Sandbox 中，生产版 Python `CustomerTunnel` 和 `TechnicianTunnel` 代码通过正常 TLS 证书验证，完成了**五次公网 WSS 往返，共 196,896 字节有效载荷**；所有数据均匹配，两个转发进程也已停止。这是超出先前独立 .NET 探针范围的生产 Python 传输证据，但不代表原生 USB 传输或无人机操作。

该软件包也完成了安装检查。Microsoft Visual C++ 的 Minimum 和 Additional 组件首次安装耗时 **242 秒**；辅助程序原有的 180 秒超时已调整为 600 秒。在同一个 Sandbox 中已有 Visual C++ 14.52 的情况下，主 EXE 的服务器安装辅助入口以**退出码 0、耗时 4.01 秒**完成。首次签名客户端驱动安装返回 3010，要求正常重启；未手动修改重启标记，正常重启后客户端辅助程序以**退出码 0、耗时 1.90 秒**完成，`usbnexus`、`VBoxUSBMon`、`usbip2_ude` 和 `usbip2_filter` 均为 Running。未打开 USB Nexus 桌面或 NSIS 安装界面。由于 Sandbox 显示无响应，通过正常登录的 Windows 会话调用主 EXE 的命令入口启动安装；未测试点击界面安装按钮的路径。

记录中的 d3f3c067 结果描述的是先前安装与隧道组件，并不验证新的单文件客户分发或当前安装协调程序。每个版本分别记录自己的打包 EXE 与安装检查。先前虚拟 USB 测试通过五次 WinUSB 传输，共 4,450 字节，但 USB Nexus 未列出该导入设备。原生 USB 传输、实体 DJI 操作及机型/固件兼容性仍未验证。配对、安装、USB 连接和维修操作完成是不同结果。

## 部署客户下载路由

将同一次构建中已验证的 `customer.exe` 和 `customer-build-manifest.json` 上传至 GitHub Releases 及 `/public_html/api/download/`。同时将 `server/download/.htaccess` 上传至该目录。网站通过 HTTPS 提供实际 EXE 文件，无需 PHP。迁移时删除旧的 `customer.php` 重定向文件。

每个版本都应在同一次发布操作中上传两份文件。先用临时文件名上传新的服务器 EXE，完成后再重命名为 `customer.exe`，避免未完成的传输替换当前下载。没有自动 GitHub-cPanel 同步；必须完成两次上传及验证。

确认网站返回 HTTP 200 且没有 Location 标头，下载完整文件，并将大小和 SHA-256 与构建清单及 GitHub 文件比较。两者一致后才宣布完成。网站现有的防盗链和 User-Agent 规则仍适用；使用普通浏览器或 OSDSS-Digitech 发布验证客户端。

## 从源码运行与构建

构建电脑需要 Windows x64、Python 3.11 和 7-Zip。7-Zip 仅用于构建时解压已验证的上游安装包，客户无需安装。自定义位置可用 `python tools/prepare_usb_bridge.py --seven-zip ABSOLUTE_PATH_TO_7Z_EXE` 指定。

在仓库根目录准备固定依赖并构建主 Windows 软件包：

```powershell
python -m pip install -r tools/windows-build-requirements.txt
python tools/prepare_usb_bridge.py
python tools/build_windows.py
```

准备好上述固定依赖后，构建客户 EXE。将 `FULL_COMMIT_SHA` 替换为准确的 40 字符源码修订。客户电脑只需生成的 `customer.exe`：

```powershell
python tools/build_usb_bridge_customer.py --offline --source-commit FULL_COMMIT_SHA --version 0.1.0-alpha.8 --output-dir .test-output/usb-bridge-customer
```

`.test-output/usb-bridge-customer/dist/customer.exe`

从客户向导自己的源码入口直接运行：

```powershell
python apps/usb-bridge-customer/main.py --language zh
python apps/usb-bridge-customer/main.py --self-check customer-check.json --language zh
```

Alpha.8 为技术人员主应用提供单个 `OSDSS-Service-Test.exe`，为客户连接向导提供独立的单个 `customer.exe`。客户 EXE 内嵌 `customer-package.json` 和 `customer-compliance.zip`，后者包含应用源码、许可证声明及所需上游源码归档。可选导出：`customer.exe --export-compliance customer-compliance.zip`；不会覆盖现有文件。单独的源码、合规归档和构建清单不是运行客户应用的必要文件。可用文件列于 [Releases](https://github.com/aytacengin/OSDSS/releases)。

## 源码与声明

集成针对 USB Nexus 1.1.3，源码提交为 `5607c00f30049df88dad6d1fbc92449eb50ff681`。未修改的 CLI 和完整上游源码保留 GPL-3.0-or-later 声明。USB 驱动、usbip-win2、cloudflared 和 Microsoft 运行时保留各自供应商许可证。无需 AirForge 可执行文件或修改后的服务。

[第三方声明](../THIRD_PARTY_NOTICES.zh.md) · [界面指南](../examples/reference-ui/README.zh.md) · [连接架构](architecture.zh.md)

[coder: aytacengin](https://github.com/aytacengin/OSDSS)

## DNS 与虚拟设备故障排查

2026-12-07，测试 Sandbox 的 DNS 将临时隧道主机名解析为路由器地址 `192.168.1.1`。路由器随后提供 ZTE 证书，TLS 正确地拒绝了该证书。查询 Cloudflare DNS 则返回隧道的公网地址。仅将 Sandbox 网卡的 DNS 改为 `1.1.1.1` / `1.0.0.1` 并清除 DNS 缓存，即解决了此测试网络故障；宿主机和路由器设置未变。不要通过关闭证书验证或信任路由器证书来规避此问题。新生成的临时主机名也可能需要短暂等待才能解析。

随后，已发布 alpha.6 中未经修改的传输代码通过公网 WSS 隧道完成两次全新单 Sandbox 测试和一次宿主 Windows 到 Sandbox 测试。每次都通过签名的 Windows 驱动程序导入模拟 USB/IP 设备，并验证五次 WinUSB 回环传输，每次测试共 4,450 字节。设备分离和隧道清理均完成。USB 来源是测试装置，并非 Nexus 物理设备导出或 Nexus 配对；这些测试不能验证处于不同互联网连接下的两台物理电脑或无人机维修操作。刻意缩短的协议头探测还产生了一条连接重置诊断记录；随后的原生导入与所有回环传输均通过。

USB Nexus 1.1.3 为避免循环共享，会将已通过 `usbip2_ude` 导入的设备排除在本地共享列表之外。因此，模拟 USB/IP 设备在 Windows 中可见，并不意味着 Nexus 可以再次导出它。本测试没有取消该排除规则。DNS 修正无需新的 EXE。

### Nexus 配对集成测试 — 2026-12-07

后续测试在一个 Windows Sandbox 中使用两个隔离的 USB Nexus 1.1.3 身份及上游 `--demo` 模拟 USB 后端。技术人员使用已发布的 alpha.6 主 EXE；客户侧在明确标注为测试的启动器中使用未经修改的 OSDSS 客户面板，API 调用器选择独立的本地命名管道。未使用 OSDSS 离线预览模式。公网 WSS 隧道传输了真实的 Nexus 配对和设备访问协议。两侧显示一致的验证码；客户批准后，仅共享四个测试设备中选定的模拟 Cruzer Blade。OSDSS 主面板请求连接，Nexus 返回 `attached`，客户面板显示技术人员已连接。独立 API 读取确认了双方信任、不同身份以及仅授予选定技术人员的访问权限。客户断开后共享被撤销；技术人员结束会话后连接记录被清除。两个测试进程均已停止，Sandbox 的正常服务已恢复。该测试验证配对、选择、访问控制和界面会话流程，不验证物理 USB 导出/导入、无人机命令、两台物理电脑或完整的已发布 customer.exe 软件包。本次隔离测试无需重启宿主机或安装宿主机驱动。
