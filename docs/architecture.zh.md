# 架构

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

范围为 DJI 无人机；遥控器和其他品牌需另行决定。Python API/CLI 选择准确配置。`service_cli` 对常规操作打开明确选中的端点、检查机型，并在操作结束后关闭连接。本地板图/文档工具独立于设备。

Schema 2 区分参考声明与 OSDSS 实现。主要来源 57 个代码加 Android 2 个，共 59 条记录，不代表 59 款已验证产品。11 个模块分别处理普通/高级云台校准和设备模式。`transport.py` 提供公共契约，`live_transport.py` 提供可选串口/COM 与 LibUSB 后端。`device_session.py` 仍是用合成观察测试的离线身份/重连模型。

传输层负责字节、部分写入、超时和断线，不解释云台操作或决定模式。常规服务使用 `camera_service.protocol` 成帧与 `LegacyTransportAdapter`。每个 CLI 命令独占一条连接；Python API 调用方也必须串行访问。已有摄像头查询、四个声明配置的参数操作，以及仅 WM162 的独立实验性零点回中代码。通用自动校准及切换模式后的完整重连运行时尚未实现；高级校准已有独立实验性 relay 引擎。机型检查不认证硬件，也不证明固件兼容。[常规服务](normal-services.zh.md)。

`DeviceSession` 记录配置、经多项信息佐证的身份和物理拓扑。每次重连需要新发现代次；USB 地址、PID 或 COM 名不能代替身份。多重匹配、同端口换设备、证据不足或模式异常均不得就绪。离线模型仅检查调用方提供的观察，不能认证硬件；适配器须重新采集身份和模式。引导程序证据不足时停止自动继续。

`device_modes` 声明 `read_mode`、`enter_factory`、`exit_factory`。`expect_reconnect()` 使旧观察失效而不发送命令；`reconnect()` 接收预期设备/模式的新观察。连接不证明模式切换或操作完成。`required_mode` 可为 `unknown`、`normal`、`factory`、`bootloader`、`any`。不能把 40021 修复条件套到高级 Android 校准。`session.ready` 和 `verified` 都不触发命令；失败时报告真实结果及最后已知模式。

`board_reader` 解码，`board_model` 索引 pin/net 与层，选配 `board_widget.BoardWidget` 提供 Qt 视图。宿主拥有窗口和事件循环，EXE 是未来工作。位置变化是校准阶段，不是额外已验证能力；STOP 不证明设备中止。云台错误、参数、Vision/ToF、固件、无线电、板图和电池分别成模块。电池需独立控制器身份，板图需准确修订匹配。[PCB](pcb-widget.zh.md)、[配置](device-profiles.zh.md)、[机型](model-matrix.zh.md)、[云台](advanced-gimbal.zh.md)、[连接](transport-and-modes.zh.md)。

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](advanced-gimbal.zh.md)。

此本地遥控器 relay 与 PC 串口/COM、LibUSB 是不同传输方式。没有新增遥控器服务配置，也未迁移 Android USB-host/权限层。`controller_relay.open_controller_relay` 使用标准库，不安装或转发 relay。
