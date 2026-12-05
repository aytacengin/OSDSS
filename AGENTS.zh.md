# 项目工作规则

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

语言一致性是用户最高优先级。每项任务前阅读 `docs/languages.md`，运行 `python tools/check_languages.py`，发布前修复缺失或过期翻译。


审阅五种文本后，用 `python tools/record_translation_review.py PAGE_ID` 记录 hash；它不会翻译，不得为掩盖旧内容而刷新。提交/发布前再次检查语言及相关测试，如实说明未完成部分。

保持 API ID、型号代码、可执行命令和原始许可证。文档五语言、目录标签十二语言、PCB 控件两语言，不夸大运行语言或设备支持。范围为 DJI 无人机。已有原生 PCB 组件和实验性的正常串口/LibUSB 服务运行代码。部分参数操作和 WM162 云台回中可调用；OSDSS 尚无任何型号/固件组合经过实机验证。完整 10016 修复及全部维修模块的完整覆盖仍待开发；Windows 包是实验性 alpha 版本。区分实现可用性与硬件兼容性。不要无故改动其他贡献者工作。

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](docs/advanced-gimbal.zh.md)。

参考界面和目录标签提供 12 种语言：`en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`。GitHub 文档/表单有五种语言；现有 PCB 控件支持英语/土耳其语。CLI 帮助为英语；技术日志保留其源语言。默认界面模式在明确选择设备后可调用已实现的实验性服务；`--demo` 禁用设备操作。 Windows x64 测试版本：[v0.1.0-alpha.1](https://github.com/aytacengin/OSDSS/releases/tag/v0.1.0-alpha.1)。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。 [界面指南](examples/reference-ui/README.zh.md).
