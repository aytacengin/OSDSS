# 常规设备服务

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.ar.md)

</div>

![常规校准进度](images/calibration/gimbal-classic-zh.png)

在搭载固件 `01.00.1000` 的 DJI Spark（WM100A）真机上，OSDSS 通过串口读取了飞行器序列号和整机固件版本。云台在 13 秒后确认轴粗校准完成，在 27 秒后确认线性霍尔校准完成。校准窗口显示当前步骤、用时和回复数。

库中现有实际的串口/COM 与 LibUSB 后端、机型读取、按索引访问参数，以及范围明确的云台回中实现。这些是可调用的代码；离线测试不证明特定机型/固件的硬件兼容性。这些常规服务不提供完整的 10016 修复，独立高级 relay 流程见下文。

## 安装与选择设备

```bash
python -m pip install -e ".[transport]"
python -m drone_service service devices --kind serial
python -m drone_service service devices --kind libusb
```

`transport` 可选依赖安装 `pyserial`、`pyusb` 和 `libusb-package`。本机后端首先按 PyUSB 系统顺序选择：`libusb1`、`openusb`、`libusb0`。若都无法加载，则尝试 `libusb_package.get_libusb1_backend()`。若两条路径均无法提供可用后端，`USBBackendUnavailable` 会报告缺少本机支持。仅安装一个不含可用本机库的包并不足够。随后打开设备失败不会触发后端替换。

此机制在可用时提供用户态本机库，不安装操作系统 USB 设备驱动，也不修改驱动绑定或权限。后端发现端点后，只打开明确选中的定位符。列出端点不会打开服务会话。明确传入的后端会被保留；为测试注入 `usb_core` 的调用方不会触发自动本机后端发现。

将下方 `COM3` 替换为发现结果中的准确定位符，并选择实际无人机配置。对于下方常规串口/LibUSB 命令，除 `devices` 外，每项操作都需要 `--kind`、`--locator` 和 `--profile`；运行时先读取机型，在不匹配时拒绝执行所选操作。此机型检查不是身份认证，也不证明固件兼容。`--timeout` 默认 2 秒；串口 `--baudrate` 默认 115200。CLI 帮助及错误仍为英文。

## 读取信息与保存本地备份

```bash
python -m drone_service service info --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service camera-serial --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-count --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-read 0 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-list --limit 100 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-backup parameters.json --limit 100 --kind serial --locator COM3 --profile mavic-air-2
```

这些示例查询设备；`parameters-backup` 还会写入本地 JSON 文件，并拒绝覆盖已有文件。索引 `0` 仅是读取示例，不是建议设置。参数枚举由 `--limit` 限定，默认 100。摄像头标识查询目前覆盖 Air 2（`WM231`，配置 `mavic-air-2`）和 Air 2S（`WM232`，配置 `air-2s`）。参见[源码与实际参考镜像](air-camera-files.zh.md)。

## 写入单个数值参数

下方仅展示带占位符的语法，不指定具体设备设置：

```text
python -m drone_service service parameters-write INDEX VALUE --expected CURRENT --confirm-write --kind serial --locator COM3 --profile mavic-air-2
```

根据实际设备读取的定义和当前值替换 `INDEX`、`VALUE` 与 `CURRENT`。客户端检查预期当前值、已知类型、设备报告的取值范围、写入确认及回读。写入编码器支持 8/16/32 位有符号或无符号整数及 float32；不写入 64 位整数、双精度数、字符串或任意二进制数据，也不提供批量恢复。参数 CLI 操作仅开放给声明的 `WM231`、`WM232`、`WM162`、`WA140` 配置；其他配置在发现设备前即被拒绝。参数协议支持处于实验阶段；没有准确机型/固件组合被标记为硬件验证通过。

## 云台回中

`gimbal-center` 会移动云台，要求 `--confirm-motion`。CLI 仅开放给参考测试上下文中的 `mini-3-pro` / `WM162`，仍属实验功能：

```bash
python -m drone_service service gimbal-center --confirm-motion --kind serial --locator COM3 --profile mini-3-pro
```

这是普通零点回中，不是通用自动校准、高级校准或 10016 错误清除。必须先观察到新的运行状态，再观察到终止完成状态；旧完成包或仅时间到期不能视为成功。取消及失败会尝试停止已进入的会话。结果将 `calibration_completed` 与最终的 `ok`、`stop` 分开报告。硬件验证仍待进行。

回中采用独立默认值：动作进入 5 秒、活动进度 180 秒、停止 2 秒。CLI 的 `--timeout` 控制连接/机型查询，不决定整个回中流程的期限。Python 调用方可分别设置 `enter_timeout`、`active_timeout` 和 `stop_timeout`。

## Python 接口与限制

- `live_transport.SerialBackend` 和 `LibUSBBackend`：发现、明确选择/打开、限时 I/O 与关闭。`LegacyTransportAdapter` 提供服务代码使用的已打开连接契约。
- `identity.read_aircraft_identity`：读取并检查机型；不认证物理设备，也不验证重连/模式切换。
- `parameter_service.ParameterClient`：`count`、`definition`、`read`、`read_all`、`backup_json`、`write`。读取返回不可变 `ParameterRecord`，包含定义、原始字节及解码值；写入 API 使用预期当前记录。
- `gimbal_service.center_gimbal`：要求独占的已打开连接、有限超时，可提供进度/日志回调及 `cancel_requested`。必须有 `drain_input()` 或 `reset_input_buffer()` 来分隔会话；缺失或失败时拒绝操作。底层连接自身的读写也必须有时间边界。

测试使用模拟连接和本地参考资产，检查解析、错误处理、写入前提/回读及回中状态转换，不操作无人机。这些服务不包含 GUI、EXE、工厂模式自动化或启动/分区写入流程。[架构](architecture.zh.md)、[连接](transport-and-modes.zh.md)、[测试](testing.zh.md)。

Android 参考程序识别的 23 个机型代码可使用高级校准。启动位于 `127.0.0.1:40007` 的已授权本地遥控器中继，然后打开高级云台校准并按提示摆放无人机。该 Android 列表中没有 Spark。各机型与固件仍需实机验证。 [高级校准指南](advanced-gimbal.zh.md)。

`transport` 可选依赖现在会在既有 PyUSB 系统后端之后尝试 `libusb-package`。另提供 Google Platform-Tools 33.0.3 Windows x86 fastboot 工具包，含配套 DLL 和原始声明。二者均不安装操作系统 USB 驱动或完成 10016 修复；包括 `libusbex.exe` 的 Air 参考文件单独提供，OSDSS 执行适配器尚未实现。 [Air 辅助文件与详情](../assets/tools/windows-x86/air-camera-service/README.zh.md). [Fastboot 文件](../assets/tools/windows-x86/fastboot/README.zh.md).
