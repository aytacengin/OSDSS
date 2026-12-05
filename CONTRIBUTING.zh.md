# 贡献指南

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/CONTRIBUTING.ar.md)

</div>

OSDSS 当前只面向 DJI 无人机，不包含遥控器或其他品牌。欢迎用英语或土耳其语提交 issue 和 PR。

**每次修改前先运行** `python tools/check_languages.py`。同时更新受影响页面的五种语言、语言导航和审阅记录，发布前再次检查。请阅读[语言规则](docs/languages.zh.md)。

1. 阅读 [README](README.zh.md)，寻找 `good first issue`、`help wanted`，或提出新建议。
2. 在 issue 中讨论范围；维护者确认前，任务不算被认领。
3. Fork、克隆并建立分支，按说明安装，运行 `python -m unittest discover -s tests -v`。
4. 提交 PR，说明问题、修改、验证结果并关联 issue。PR 不会自动覆盖主项目；维护者可能要求修订。

服务模块位于 `src/drone_service/modules/`，每个机型的 JSON 配置位于 `src/drone_service/profiles/`。已有可选原生 PCB 组件；完整应用界面和 EXE 打包尚未实现。

必须明确声明每个模块与操作，包括 `planned` 或 `unsupported`。读与写、Vision 与 ToF、普通与高级云台校准分别验证。标记 `verified` 需要准确固件版本与证据。相似名称、共同 USB PID 或其他工具的菜单都不能证明兼容。区分参考声明与实现状态，保留冲突代码，未知模式前提保持 `unknown`。使用共享连接/会话层，为所修复的行为添加适当回归测试。参见[配置](docs/device-profiles.zh.md)和[测试](docs/testing.zh.md)。

主要参考是 DJI Service Tool。每次迁移一个可理解组件，记录来源、依赖与再分发许可；不要整套复制应用。保留第三方许可证及署名。使用合成或经审查匿名化的样本，删除凭据、设备序列号、账户资料和无关捕获。[迁移指南](docs/reference-migration.zh.md)。

大型架构调整先讨论，PR 保持聚焦并说明未知项。审查涵盖正确性、证据、许可与文档，不承诺响应时间。提交自己的贡献表示按 GPLv3 提供，但不转移所有权；不要提交无权分享的代码。
