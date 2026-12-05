# 库版本发布

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

发布源代码与 Python 库，含可选原生 PCB 组件；完整桌面应用/EXE 尚无。每次修改和发布前先运行语言检查，同时更新受影响的五种文本。

开发期间写入 CHANGELOG 的 `Unreleased`，形成一致且已测试的增量才发布，不必每个 commit 发布。早期 `0.x` API 可变化，须明确说明。检查干净安装、测试、打包的配置/翻译、文档示例和准确标签 commit。硬件声明需要独立型号/固件证据。

发布说明应含版本号、具体改动、已实现功能范围、设备/固件及证据（或尚无硬件操作）、离线测试链接和平台、独立硬件报告、已知限制和未测环境、升级所需 API/配置变化及贡献者。

源代码快照不是测试过的固件包。GitHub 自动生成的 ZIP 是仓库文件归档，不是可执行应用。
