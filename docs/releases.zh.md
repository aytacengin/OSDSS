# 源码与桌面版本发布

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Alpha.6 列出 USB Nexus 报告的所有 USB 设备，不再按 DJI 厂商筛选。即使只有一个设备，也必须手动选择；刷新会重新加载列表。所选设备消失时不会改用其他设备。USB 串口适配器可能以其底层 USB 设备显示；单独的 COM 端口不是可共享的 USB 设备。未出现在 USB Nexus 清单中的 Windows 设备无法通过此列表共享。列出设备不代表 DJI 服务兼容性。共享仍需批准所选技术人员。

Alpha.5 为两个 Windows EXE、窗口标题和任务栏条目添加统一的 OSDSS 无人机图标。原创 SVG、PNG 和多分辨率 ICO 位于 `assets/branding`。应用继续支持 12 种界面语言，文档支持五种语言。


项目包含 Python 库、原生 Qt 技术人员应用，以及 Windows x64 单文件客户应用 **`customer.exe`**。技术人员使用主 OSDSS 软件包；客户只需下载并打开 `customer.exe`。准备 USB 支持可能需要 Windows 管理员批准或重启。实验文件通过 [GitHub Releases](https://github.com/aytacengin/OSDSS/releases) 分发；请检查匹配版本的文件及验证说明。这些不是稳定版本或硬件兼容性证据。参阅 [USB Bridge 指南](usb-bridge.zh.md)。

配置的客户下载地址是 [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe)。EXE 与对应源码文件由 GitHub Releases 托管。网站部署与验证请参阅 [USB Bridge 指南](usb-bridge.zh.md)。

每次修改和发布前先运行语言检查，同时更新受影响的五种文本。

开发期间写入 CHANGELOG 的 `Unreleased`，形成一致且已测试的增量才发布，不必每个 commit 发布。早期 `0.x` API 可变化，须明确说明。检查干净安装、测试、打包的配置/翻译、文档示例和准确标签 commit。硬件声明需要独立型号/固件证据。

发布说明应含版本号、具体改动、已实现功能范围、设备/固件及证据（或尚无硬件操作）、离线测试链接和平台、独立硬件报告、已知限制和未测环境、升级所需 API/配置变化及贡献者。

源代码快照不是测试过的固件包。GitHub 自动生成的 ZIP 是仓库文件归档，不是可执行应用。
