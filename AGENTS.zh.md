# 项目工作规则

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/AGENTS.ar.md)

</div>

语言一致性是用户最高优先级。每项任务前阅读 `docs/languages.md`，运行 `python tools/check_languages.py`，发布前修复缺失或过期翻译。


审阅五种文本后，用 `python tools/record_translation_review.py PAGE_ID` 记录 hash；它不会翻译，不得为掩盖旧内容而刷新。提交/发布前再次检查语言及相关测试，如实说明未完成部分。

保持 API ID、型号代码、可执行命令和原始许可证。文档五语言、目录标签十二语言、PCB 控件两语言，不夸大运行语言或设备支持。范围为 DJI 无人机；原生 PCB 组件存在，完整界面/EXE/真实适配器仍待开发。不要无故改动其他贡献者工作。
