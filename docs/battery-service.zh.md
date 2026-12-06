# 电池读取与引脚参考图

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

电池模块通过明确选择的 **CP2112 USB–SMBus 适配器**读取已连接的电池。界面、字段名称及引脚图库支持应用的 12 种语言。这是实验性只读服务；OSDSS 尚未实机验证任何电池/机型/固件组合。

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

派生结果包括报告的充满容量/设计容量比值、电压 × 有符号电流，以及至少两个正电芯读数的最大–最小差值。这些是测量计算，不是电池健康结论。固件版本不可用：标准读取没有固件版本字段，参考程序的独立 ReadFW 处理函数为空。

## 结果与报告

读取结果为 `success`、`partial`、`failed` 或 `cancelled`；`success` 表示读取完整性，不表示电池健康。各字段保留实际值/单位/原始数据或错误。传输调用有超时上限；本机调用仍在等待清理时，在其返回前不能再次打开同一适配器。

Python API 为 `battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)`；`battery_transport.discover_adapters()` 返回可选择的适配器。本地 `export_battery_report(result, path)` 与 `export_battery_csv(result, path)` 保留观察时间和数据，且不覆盖已有文件。CSV 文本会转义电子表格公式。主动保存的本地报告可能包含序列号；操作日志记录读取结果与错误，不记录测量报告。

[五张原始连接图](../assets/battery-pinouts/README.zh.md)分别对应 DJI Mavic 2 Pro / Zoom、Mavic Air、Air 2、Mini 2 和 Mavic Mini。清单记录来源界面标签页/控件关联、图片散列及两个来源 EXE 的散列。原始 PNG 字节未改变；图片关联不代表所有电池版本均兼容。请对照实际电池检查型号与连接器方向。

模块不实现芯片解锁、保护更改或重置。来源二进制文件经静态检查而未运行。自动测试使用模拟适配器数据和真实本地图片，不能替代实机验证。

## CP2112 连接概览

![CP2112 连接概览](../assets/battery-pinouts/cp2112-connection.svg)

OSDSS 原创示意图显示 USB → CP2112 及 SDA/SCL/GND 信号连接。这是逻辑示意图，不是照片或实际引脚顺序图。请按适配器标签及电池专用图核对实际引脚。逻辑/上拉电平必须适合电池；不能假定所有适配器均具有 Silicon Labs 评估板的内置上拉电阻。 [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

面板有四个标签页：测量值、读取历史、电池连接图和 CP2112 连接指南。历史保存当前会话最近 200 次手动读取，可手动清除；更换适配器或读取配置时也会清除。断开后电池可能被更换，因此这不是持久的电池身份/历史数据库。当前快照可通过 JSON 或 CSV 按钮保存。

连接指南还提供八种电池版本的制造商来源链接、标称电压及充电电压上限。这些是规格，不是外部电源设置。所有外部供电值仍未验证（`null`）；Mini 2 的来源差异已明确记录。请匹配准确的电池标签与版本，不要将列出的充电上限直接施加到端子。 [battery-specs.json](../assets/battery-pinouts/battery-specs.json).
