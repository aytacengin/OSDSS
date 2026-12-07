# 语言与每次更新的首项检查

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.ar.md)

</div>

欢迎页、技术指南、机型表、贡献/支持/安全、路线图、日志、PR 模板和项目规则等所有文档及 issue 表单均有英语、土耳其语、简体中文、印地语和阿拉伯语。顶部导航打开同一页/表单的翻译。

1. 编辑前运行 `python tools/check_languages.py`，发布前修复现存缺失或过期翻译。
2. 同次修改更新英文及四份译文，使行为、数量、示例、前提和限制一致；表单也一起更新。
3. 新页面家族及五条路径登记到 `docs/translation-status.json`，顶部保留导航，相关文档链接对应语言。
4. 审阅后对每个家族运行 `python tools/record_translation_review.py PAGE_ID`，表单用 `form:FORM_ID`。它只记录 hash，不翻译或验证含义，不能掩盖未完翻译。
5. 再运行语言检查和相关测试。GitHub Actions 先语言后包测试，每次发布须通过。

检查可发现缺文件、导航、坏文档链接及审阅后变动；翻译质量/含义仍需人工审查，欢迎社区改进。

参考界面和目录标签提供 12 种语言：`en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`。GitHub 文档/表单有五种语言；现有 PCB 控件支持英语/土耳其语。CLI 帮助为英语；技术日志保留其源语言。OSDSS 通过 COM 或 LibUSB 自动识别 DJI 无人机，并在固定顶栏显示型号和端口。连接期间只检查端口是否仍然存在。USB 设备列表位于客户的 USB Bridge 界面。`--demo` 使用四个离线样例；截图/自检模式不探测硬件。 [界面指南](../examples/reference-ui/README.zh.md).

保持模块/操作 ID、型号、状态、命令和文件名不变，脚本使用稳定键而非翻译标签。保留原许可证；阿拉伯语可右到左，命令左到右。十二目录键须一致，语言修改不得影响设备通信。

## 命令与 API 示例

```bash
python tools/check_languages.py
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```
