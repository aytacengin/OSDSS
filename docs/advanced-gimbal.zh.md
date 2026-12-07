# 高级云台校准

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

Mini 4 Pro, Mini 5 Pro, Neo, Neo 2, Flip, Avata 2, Lito X1, Lito 1, Mavic 3, Mavic 3 Classic, Mavic 3 Pro, Mavic 3 Enterprise (3E), Mavic 3 Thermal (3T), Mavic 3 Multispectral (3M), Mavic 4 Pro, Air 3, Air 3S, Matrice 4T.

当飞行器请求竖直姿态时，动画会演示如何抬起机头。请保持该姿态，直至出现下一条提示。

![高级校准姿态指引](images/calibration/advanced-gimbal-zh.png)

`advanced_gimbal_service` 将 Android 参考中的共享校准流程迁移为可调用的 Python 引擎。它独立于 `gimbal_service.center_gimbal`，处于**实验阶段，OSDSS 尚未进行任何实机或固件验证**。它不实现 10016 修复。[机型记录](model-matrix.zh.md) 区分来源识别、实现状态与测试证据。

## 连接所在的环境

Android 参考使用遥控器上已经存在的本地 relay 服务 **`127.0.0.1:40007`**。该地址指运行客户端的机器，并不表示连接到 PC COM 端口或直接 USB 的无人机。在普通 PC 上运行命令不会在那里创建遥控器服务。必须已经具备相应的本地 relay 环境；OSDSS 不安装 relay，也不建立远程端口转发。

遥控器在这里仅作为维护飞行器的传输中介，没有新增遥控器服务配置。引擎通过已打开的适配器收发原始 DUML 帧；relay 传输层处理 TCP 封装。此流程不会自动进入工厂模式、切换模式后重连，也不能继承独立 40021 修复的模式前提。

## 命令行入口

只在上述已有遥控器 relay 环境中运行。该独立命令不接受 `--kind` 或 `--locator`：

```bash
python -m drone_service service advanced-gimbal --profile mini-4-pro --confirm-motion --confirm-controller-relay --timeout 180
```

指南列出的 18 款机型可使用高级校准。启动本地遥控器中继 `127.0.0.1:40007`，然后按照姿态提示操作。Spark 使用常规校准。

`--confirm-motion` 确认实体运动，`--confirm-controller-relay` 确认所需本地 relay 环境。`--timeout` 为正且有限的总秒数，默认 180。事件实时以 JSON 行写入 stderr，最终结果为 stdout 上的单个 JSON 对象。成功退出码为 0，操作失败为 3，取消为 130。Ctrl+C 只取消监测。

Relay 使用 Python 标准库 socket，无需额外 pip 依赖。未迁移 RC-N1 的 Android USB-host 驱动和权限层。按来源流程要求，启动前关闭 DJI Fly，将已连接的飞行器保持水平、平稳和静止，停止电机并留出云台运动空间。

## Python API 与姿态提示

使用所选飞行器的准确机型代码。`confirm_motion=False` 或预期代码不在来源识别表中时，会在任何 I/O 前抛出 `ValueError`。引擎在触发校准前读取飞行器身份，并要求与 `expected_model` 完全匹配；这不是身份认证或固件兼容性验证。传输须提供有界的 `read(size)` / `write(frame)`，以及有效的 `drain_input()` 或 `reset_input_buffer()`；不得与并发读取者共享连接。

示例通过上下文管理器打开已有本地 relay。调用会请求实体运动；宿主必须向操作飞行器的人展示提示。

```python
from drone_service.advanced_gimbal_service import calibrate_advanced_gimbal
from drone_service.controller_relay import open_controller_relay

def report(event):
    print(event.kind, event.message, event.progress_percent)

with open_controller_relay() as transport:
    result = calibrate_advanced_gimbal(
        transport,
        expected_model="WA140",
        confirm_motion=True,
        on_event=report,
        cancelled=lambda: False,
        timeout=180.0,
    )
print(result.to_dict())
```

`on_event` 接收 `AdvancedGimbalEvent`，字段为 `kind`、`message`、`stage`、`state`、`progress_percent`，后三者必要时为 `None`。事件包括 `detecting`、`starting`、`running`、`vertical_required`、`keep_still`、`completed`。收到 `vertical_required` 时展示来源的竖直/向上放置飞行器提示；收到 `keep_still` 时提示保持静止。这些回调替代 Android 屏幕提示。打印事件本身不会移动飞行器，也不验证其姿态。

`cancelled()` 和 Ctrl+C 只停止监测。**不会发送设备 Stop 命令，取消并不证明云台已经停止。** 结果中的 `device_stop_confirmed` 保持 `False`；若触发可能已发出，`calibration_may_continue` 会表达这种不确定性。回调失败也可能在校准仍继续时终止监测。

## 结果与测试

`AdvancedGimbalResult.to_dict()` 包含 `ok`、`status`、`expected_model`、`model_code`、`trigger_sent`、`ack_received`、`ack_code`、`calibration_completed`、`device_stop_confirmed`、`calibration_may_continue`、`progress_percent`、`stage`、`state`、`message`、`elapsed_seconds` 以及原始身份/状态证据字段。公开分享结果前请检查并遮盖识别信息。

成功必须先出现新的运行状态，再出现完成状态。仅空闲/完成包、运动或竖直姿态提示均不够。默认总时限为 180 秒，等待状态不能无限延长它。其他结果包括 `cancelled`、`model_mismatch`、`identity_timeout`、`start_timeout`、`link_lost`、`movement_timeout`、`timeout`、`device_failed`、`transport_error`、`callback_error`。

离线测试使用模拟帧检查提示、完成、取消及失败，不证明飞行器实际校准成功。CLI 与回调消息目前为英语，本指南维护五种语言。

## 来源身份与机型边界

提供的 APK 与 `android/digitech-gimbal/inceleme/original.apk` 相同：包名 `com.openfcc.advcali121v3`，版本 `1.21.4`，25,060 字节，SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`。当前源码 manifest 为 `com.digitech.gimbal`、`1.25.3`；这是不同版本，不是该 APK 可复现构建的证明。Python 引擎迁移经过检查的流程，不打包 Android 界面或 APK。

APK DEX、保存的 Java 与当前 smali 包含 23 条具名识别记录和共享流程。机型分支主要改变显示名称；原来源可继续处理未知但有响应的设备。OSDSS 要求明确且已识别的预期代码。23 条记录不是实机兼容性白名单，来源中缺席也不证明不兼容。

独立桌面实现排除十个飞行器代码，包括 Air 2、Air 2S、Mini 3 Pro；六个登记的 Mavic 3 代码使用 JointCoarse，其他启用的主要代码使用 DevMode。这些桌面决定不定义 Android relay 流程的支持范围。来源报告 WM265E 在 2026-09-03 成功、WA151 在 2026-09-04 失败；这些历史观察缺少准确固件及已审原始日志，不是 OSDSS 验证。

Mini 4K 的 `WA1617` 与 Android `WM1617` 差异仍未解决，不自动建立别名。Mini 3 Pro `WM162` 虽被桌面排除，但 Android 能识别它。Lito 1 `WA152` 仅为 Android 来源记录。源位置、散列与方法差异保留在[参考目录](../src/drone_service/reference_catalog.json)的 `advanced_calibration_review` 中。
