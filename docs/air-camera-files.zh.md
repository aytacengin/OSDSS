# 按机型分类的摄像头维护文件

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

本页提供四个飞行器文件夹中的真实参考文件，以及 Air 2/Air 2S 的只读 Python 组件。文件类型分别为 Air 校准文件系统镜像、Air E1E 启动/恢复参考及 Mini JSON 校准模板。这些文件不提供完整的可执行 10016 修复流程。

## 下载与机型区别

| 无人机 | 代码 | 参考镜像 | 解压后大小 | 下载 |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 字节 | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 字节 | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |

每个 ZIP 包含对应原始镜像和 `manifest.json`。镜像字节与维护者参考集合中的文件一致。[文件清单](../assets/camera-service/manifest.json)记录机型/文件信息及散列，每个设备文件夹也有自己的 `manifest.json`。

Air 2 镜像包含摄像头校准数据和板卡标识。Air 2S 镜像还包含视觉、ToF 和射频校准数据。它们是不同的文件系统快照，不能互换。两个镜像都保留原模板的摄像头标识，不是适用于所有摄像头或固件的通用校准文件。

## 设备文件夹与 E1E 参考文件

`assets/camera-service` 下有四个按设备命名的文件夹：`dji-air-2/`、`dji-air-2s/`、`dji-mini-3-pro/`、`dji-mini-4-pro/`，每个都包含真实参考文件。ZIP 名称及内部 `factory.img` / `cali.img` 未变，Air 下载路径现包含设备文件夹。

每个 Air 文件夹还包含同一个 **163,840 字节**的 E1E 文件 `e1e-bootarea.img.pro.enc`，来自参考项目的临时摄像头维护启动/恢复资源。它是独立的启动相关参考文件，不是任一机型的校准文件系统镜像。

| 无人机 | 文件夹 | 下载 |
| --- | --- | --- |
| DJI Air 2 / `WM231` | `dji-air-2/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |
| DJI Air 2S / `WM232` | `dji-air-2s/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

两个副本的 SHA-256 均为 `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`。与来源字节一致仅证明文件相同，不证明它是厂家原装文件、固件兼容性或已通过实机测试。提供此文件不等于实现启动加载器适配器、分区写入或自动 10016 修复。下方只读镜像函数针对 `factory.img` / `cali.img`，不会解析或启动 E1E 文件。

## Mini JSON 校准模板

`mini3p.cali` 和 `mini4p.cali` 包含静态 JSON 摄像头校准表。机型映射已对照参考来源的 `MINI_CALI_PROFILES` / `cali_hazirlama` 常量检查。它们是不同机型的模板，不是 Air E1E 文件或启动镜像。独立 `.sig` 固件下载见下文。发布模板不等于实现设备写入或自动修复流程，也不证明机型/固件的实机兼容性。 Mini 3 Pro 模板原样保留，Mini 4 Pro 模板保留原始 `SERIAL_NUMBER` 字段；二者都不是可以直接写入任意摄像头的通用文件。

| 无人机 | 代码 | 文件 | 字节 | 下载 |
| --- | --- | --- | --- | --- |
| DJI Mini 3 Pro | `WM162` | `mini3p.cali` | 1,282,413 | [Mini 3 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| DJI Mini 4 Pro | `WA140` | `mini4p.cali` | 1,038,948 | [Mini 4 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.

## 独立 Mini 固件文件

以下未修改的 `.sig` 文件是所示准确机型的独立固件下载，与 Mini JSON `.cali` 模板及 Air E1E 参考不同。各机型文件夹提供元数据和链接，固件二进制文件本身作为 GitHub Release 附件提供。

| 文件 | 无人机 / 代码 | 字节 | 下载 |
| --- | --- | --- | --- |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | DJI Mini 3 Pro / `WM162` | 221,913,280 | [下载固件](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | DJI Mini 4 Pro / `WA140` | 165,668,256 | [下载固件](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

每个 `.sig` 文件都超过 100 MiB，因此放在 `camera-service-firmware-v1` 发布的附件中，不在 Git 检出目录中。**`git clone` 和 GitHub 的“Code → Download ZIP”不包含它。** 请使用上方固件下载链接。每个机型文件夹包含自己的 `.cali` 模板、元数据和直接下载链接。

SHA-256:

- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

固件从参考 v3_4 EXE 的 CArchive `fw` 成员中原样提取，未运行该 EXE；其字节也与对应参考 `cali_fw` 副本一致。来源 EXE SHA-256：`ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`。

这些散列确认所提供文件的身份，不验证厂家签名真实性或硬件/固件兼容性。本次发布提供独立文件，不提供可执行的访问流程或完整 10016 修复流程。

[DJI Mini 3 Pro (WM162)](../assets/camera-service/dji-mini-3-pro/README.zh.md) · [DJI Mini 4 Pro (WA140)](../assets/camera-service/dji-mini-4-pro/README.zh.md)

## 只读源码

[Python 源码](../src/drone_service/camera_service/__init__.py)提供从参考项目移植的独立 `air2` 和 `air2s` 模块。每个模块包含：

- 对应机型的 `MODEL_CODE` 和 `IMAGE_NAME`。
- `packaged_camera_serial(path)`：检查本地镜像中存储的摄像头标识。
- `read_camera_serial(transport, timeout=6.0)`：通过已有连接查询摄像头标识。

安装库并在本地解压镜像后，以下示例只读取文件：

```python
from pathlib import Path
from drone_service.camera_service import air2, air2s

print(air2.MODEL_CODE, air2.IMAGE_NAME)
print(air2.packaged_camera_serial(Path("factory.img")))
print(air2s.MODEL_CODE, air2s.IMAGE_NAME)
print(air2s.packaged_camera_serial(Path("cali.img")))
```

返回的标识是镜像元数据，不是兼容性证明。这些函数不会修改镜像。

设备查询要求已有的连接提供 `read(size)`、`write(bytes)`，以及可选的 `reset_input_buffer()`。调用方必须选择并核实实际无人机；该组件不会打开驱动或选择设备。超时按每次尝试计算，最多尝试三次。标识前缀不是身份认证。

## 范围与验证

离线测试覆盖镜像/压缩包完整性，以及通过模拟连接解析序列号响应的行为。这不证明已在实体设备上成功修复。已提供上述 E1E 启动相关参考文件，尚未实现启动加载器驱动、分区写入或镜像个性化流程。配置中的 `gimbal_errors.clear_after_repair` 状态仍为 `planned`。

参见 [10016 机型记录](error-10016.zh.md)和[测试指南](testing.zh.md)。
