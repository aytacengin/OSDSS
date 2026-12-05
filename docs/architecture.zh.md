# 架构

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

当前范围为 DJI 无人机；遥控器和其他品牌需另行决定。Python API/CLI 选择准确配置，独立服务模块使用共享会话；未来协议适配器通过公共传输契约连接 LibUSB/COM 驱动。本地文档功能独立于设备。

Schema 2 区分参考声明与 OSDSS 实现。主要来源 57 个代码加 Android 2 个，共 59 条记录，不代表 59 款已验证产品。11 个模块分别处理普通/高级云台校准和设备模式。`transport.py` 定义 `Endpoint`、`Transport`、`TransportBackend`，实际驱动尚未迁移。`device_session.py` 是使用合成观察测试的离线身份/重连模型。

传输层负责字节、部分写入、超时和断线，不解释云台操作或决定模式。协议适配器负责成帧与机型消息。未来运行时持有单一连接并串行处理模块事务。

`DeviceSession` 记录配置、经多项信息佐证的身份和物理拓扑。每次重连需要新发现代次；USB 地址、PID 或 COM 名不能代替身份。多重匹配、同端口换设备、证据不足或模式异常均不得就绪。离线模型仅检查调用方提供的观察，不能认证硬件；适配器须重新采集身份和模式。引导程序证据不足时停止自动继续。

`device_modes` 声明 `read_mode`、`enter_factory`、`exit_factory`。`expect_reconnect()` 使旧观察失效而不发送命令；`reconnect()` 接收预期设备/模式的新观察。连接不证明模式切换或操作完成。`required_mode` 可为 `unknown`、`normal`、`factory`、`bootloader`、`any`。不能把 40021 修复条件套到高级 Android 校准。`session.ready` 和 `verified` 都不触发命令；失败时报告真实结果及最后已知模式。

`board_reader` 解码，`board_model` 索引 pin/net 与层，选配 `board_widget.BoardWidget` 提供 Qt 视图。宿主拥有窗口和事件循环，EXE 是未来工作。位置变化是校准阶段，不是额外已验证能力；STOP 不证明设备中止。云台错误、参数、Vision/ToF、固件、无线电、板图和电池分别成模块。电池需独立控制器身份，板图需准确修订匹配。[PCB](pcb-widget.zh.md)、[配置](device-profiles.zh.md)、[机型](model-matrix.zh.md)、[云台](advanced-gimbal.zh.md)、[连接](transport-and-modes.zh.md)。
