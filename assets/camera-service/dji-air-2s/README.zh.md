# DJI Air 2S 文件 (WM232)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-air-2s/README.ar.md)

</div>

请在下方选择所需的摄像头维护参考文件：对应机型的校准归档或独立 E1E 文件。

## 下载

| 文件 | 类型 | 字节 | 下载 |
| --- | --- | --- | --- |
| `air2s-wm232-cali.zip` | 校准镜像归档 | 3,854,069 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |
| `e1e-bootarea.img.pro.enc` | 临时启动/恢复参考 | 163,840 | [下载](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

ZIP 包含原始 `cali.img` 和 `manifest.json`。解压后镜像大小为 **67,108,864 字节**。

Air 2（`WM231`）使用 `factory.img`，Air 2S（`WM232`）使用 `cali.img`。它们是不同的文件系统镜像：Air 2 包含摄像头校准与板卡标识，Air 2S 还包含视觉、ToF 和射频校准数据。

`e1e-bootarea.img.pro.enc` 是独立的 **163,840 字节**临时启动/恢复参考文件。两个 Air 文件夹中的 E1E 字节相同，它不是 ZIP 内的校准镜像。

## 文件身份与范围

SHA-256:

- `air2s-wm232-cali.zip`: `932fcbd34cbf3eacd79483348a22a1eb5d6ece03f837468f170f6b73ee62a8d0`.
- `cali.img`: `d16c82fcd66ee9302fd6ee6df4fa07bd3fce5d94748fbfb759a92edbb4bb89de`.
- `e1e-bootarea.img.pro.enc`: `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`.

文件保留参考字节，校准镜像保留模板原始摄像头标识。它们不是通用摄像头模板、完整可执行的 10016 修复或实机/固件兼容性证明；来源散列也不能证明厂家原装文件身份。

[机型元数据](manifest.json) · [全部摄像头维护文件](../../../docs/air-camera-files.zh.md)

## 共用 Windows x86 参考辅助文件

[fastboot.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/fastboot.exe) · [libusbex.exe](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusbex.exe) · [libusb0.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/libusb0.dll) · [AdbWinApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinApi.dll) · [AdbWinUsbApi.dll](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/tools/windows-x86/air-camera-service/AdbWinUsbApi.dll)

Air 2 与 Air 2S 共用这些可下载的辅助文件。旧版 `libusb0.dll` 与 Python libusb1 支持分开，下载这些文件不会安装系统 USB 驱动。

[Air 辅助文件与详情](../../tools/windows-x86/air-camera-service/README.zh.md)
