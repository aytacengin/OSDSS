# 在 GitHub 管理项目

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/github-rehberi.ar.md)

</div>

GitHub 保存源码、改动、测试和讨论。Code 是文件/欢迎页；Issues 是错误/建议/问题/测试；Pull requests 是改动提案；Actions 是自动检查；Releases 是所选版本说明；Commits 是修改历史。

在相关 issue 下回复，不必私信。先判断类型，必要时询问 commit、系统、型号/固件及实际结果；未审查的报告不能说已确认。添加合适标签，修复时链接 commit/PR，根据结果关闭。[回复草稿](reply-templates.zh.md)不是自动发送。可以让助手解释或起草，但发送某条回复到某个 issue 需明确授权；项目没有自动回复或持续监控机器人。

贡献者 Fork、克隆、建分支并提 PR。审查说明、diff、检查结果，必要时要求修改再 Merge；PR 不自动替换主项目，也无需分享密码或管理员权限。

Actions → Offline tests 中绿为对应离线检查通过、红为失败、运行中尚无结论。它不连接真实无人机，硬件报告需另审。语言检查先运行，每页五语言应同步。

`0.1.0`、`0.1.1`、`0.2.0` 可区分早期版本、修复和较大变化。`1.0.0` 应代表 API/范围足够稳定，而非支持所有设备。目前 `0.1.0.dev0` 表示开发，无稳定发布；不必每次 commit 发 release。从一个型号的小操作开始，公开跟踪、清晰任务、可重现安装与有用回复有助于建立信任。
