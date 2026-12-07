# 连接、会话与工厂模式

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB 与串口/COM 共用连接层。工厂模式进入与退出仍是按无人机配置分别声明、尚未实现的服务能力。

## 手动选择桌面连接

默认桌面界面列出所有可用的 COM 和 USB/LibUSB 连接。列出或刷新仅枚举连接，不发送机型或固件查询。选择确切连接并点击**连接**后，才查询该设备的机型与固件，并将其身份与 59 项配置目录匹配。如果所选连接断开或不存在，不会回退到其他设备。列出连接不代表设备受支持；选择连接不验证实体身份或远程来源，也不授权写入或运动。

在技术人员电脑上，刷新维修工作区的连接列表，选择目标 COM 或 USB/LibUSB 端点并点击**连接**。仅查询所选端点。**已验证的远程连接**标签需要关联桥接来源的证据；仅手动选择不足以证明来源，未验证时显示**来源未验证**。连接丢失时绝不将目标切换至其他设备。

高级校准仍需要独立且预先存在的遥控器 relay `127.0.0.1:40007`；选择 COM/LibUSB 连接或使用 USB Bridge 不会创建该 relay。刷写或模式切换可能改变 USB PID、接口或 COM 地址。不承诺跨越这些变化自动继续：请刷新列表、明确选择重新出现的连接，并在后续操作前检查其身份。远程传输可用不代表每个维修模块都能远程工作，也不证明机型与固件组合已通过硬件验证。

## 已实现的常规连接

- `transport.py`：公共端点/发现/读取/写入/关闭契约。
- `live_transport.py`：可选的 `SerialBackend`、`LibUSBBackend`，准确端点选择、限时读写、部分写入/断线报告及关闭。`LegacyTransportAdapter` 将后端接入参考服务接口。
- `identity.py` 和 `service_cli.py`：在所选操作前读取并比较机型；每条命令独占连接，结束后关闭。机型字符串不是身份认证。
- 常规服务：Air 2/Air 2S 摄像头标识查询；WM231/WM232/WM162/WA140 的实验性参数操作；仅 WM162 的独立实验性回中。[命令与 Python API](normal-services.zh.md)。
- `device_session.py`：使用合成观察测试的离线身份/重连/模式模型，不是对重连后物理设备连续性的集成证明。
- `device_modes`：模式查询、工厂进入和正常返回的配置定义，尚无设备模式命令实现。

## 模式切换与重连仍待实现

目标流程为：选择准确配置；发现当前端点；用多项证据核对机型、身份及物理拓扑；检查实现、固件与所需模式；执行审阅过的机型切换并使旧观察失效；在预期模式中重新发现同一物理设备；操作并报告真实结果和最后已知模式。这一完整流程是架构契约，不是现有常规服务命令承诺的行为。

重启可能改变 USB 地址、PID、接口、端点及 COM 名；同端口可能换了设备。当前 CLI 不自动重连，也不验证工厂模式切换。连接或确认响应本身不证明完成；不能猜测缺失或含糊的身份。

`required_mode` 记录操作前提，`unknown` 表示未确定。独立的 40021 修复不证明高级校准需要工厂模式。现有常规服务源码及离线测试不证明硬件/固件兼容。[架构](architecture.zh.md)、[测试](testing.zh.md)。

实验性高级校准现使用从 Android 来源迁移的引擎及遥控器上已有的 `127.0.0.1:40007` relay。CLI 试用配置为 WM231、WM232、WM162、WA140，不代表实机支持声明。姿态提示通过事件传递。取消只停止监测，不确认设备停止；设备端 `cancel` 仍为计划状态。OSDSS 尚无机型/固件组合经过实机验证。[高级校准指南](advanced-gimbal.zh.md)。

此本地遥控器 relay 与 PC 串口/COM、LibUSB 是不同传输方式。没有新增遥控器服务配置，也未迁移 Android USB-host/权限层。`controller_relay.open_controller_relay` 使用标准库，不安装或转发 relay。
