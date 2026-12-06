# 电池读取与引脚参考图

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

电池模块通过明确选择的 **CP2112 USB–SMBus 适配器**读取已连接的电池。界面、字段名称及引脚图库支持应用的 12 种语言。标准读取保持只读；另有需要明确确认的 R2 芯片重启操作。这些服务均为实验性功能；OSDSS 尚未实机验证任何电池/机型/固件组合。

## 开始读取

在仓库根目录安装界面依赖及可选电池依赖：

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language zh
```

打开电池模块，点击查找适配器，选择实际连接的适配器及读取配置。读取电池执行一次快照；取消读取停止该读取。选择引脚图不会选择读取配置，也不会识别已连接的电池。

| 读取配置 | 读取内容 |
| --- | --- |
| `sbs`（默认） | 32 个标准 SBS 字段；不读取电芯电压寄存器。 |
| `bq40z50` | 标准字段及四个芯片专用电芯寄存器；仅在独立确认芯片后选择。 |
| `battery-killer-reference` | 标准字段及所提供参考程序 ReadInfo 流程中的四个电芯寄存器映射；实验性。 |

快照包含温度、整包电压、有符号电流、电量/容量、循环次数、设备报告的制造商/名称及状态标志。未知缩放或单位保持未知，同时保留原始值。缺失、零值和正值电芯读数分别记录。四个寄存器槽位不能证明实际电芯数量。

派生结果包括报告的充满容量/设计容量比值、电压 × 有符号电流，以及至少两个正电芯读数的最大–最小差值。这些是测量计算，不是电池健康结论。标准快照没有固件版本字段，参考程序的独立 ReadFW 处理函数为空。独立的重启预检查会读取 BMS 固件身份。

## 结果与报告

读取结果为 `success`、`partial`、`failed` 或 `cancelled`；`success` 表示读取完整性，不表示电池健康。各字段保留实际值/单位/原始数据或错误。传输调用有超时上限；本机调用仍在等待清理时，在其返回前不能再次打开同一适配器。

Python API 为 `battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)`；`battery_transport.discover_adapters()` 返回可选择的适配器。本地 `export_battery_report(result, path)` 与 `export_battery_csv(result, path)` 保留观察时间和数据，且不覆盖已有文件。CSV 文本会转义电子表格公式。主动保存的本地报告可能包含序列号；操作日志记录读取结果与错误，不记录测量报告。

[五张原始连接图](../assets/battery-pinouts/README.zh.md)分别对应 DJI Mavic 2 Pro / Zoom、Mavic Air、Air 2、Mini 2 和 Mavic Mini。清单记录来源界面标签页/控件关联、图片散列及两个来源 EXE 的散列。原始 PNG 字节未改变；图片关联不代表所有电池版本均兼容。请对照实际电池检查型号与连接器方向。

模块不实现 Unseal、Clear PF 或保护更改。下述需用户明确确认的 R2 重启是唯一的芯片重启操作。来源二进制文件经静态检查而未运行。自动测试使用模拟适配器数据和真实本地图片，不能替代实机验证。

## CP2112 连接概览

![CP2112 连接概览](../assets/battery-pinouts/cp2112-connection.svg)

OSDSS 原创示意图显示 USB → CP2112 及 SDA/SCL/GND 信号连接。这是逻辑示意图，不是照片或实际引脚顺序图。请按适配器标签及电池专用图核对实际引脚。逻辑/上拉电平必须适合电池；不能假定所有适配器均具有 Silicon Labs 评估板的内置上拉电阻。 [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

面板有四个标签页：测量值、读取历史、电池连接图和 CP2112 连接指南。历史保存当前会话最近 200 次手动读取，可手动清除；更换适配器或读取配置时也会清除。断开后电池可能被更换，因此这不是持久的电池身份/历史数据库。当前快照可通过 JSON 或 CSV 按钮保存。

连接指南还提供八种电池版本的制造商来源链接、标称电压及充电电压上限。这些是规格，不是外部电源设置。所有外部供电值仍未验证（`null`）；Mini 2 的来源差异已明确记录。请匹配准确的电池标签与版本，不要将列出的充电上限直接施加到端子。 [battery-specs.json](../assets/battery-pinouts/battery-specs.json).

<a id="normal-bms-restart"></a>

## 有条件的 R2 BMS 重启

`battery_service.reset_battery_chip(adapter, gauge_profile="bq40z50", confirmed=False, ...)` 与读取分开。界面的**重启 BMS 芯片**要求明确选择适配器、`bq40z50` 配置，并通过默认选择“否”的确认。打开模块或完成读取后不会自动重启。

发出请求前，在同一条新建立的连接上读取 DeviceType、FirmwareVersion 和 OperationStatus。DeviceType 与固件 DeviceNumber 必须一致标识 `0x4500`；响应必须符合 R2 格式，固件主版本为 2，且芯片已报告 unsealed 或 full-access 状态。Sealed、未知或不支持的身份、固件或访问状态会阻止请求。没有自动 Unseal、清除 PF、密钥序列或安全状态写入。

实现最多发送一次重启请求，不会自动重试。`request_sent` 记录 HID 请求的提交情况：`False`、`True`，或不确定时为 `None`；`transport_status` 单独记录 SMBus 传输完成情况。因此超时后可能仍为 `request_sent=True`，但完成状态未知。提交后的取消只停止观察，不会停止芯片操作。结果区分 `blocked`、`failed`、`cancelled`、`unverified` 和 `unknown`；`reset_verified` 始终为 `False`。传输确认不能证明芯片已重启或重启已完成。固件次版本保留为原始十六进制数据；报告相同身份的自定义固件无法通过这些检查区分。此芯片配置不表示任何 DJI 电池型号兼容。

操作日志使用 `battery-reset` 并记录观察到的 BMS/固件信息；不包含适配器路径、序列号或固定写入数据。界面文字有 12 种语言，本指南有五种。验证使用模拟 I/O，尚未进行实机验证。身份格式依据 [TI bq40z50-R2 参考第 14.1.3 节](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf)。

<a id="battery-killer-service-review"></a>

## BatteryKiller 来源操作发现

对所提供的 2021 年 6 月 13 日及 6 月 26 日二进制文件进行静态检查后，确认五个电池操作处理函数均非空，且两个版本的函数体相同；独立适配器 Reset 也列出以供比较。未运行任何一个二进制文件。这些是源码观察，不是已验证的电池结果。[来源身份与迁移范围](reference-migration.zh.md)。

| 来源控件 | 处理函数 | 观察到的函数体行为 |
| --- | --- | --- |
| Unseal | `button2_Click` | 写入嵌入的固定数据。 |
| Unseal 2 | `unseal_old_button_Click` | 独立且非空的 unseal 实现；两个版本的函数体相同。 |
| Clear PF | `button3_Click` | 执行写入并检查传输结果。 |
| Clear PF 2 | `button5_Click_1` | 包含读取、写入和诊断输出；未发现依赖预期 PF 结果的检查。 |
| Reset Chip | `button6_Click` | 单次 SMBus 写入，与访问/保护流程分开。 |
| Reset | 独立适配器控件 | 重置 CP2112 桥并关闭连接；与 Reset Chip 不同。 |

所选函数体没有机型/芯片/固件、电压或温度条件检查，也没有通过回读确认预期的最终设备状态。传输成功本身不能证明已解封、清除 PF 或成功重新启动。尤其是 Clear PF 2 中的读取并不是 PF 结果已验证的证据。检查过的启动/连接函数体仅打开并配置 CP2112；这些函数体中未发现芯片/固件读取或机型选择。

**OSDSS 仍未实现 Unseal 和 Clear PF。** 标准电池读取保持只读；独立 R2 重启 API 加入新的身份/访问检查，而不是直接复制缺少检查的来源处理函数。来源中的适配器 Reset 未作为单独界面操作实现。来源处理函数非空不代表机型兼容。

TI 参考资料将访问级别、设备重置和 PF 数据重置视为不同概念；这种芯片专用说明不能证明兼容所有 DJI 电池。[TI bq40z50-R2 参考](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf)。
