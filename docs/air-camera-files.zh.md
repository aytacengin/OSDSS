# Air 2 和 Air 2S 摄像头源码与镜像下载

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

本页提供按机型分开的真实参考镜像文件和只读 Python 组件，不提供完整的可执行 10016 修复流程。

## 下载与机型区别

| 无人机 | 代码 | 参考镜像 | 解压后大小 | 下载 |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 字节 | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 字节 | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2s-wm232-cali.zip) |

每个 ZIP 包含对应的原始镜像和 `manifest.json`。镜像字节与维护者参考集合中的文件完全一致。[文件清单](../assets/camera-service/manifest.json)记录机型、文件名、大小，以及镜像和压缩包的 SHA-256。

Air 2 镜像包含摄像头校准数据和板卡标识。Air 2S 镜像还包含视觉、ToF 和射频校准数据。它们是不同的文件系统快照，不能互换。两个镜像都保留原模板的摄像头标识，不是适用于所有摄像头或固件的通用校准文件。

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

离线测试覆盖镜像/压缩包完整性，以及通过模拟连接解析序列号响应的行为。这不证明已在实体设备上成功修复。本次移植不包含启动加载器、启动镜像、分区写入或镜像个性化流程。配置中的 `gimbal_errors.clear_after_repair` 状态仍为 `planned`。

参见 [10016 机型记录](error-10016.zh.md)和[测试指南](testing.zh.md)。
