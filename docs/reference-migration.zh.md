# 主要参考与迁移

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

主要来源 DJI Service Tool 包含连接/协议、型号注册、云台及参数编辑。OSDSS 不导入或运行原应用，仅使用名称/代码元数据和架构经验。Python AST 常量提取选定声明：主要 57 个代码、Android 额外 2 个，排除遥控器。hash、差异和板文件名提示见[目录](../src/drone_service/reference_catalog.json)，未确认映射保持 `unmapped`。这不是所有历史备份、二进制或分析文件夹的全面审计。

Android 文件夹与 APK 是不同版本；已检查识别、共享控制流、流程边界，桌面排除和来源测试结果单独记录。[详情](advanced-gimbal.zh.md)。未迁移 Android UI、APK 或设备命令。

每个组件记录源文件/作者、许可、含厂商二进制的依赖、待解耦的 UI/激活/账户/付费依赖、型号/固件假设、离线测试及独立硬件证据。来源、行为、兼容性未审查前不迁移命令实现；保留许可证和署名。

私人 PDF/PCB 集合原地索引而不分发。查看器许可证不代表文档作者授权。照片、布局与原理图不同，扩展名/名称不证明内容或修订。

DJI Battery Killer 示例文件夹有 EXE/DLL，源码/文档清单未发现源码；行为、支持电池和再分发权待确认，未包含实现或二进制。[dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) 是相关开放工具示例，不是主要来源或依赖。
