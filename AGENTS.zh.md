# 项目工作规则

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。校准窗口显示当前步骤、用时和回复数。

语言一致性是用户最高优先级。每项任务前阅读 `docs/languages.md`，运行 `python tools/check_languages.py`，发布前修复缺失或过期翻译。


审阅五种文本后，用 `python tools/record_translation_review.py PAGE_ID` 记录 hash；它不会翻译，不得为掩盖旧内容而刷新。提交/发布前再次检查语言及相关测试，如实说明未完成部分。

保持 API ID、型号代码、可执行命令和原始许可证。文档五语言、目录标签十二语言、PCB 控件两语言，不夸大运行语言或设备支持。范围为 DJI 无人机。已有原生 PCB 组件和实验性的正常串口/LibUSB 服务运行代码。部分参数操作和 WM162 云台回中可调用；各机型配置按操作和固件版本记录实机验证结果。完整 10016 修复及全部维修模块的完整覆盖仍待开发；Windows 包是实验性 alpha 版本。区分实现可用性与硬件兼容性。不要无故改动其他贡献者工作。

Android 参考程序识别的 23 个机型代码可使用高级校准。启动位于 `127.0.0.1:40007` 的已授权本地遥控器中继，然后打开高级云台校准并按提示摆放无人机。该 Android 列表中没有 Spark。各机型与固件仍需实机验证。 [高级校准指南](docs/advanced-gimbal.zh.md)

参考界面和目录标签提供 12 种语言：`en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`。GitHub 文档/表单有五种语言；现有 PCB 控件支持英语/土耳其语。CLI 帮助为英语；技术日志保留其源语言。OSDSS 通过 COM 或 LibUSB 自动识别 DJI 无人机，并在固定顶栏显示型号和端口。连接期间只检查端口是否仍然存在。USB 设备列表位于客户的 USB Bridge 界面。`--demo` 使用四个离线样例；截图/自检模式不探测硬件。 已有本地 Windows x64 alpha 测试包。GitHub 上尚未发布 OSDSS 维修应用的稳定 EXE 版本。此 alpha 包含已实现的服务；完整覆盖 11 个模块仍需补充服务引擎及集成。 [界面指南](examples/reference-ui/README.zh.md).
