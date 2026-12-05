# 适用于 Windows x86 的 Google fastboot 33.0.3

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/tools/windows-x86/fastboot/README.ar.md)

</div>

本文件夹包含从 Google 官方 Android SDK Platform-Tools 33.0.3 Windows 归档中选取的未修改文件。这是独立通用工具包；OSDSS 尚未实现 fastboot 运行适配器或完整 10016 修复流程。

## 下载文件

| 文件 | 字节 | 下载 |
| --- | --- | --- |
| `fastboot.exe` | 1,775,104 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/fastboot.exe) |
| `AdbWinApi.dll` | 97,792 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinApi.dll) |
| `AdbWinUsbApi.dll` | 62,976 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/AdbWinUsbApi.dll) |
| `NOTICE.txt` | 1,073,883 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/NOTICE.txt) |
| `source.properties` | 38 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/source.properties) |
| `manifest.json` | — | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/fastboot/manifest.json) |

将 `fastboot.exe`、`AdbWinApi.dll` 和 `AdbWinUsbApi.dll` 放在同一文件夹。两个配套 DLL 来自同一上游归档。请保留 `NOTICE.txt` 和 `source.properties`；`manifest.json` 记录来源和文件散列。

可执行文件及两个配套 DLL 均为 Windows x86 PE 文件，仍依赖 Windows 系统库/UCRT 和适当的设备驱动。本工具包不安装或绑定操作系统 USB 设备驱动，不修改权限，也不证明 DJI 机型/固件兼容性。本 Google 官方工具包不含 `libusbex`，该文件在独立 Air 参考工具包中提供。尚无 OSDSS 执行适配器调用这两个工具包。 [Air 辅助文件与详情](../air-camera-service/README.zh.md).

## 来源与检查

提供的参考项目中的 `fastboot.exe` 具有不同散列。这里的文件以 Google 归档为来源，不声明与参考文件相同或能直接替代它。

[Google 原始归档](https://dl.google.com/android/repository/platform-tools_r33.0.3-windows.zip)

- ZIP SHA-256: `1e59afd40a74c5c0eab0a9fad3f0faf8a674267106e0b19921be9f67081808c2`.
- `fastboot.exe` SHA-256: `0fcd728122cfd2ed6ab2baaf98070ab484c1d55a4b4b20f6ae663ec3837801fb`.

已检查静态散列和 PE 依赖关系，这些检查不是设备或修复测试。

[文件清单](manifest.json) · [原始声明](NOTICE.txt) · [常规 Python 设备服务](../../../../docs/normal-services.zh.md)
