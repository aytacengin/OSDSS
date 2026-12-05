# Windows x86 Air 摄像头服务参考辅助文件

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/air-camera-service/README.ar.md)

</div>

本文件夹汇集 DJI Air 2（`WM231`）与 Air 2S（`WM232`）的独立参考辅助文件。参考中的 `fastboot.exe` 和 `libusbex.exe` 保持原样，并附 Windows x86 配套库。本工具包不映射任何 Mini 机型。

## 下载

| 文件 | 字节 | 下载 |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) |
| `libusbex.exe` | 149,504 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) |
| `libusb0.dll` | 65,592 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) |
| `AdbWinApi.dll` | 97,792 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll) |

将五个可执行文件/库文件保存在同一文件夹。`libusb0.dll` 提供旧版用户态 libusb0 接口，与 Python `transport` 可选依赖提供的 libusb1 不同。

## 文件身份与来源

Air 参考 fastboot 的可执行节内容与导入项和 Google Platform-Tools 33.0.3 相同，仅 `SizeOfCode` / `CheckSum` 的四个 PE 头字节不同。提供的参考字节未修改。Android DLL 来自 Google 官方归档；清单记录 libusb0 来源及上游验证范围。

SHA-256:

- `fastboot.exe`: `3b14a75b128a2064c59e865929a6ebc7e973319f851e8c1c3968c2a5b256e4a1`.
- `libusbex.exe`: `ab941bb09aa98fe34cdf265fa888a88e1bfb05e10c027098fa24b08166e1b706`.
- `libusb0.dll`: `fc4d38225ecc729970930d991994fd63623a789551b23a7ed5d2a6c4b6e6d1f7`.
- `AdbWinApi.dll`: `d60103a5e99bc9888f786ee916f5d6e45493c3247972cb053833803de7e95cf9`.
- `AdbWinUsbApi.dll`: `25207c506d29c4e8dceb61b4bd50e8669ba26012988a43fbf26a890b1e60fc97`.

保留 Google 原始 `NOTICE.txt`。`COPYING_LGPL.txt` 是从当前 libusb-win32 来源原样取得的 LGPLv3 文本，尚未与 1.2.6.0 发布声明匹配，也不认证本地 DLL。`libusbex.exe` 按所提供原样发布，其独立来源/许可尚未确定。项目总许可证不赋予这些第三方文件。

本次发布增加可下载文件，不增加 OSDSS 执行适配器、自动 USB 驱动安装器或完整 10016 修复。静态文件检查不证明实机/固件兼容性。

[文件清单](manifest.json) · 附带声明与许可文本: [COPYING_LGPL.txt](COPYING_LGPL.txt) · [NOTICE.txt](NOTICE.txt) · [LGPLv3 引用的 GPLv3 文本](../../../../LICENSE)

机型文件页面: [Air 2 / WM231](../../../../assets/camera-service/dji-air-2/README.zh.md) · [Air 2S / WM232](../../../../assets/camera-service/dji-air-2s/README.zh.md)
