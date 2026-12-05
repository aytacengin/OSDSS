# 主要参考与迁移

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

主要来源 DJI Service Tool 包含连接/协议、型号注册、云台及参数编辑。最初的 OSDSS 基础使用名称/代码元数据和架构经验；现在已把选定正常服务实现迁移为独立库组件。不会整体导入或运行原应用。Python AST 常量提取选定声明：主要 57 个代码、Android 额外 2 个，排除遥控器。hash、差异和板文件名提示见[目录](../src/drone_service/reference_catalog.json)，未确认映射保持 `unmapped`。这不是所有历史备份、二进制或分析文件夹的全面审计。

**已迁移的可执行组件和文件：**`live_transport` 提供明确串口/COM、LibUSB 端点选择和有界 I/O；`identity` 读取飞行器型号。`camera_service.air2` 与 `camera_service.air2s` 迁移正常相机身份读取及只读本地图像检查。`parameter_service` 迁移索引计数/定义/值/列表/备份，并在解析类型和边界、核对确认响应及回读后写入单个数值。参数 CLI 试用配置为 WM231、WM232、WM162 和 WA140。`gimbal_service` 仅迁移 WM162 参考测试范围内的正常零点回中，与普通及高级校准分开。模块记录源文件和适配，运行限制见[正常服务指南](normal-services.zh.md)。

实际参考镜像归档位于 `assets/camera-service/`：Air 2 / WM231 对应 `factory.img`，Air 2S / WM232 对应 `cali.img`。归档保持所提供镜像的内容，并附文件大小/hash 清单。[Air 相机文件](air-camera-files.zh.md)链接各归档并说明型号区别。提供这些文件不等于实现完整 10016 修复。

本次只迁移选定组件，并未迁移原项目全部功能或文件。完整 10016 修复以及完整应用界面/EXE 尚未实现。测试使用模拟连接和本地文件；OSDSS 尚无型号/固件组合经过实机验证。

Android 文件夹与 APK 是不同版本；已检查识别、共享控制流、流程边界，桌面排除和来源测试结果单独记录。[详情](advanced-gimbal.zh.md)。共享高级流程已迁移到 `advanced_gimbal_service`，通过回调提供姿态提示。Android UI、APK 和 Android USB-host/权限层未迁移。

每个组件记录源文件/作者、许可、含厂商二进制的依赖、待解耦的 UI/激活/账户/付费依赖、型号/固件假设、离线测试及独立硬件证据。来源、行为、兼容性未审查前不迁移命令实现；保留许可证和署名。

私人 PDF/PCB 集合原地索引而不分发。查看器许可证不代表文档作者授权。照片、布局与原理图不同，扩展名/名称不证明内容或修订。

DJI Battery Killer 示例文件夹有 EXE/DLL，源码/文档清单未发现源码；行为、支持电池和再分发权待确认，未包含实现或二进制。[dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) 是相关开放工具示例，不是主要来源或依赖。

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](advanced-gimbal.zh.md)。
