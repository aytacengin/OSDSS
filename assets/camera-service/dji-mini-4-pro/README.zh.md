# DJI Mini 4 Pro 文件 (WA140)

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.ar.md)

</div>

请从下方选择需要的文件。`.cali` 是保存在本文件夹中的静态 JSON 摄像头校准模板。独立的 `.sig` 固件文件从 GitHub Releases 下载，不是 E1E 启动镜像。

## 下载

| 文件 | 类型 | 字节 | 下载 |
| --- | --- | --- | --- |
| `mini4p.cali` | JSON 校准模板 | 1,038,948 | [下载模板](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | 独立固件文件 | 165,668,256 | [下载固件](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

每个 `.sig` 文件都超过 100 MiB，因此放在 `camera-service-firmware-v1` 发布的附件中，不在 Git 检出目录中。**`git clone` 和 GitHub 的“Code → Download ZIP”不包含它。** 请使用上方固件下载链接。本机型文件夹包含 `.cali` 模板、元数据和直接下载链接。

## 文件身份与范围

固件从参考 v3_4 EXE 的 CArchive `fw` 成员中原样提取，未运行该 EXE；其字节也与对应参考 `cali_fw` 副本一致。来源 EXE SHA-256：`ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`。

SHA-256:

- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

这些散列确认所提供文件的身份，不验证厂家签名真实性或硬件/固件兼容性。本次发布提供独立文件，不提供可执行的访问流程或完整 10016 修复流程。

Mini 4 Pro 模板保留原始 `SERIAL_NUMBER` 字段，不是可直接写入任意摄像头的通用模板。

[机型元数据](manifest.json) · [全部摄像头维护文件](../../../docs/air-camera-files.zh.md)
