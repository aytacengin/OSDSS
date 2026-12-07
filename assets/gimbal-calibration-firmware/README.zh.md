# 校准固件目录

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

无需连接飞行器即可浏览所有机型的文件夹并下载固件。刷写按钮只在已连接机型的固件旁显示。所有飞行器配置都可以打开参数页。读取设备参数表，然后双击支持的数值设置进行编辑。OSDSS 检查当前值、设备范围和写入确认，再回读结果。新增机型可编辑设备报告的摇杆响应、灵敏度和相机横滚设置。操作完成后进度达到 100%。

固件页面现可为 Mavic Mini、Mini 2、Mini 4K（WA1617）、Mavic 3 行业版、热成像版和多光谱版、Inspire 3、FPV、Avata、Air 3、Air 3S、Mini 5 Pro、Flip、Neo、Neo 2 和 Avata 2 加载与机型匹配的完整固件包。列表共包含 26 个飞行器配置。新增的 16 个配置已模拟测试传输、设备确认安装和拒绝请求的流程，尚未在这些机型上进行实机安装。Mini 2 SE、Mini 3 和 Mavic 3 Classic 继续使用各自的专用设置。Mavic 4 Pro 尚未启用刷写。

固件刷写工具支持本地完整固件包和从机型目录下载的固件。传输前会检查本地包中记录的机型、版本和 ARB 等级。Mini 2 SE 和 Mini 3 使用 Mini 系列的旧版更新协议。Mavic 3 Classic 使用单独的配置。新增的三条传输路径已通过模拟设备测试，本版本尚未在这三款真机上测试安装。

本地选择的固件包和目录中的固件包都显示在固件列表中。点击对应行的刷写按钮即可开始在已连接的飞行器上安装。进度窗口以百分比显示进度，完成后点击完成即可关闭。

打开固件页面或点击刷新时，应用会读取 Google 云端硬盘中与当前飞行器型号对应的文件夹。文件先按 ARB 数值排序，再按版本排序。点击刷写后，应用会下载所选固件包，核对 SHA-256 以及包内的机型、版本和 ARB，然后在支持的设备上开始更新。下载、传输和安装进度均以百分比显示。

请在云端硬盘根文件夹下为每个机型建立单独的文件夹，使用完整机型名称或机型代码。例如，Mini 3 的固件放在 `Mini3` 中，Mini 3 Pro 的固件放在 `Mini 3 Pro` 中。同名机型请使用机型代码。 请在各机型文件夹中上传完整固件包。刷新后会显示文件的新增、替换和删除。

类别列和筛选器可以区分云台校准包和标准固件。校准包的文件名中只需包含 `Calibration`。目录从固件包头部读取机型、版本及该版本的 ARB 数值，文件名无需包含 ARB。无法读取 ARB 时，表格显示“未读取”，文件仍可下载。

## 使用自己的目录构建应用

在自己的 Google Cloud 项目中启用 Google Drive API v3，创建仅限该 API 使用的密钥。将目录文件夹及其文件设为公开可读。在服务器上启用 PHP 的 cURL、SimpleXML 和 zlib 扩展，并把 `server/firmware/firmware-drive.php` 上传到 `public_html/api/`。将自己的密钥保存在服务器环境变量 `OSDSS_DRIVE_API_KEY` 中，或保存在网站根目录之外、权限为 `0600` 的 `~/osdss-drive-key.txt` 中。在 PHP 中将 `DRIVE_ROOT` 设为自己的文件夹 ID，将 `MEDIA_ENDPOINT` 设为自己的 HTTPS 服务地址。构建前将 `src/drone_service/calibration_firmware.py` 中的 `DRIVE_SERVICE` 设为相同地址。不要将密钥放进 Git 或可执行文件。

## 登记静态固件包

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

传输前，运行引擎读取并检查实际无人机型号。仅传输完成不算成功：传输、安装及版本验证证据保持独立。在 `--demo` 下，Firmware 显示本地操作元数据而不打开此面板，也不执行网络/设备操作。

[catalog.json](catalog.json) · [界面指南](../../examples/reference-ui/README.zh.md)
