# 路线图

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/ROADMAP.ar.md)

</div>

这是工作顺序，不承诺交付日期；支持取决于证据审查及贡献者时间。

**已完成基础：**公开仓库/GPLv3、11 个模块定义、排除遥控器的 59 个代码配置、离线 CLI/配置检查/测试、五语言文档与表单及优先语言检查、ASCII 标识、本地 PDF/PCB 索引而不分发私人文件、十二语言目录标签。[首次测试](https://github.com/aytacengin/OSDSS/actions/runs/47543513334)通过；共享传输契约及合成身份/重连模型已建立。

**已实现实验性集成：**已迁移选定的 DJI Service Tool 组件并记录来源和依赖。串口/COM 与 LibUSB 支持明确端点选择、有界 I/O 和型号查询，并以模拟驱动测试。Air 2/Air 2S 相机身份读取为只读；WM231 的 `factory.img` 与 WM232 的 `cali.img` 分别提供参考归档。已实现索引参数计数、读取、列表、备份及检查元数据、确认响应和回读的单个数值写入；CLI 试用配置为 WM231、WM232、WM162 和 WA140。已实现 WM162 参考测试范围内的正常零点回中，与普通/高级校准分开。API、选择、超时和断线行为已有文档及可复现离线测试。[正常服务](docs/normal-services.zh.md)、[Air 参考文件](docs/air-camera-files.zh.md)。

**下一步验证：**收集准确型号/固件的独立实机报告；OSDSS 尚无组合经过实机验证。未来自动重连/模式转换运行代码须独立于现有离线会话模型实现并验证。每个新增组件迁移前继续审查来源、依赖和分发条件。

**电池诊断已实现：**CP2112/SBS 只读后端、三个读取配置（`sbs`、`bq40z50`、`battery-killer-reference`）、后两个配置的电芯电压读取、状态解析及本地 JSON/CSV 报告均已实现。这些配置不识别电池/BMS 型号或固件，也不构成硬件兼容性证据。电池参数写入、Unseal 和 PF 清除尚未实现。参见[电池服务](docs/battery-service.zh.md)。

**有条件的 BMS 重启已实现：**仅限 `bq40z50`，须明确确认、重新读取并匹配 TI bq40z50-R2 身份/固件，且已有 UNSEALED/FULL ACCESS 服务访问权限。密封锁定/未知/不支持的状态不发送请求。只发送一次，不自动重试；传输确认仍为 `unverified`，不确定的结果为 `unknown`。测试仅为模拟，未验证实机支持或所有 DJI 电池的支持；设备自报身份无法区分定制固件。

**待实现模块：**通用普通云台校准及完成证据；验证已实现高级 relay 流程的准确机型/固件及模式前提，并将设备端中止与取消监测分开实现；机型模式进入/退出和验证；错误诊断、完整 10016 修复及修复后清除；对现有参数读/单个数值写入进行准确型号/固件实机验证并扩展元数据支持；独立 Vision/ToF；先固件版本后原包更新。NFZ/高度和 FCC 先研究受支持设置及授权接口。板图型号/修订/格式/许可映射、针对特定型号的电池服务所需的准确电池/BMS/固件映射及实机验证、其他运行消息翻译仍待完成。

**首次库发布：**干净安装、明确 API 和机型/固件范围、变更记录、限制与证据；源代码/库附可选 PCB 组件。完整界面与 EXE 以后设计测试。`0.1.0.dev0` 是开发标识，不是稳定维修版本。

PCB 点击、准确 net 高亮、逻辑连线、源层、搜索、平移/缩放已实现；正反面/镜像解释及更多格式仍需验证。

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](docs/advanced-gimbal.zh.md)。
