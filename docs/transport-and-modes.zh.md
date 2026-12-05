# 连接、会话与工厂模式

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB 和串口/COM 共用连接层；工厂模式是每个无人机配置单独声明的服务模块。

`transport.py` 定义发现/读/写/关闭契约，真实驱动未迁移；协议适配器的机型成帧和解释待实现。`device_session.py` 是含合成测试的离线身份/连接/模式模型。`device_modes` 定义查询、进入工厂和返回正常模式，没有硬件命令。云台、参数、Vision、电池的机型实现仍待开发。

预期顺序：准确配置→重新发现端点→用型号、佐证身份和物理 USB 拓扑核对→检查实现、固件和所需模式→必要时执行已审查机型切换并使旧观察失效→重新发现同一物理设备并验证模式→通过共享会话操作→报告真实结果及最后模式。连接或确认响应不算完成；未验证不能声称返回正常模式成功。

这只是架构契约，不是工作的设备自动化。重启可能改变 USB 地址、PID、接口、端点和 COM；同端口可换设备。身份缺失/含糊时停止自动继续。真实驱动及操作适配器需另实现。

`required_mode` 表示前提，`unknown` 表示尚未确认；独立 40021 修复并不证明高级校准需要工厂模式。
