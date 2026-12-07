# 校准固件目录

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

固件刷写工具支持本地完整固件包和从机型目录下载的固件。传输前会检查本地包中记录的机型、版本和 ARB 等级。Mini 2 SE 和 Mini 3 使用 Mini 系列的旧版更新协议。Mavic 3 Classic 使用单独的配置。新增的三条传输路径已通过模拟设备测试，本版本尚未在这三款真机上测试安装。

本地选择的固件包和目录中的固件包都显示在固件列表中。点击对应行的刷写按钮即可开始在已连接的飞行器上安装。进度窗口以百分比显示进度，完成后点击完成即可关闭。

初始目录为空：此处尚未添加校准固件。目录按无人机配置分别保存记录，并按数值 ARB 级别、自然版本顺序排序。

机型及 ARB 由维护者声明；软件不会从设备读取 ARB，也不从文件名推断。SHA-256 和精确大小检查仅验证文件身份，不验证厂商签名或硬件兼容性。

根目录使用 `schema_version: 1` 和 `firmware` 数组。每条记录包含：

```json
{"schema_version": 1, "firmware": []}
```

- `id`, `profile_id`, `model_code`: 唯一记录及准确的无人机配置/代码
- `arb`: 非负整数 ARB 声明
- `version`, `filename`: 版本及原始文件名
- `size_bytes`, `sha256`: 字节数及 SHA-256
- `download_url`: 项目下载地址
- `purpose`: 固定为 `gimbal_calibration`
- `model_arb_basis`, `vendor_signature_verified`: 固定为 `user_declared` 和 `false`
- `compatibility_source`: 可选的声明来源说明

在仓库根目录，用实际配置、ARB 级别和版本登记现有文件：

```bash
python tools/register_calibration_firmware.py --file FILE --profile PROFILE --arb LEVEL --version VERSION
```

小于 100 MiB 的文件原样复制到 `PROFILE/arb-N/VERSION/FILENAME`。100 MiB 及以上文件必须提供 `--download-url EXISTING_RELEASE_URL`，不会复制进 Git。登记不会上传或执行文件。下载仅限本项目的 raw 资源/发布附件，并检查精确大小及 SHA-256。

校准固件目录初始为空，因此尚无可下载或刷写的包记录。刷新目录及下载均需用户主动操作。下载验证精确大小和 SHA-256；刷写还要求明确选择设备并确认机型/ARB 匹配。不会自动读取 ARB。

传输前，运行引擎读取并检查实际无人机型号。仅传输完成不算成功：传输、安装及版本验证证据保持独立。在 `--demo` 下，Firmware 显示本地操作元数据而不打开此面板，也不执行网络/设备操作。

[catalog.json](catalog.json) · [界面指南](../../examples/reference-ui/README.zh.md)
