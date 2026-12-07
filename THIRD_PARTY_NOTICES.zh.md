# 第三方说明

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/THIRD_PARTY_NOTICES.ar.md)

</div>

`src/drone_service/board_reader.py` 的 XZZPCB 读取器参考 OpenBoardView 格式读取器开发。Python 实现增加有界记录解析和明确元数据限制，不包含 FlexBV 代码。

`cc76e697c85efd2285134dfe2df0b7809e4a49d0`

- [XZZPCBFile.cpp](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/src/openboardview/FileFormats/XZZPCBFile.cpp)
- [MIT license](https://github.com/OpenBoardView/OpenBoardView/blob/cc76e697c85efd2285134dfe2df0b7809e4a49d0/LICENSE)
[XZZ format specification](https://github.com/AlexeyInwerp/BoardRipper/blob/293e3a973559d8fcd891bb00747be53289389bcb/docs/formats/XZZ_FORMAT.md)

Copyright (c) 2016 Chloridite and OpenBoardView contributors

The MIT License (MIT)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

公开 XZZ 规范用于核对字段布局、编码和格式互操作密钥；未包含 BoardRipper 实现或文档文本，偏移也与本地文件核对。这些说明针对软件参考，不涵盖用户 PDF/PCB。所提供的板卡集合及元数据见[板卡库](assets/board-library/README.zh.md)。项目不分发 FlexBV EXE 或 APK。

## 可选 USB 库依赖

`libusb-package` 是可选 `transport` 依赖。其 Python 代码采用 Apache 2.0，原生 libusb 库/源码采用 LGPLv2.1，见[上游许可说明](https://github.com/pyocd/libusb-package/blob/main/README.md#license)。

## Google Android SDK Platform-Tools 文件

从官方 33.0.3 归档中选取的 Windows x86 文件保持不变，同时保留上游 [NOTICE.txt](assets/tools/windows-x86/fastboot/NOTICE.txt) 和 [source.properties](assets/tools/windows-x86/fastboot/source.properties)。[manifest.json](assets/tools/windows-x86/fastboot/manifest.json) 记录来源归档及文件散列。这些是独立第三方文件，保留其上游声明。

## Air 参考辅助文件

Air 辅助文件夹保留参考 `fastboot.exe` / `libusbex.exe`、旧版 `libusb0.dll` 和 Google 官方配套 DLL。原始声明与 libusb 许可文本保存在[文件夹](assets/tools/windows-x86/air-camera-service/README.zh.md)，[manifest.json](assets/tools/windows-x86/air-camera-service/manifest.json) 记录逐文件来源和验证范围。所提供 `libusbex.exe` 的独立来源/许可尚未确定，这些文件未按项目许可证重新许可。 保留的 `COPYING_LGPL.txt` 来自当前上游，内容为 LGPLv3，尚未证实与 1.2.6.0 发布声明匹配。

## 离线国家和城市数据

数据来自 [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database)，版本 v5.2.0-export.1。改编的国家/城市数据库仍采用 [ODbL 1.0](src/drone_service/location_data/LICENSE-ODbL-1.0.txt)。国家显示标签来自 [Unicode CLDR 48.0.0](https://github.com/unicode-org/cldr-json/tree/48.0.0)，Copyright © 2015-2024 Unicode, Inc.，采用 [Unicode License v3](src/drone_service/location_data/LICENSE-Unicode-3.0.txt)。原始来源声明及 README 保留在 [location_data](src/drone_service/location_data)；[provenance.json](src/drone_service/location_data/provenance.json) 记录来源、散列、改编及覆盖范围。快照由社区维护；城市和地区名称保留来源拼写，并未包含每个聚居地。

## 可选电池 HID 依赖

可选 `battery` 扩展使用 [hidapi 0.15.0 / cython-hidapi](https://pypi.org/project/hidapi/0.15.0/)。安装包的 `LICENSE.txt` 提供 GPLv3、BSD 风格或原始 cython-hidapi 许可选项。本地 Windows 构建从已安装发行包收集 `LICENSE.txt`、`LICENSE-gpl3.txt`、`LICENSE-bsd.txt` 与 `LICENSE-orig.txt`，保留原始声明。BatteryKiller EXE 和参考 Silicon Labs DLL 并非 OSDSS 电池运行引擎。

<!-- usb-bridge:start -->
## USB Nexus / cloudflared / Microsoft 运行时

USB Bridge 适配器使用未修改的 **USB Nexus 1.1.3** 命令行服务的本地 API，源代码提交为 `5607c00f30049df88dad6d1fbc92449eb50ff681`，许可证为 **GPL-3.0-or-later**。构建从固定哈希的上游软件包提取 CLI 和 Windows USB 支持文件，由 OSDSS 管理其安装和使用。独立 USB Nexus 桌面及安装界面不是 OSDSS 的用户界面。发行包保留完整的对应上游源码和原始声明。

客户侧 VirtualBox 7.2.20 USB 驱动保留上游 **GPL-3.0** 声明；技术人员侧 **usbip-win2** 安装程序保留 **BSD-2-Clause** 许可证。互联网传输使用未修改、采用 **Apache-2.0** 的 **cloudflared 2026.12.0** 及 Python `websockets==17.4` 依赖。Windows 安装载荷还包含采用 Microsoft 自有许可证的未修改 **Microsoft Visual C++ x64 Redistributable 14.52.37029.0**。这些组件记录在 `third_party/usb-nexus/dependency-lock.json` 和生成的支持清单中。重新分发完整软件包时请保留供应商声明。本集成不使用 AirForge 代码或其修改后的服务。

[USB Nexus 源码](https://github.com/inversa-bilisim/usb-nexus/tree/5607c00f30049df88dad6d1fbc92449eb50ff681) · [usbip-win2](https://github.com/vadimgrn/usbip-win2) · [cloudflared](https://github.com/cloudflare/cloudflared/tree/2026.12.0) · [Microsoft 运行时](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/)
单文件 `customer.exe` 内嵌 `customer-compliance.zip`，其中包含 `application-source.zip`、`LICENSES/` 和 USB Nexus 对应源码 ZIP。可选的 `--export-compliance` 命令可导出该归档，不会覆盖现有文件。发布还单独提供对应源码、合规归档与构建清单；运行客户 EXE 不需要这些附加文件。重新分发时请保留这些声明及对应源码。

面向客户的网站地址配置为重定向到 GitHub Release 文件；EXE 与对应源码下载仍由 GitHub 托管。该路由不会替代许可证与源码分发要求。
<!-- usb-bridge:end -->
