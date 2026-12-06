# 诊断记录与源码更新检查

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/diagnostics.ar.md)

</div>

操作诊断记录在应用重启后仍保留本地历史。 本地记录、可选分享和 GitHub 源码检查是独立操作。

## 本地记录与保留

Windows 日志位于 `%LOCALAPPDATA%/OSDSS/logs`；Linux 位于 `$XDG_STATE_HOME/OSDSS/logs`（默认 `~/.local/state/OSDSS/logs`）。每个应用会话最多保留五个 1 MiB JSONL 文件，保留最近十个会话（日志文件最多 50 MiB）。独立待发送队列最多 500 个事件 / 8 MiB。

`session_id` 标识应用会话，`device_session_id` 标识观察到的连接，`operation_id` 标识已启动操作。`timestamp` 和 `started_at` 使用含本地时区偏移的 ISO 8601；`duration_ms` 由单调时钟测量耗时。非终结事件还可使用 `info` 或 `started`。

## 设备与操作证据

记录区分连接会话和操作标识、检测到的机型、带时区偏移的时间戳、耗时、结果及相关错误详情。结果区分 success、failed、unverified 和 cancelled；未经验证不等于成功，取消也不独立证明设备已停止。

已安装固件是从连接的无人机实际读取的值。选中的下载/软件包版本不能证明设备已安装该版本。无法读取或读取失败时，已安装版本保持未知。

检测及常规服务操作前，从无人机 formal 固件配置读取已安装的整体固件版本。读取状态/来源/观察时间分别记录；不会用组件版本或刷写目标版本替代。

## 导出与可选分享

在“日志与更新”中打开日志文件夹或导出当前会话。导出 ZIP 包含该会话的 JSONL 文件及 `report.json` 元数据，不覆盖已有导出文件。原始服务数据包、序列号字段及参数值不会作为结果负载记录。

诊断记录尽量减少个人信息。序列号、用户名、本地路径和令牌按已实现的字段及模式规则脱敏；分享前请检查报告。

没有已保存设置的首次使用中，桌面应用预填 `https://djiservicetool.com/api/osdss/diagnostics`，诊断分享和使用登记同意仍关闭。保留已有设置，包括明确保存的空端点。独立 `Journal()` 库的默认端点仍为空。启用分享并保存有效端点后，新的缩减事件进入队列，不自动添加旧本地历史。可手动发送待处理日志。启用后的后台发送每 30 秒尝试一次，错误后退避五分钟。仅删除服务器确认接收的事件 ID；关闭分享即停止发送。

分享为可选操作，需要明确同意及已配置的 HTTPS 服务器。只发送缩减后的诊断报告。接收器已部署在下述生产端点；发送仍需相应的明确同意。

## 可选使用登记

可选的首次启动表单只在本地预填计算机名称。搜索并选择国家，然后从该国的离线列表选择城市。国家显示名称支持全部 12 种界面语言；城市和地区名称保留数据源的拼写。不使用 GPS、IP 定位或外部位置查询。不登记并继续仍可使用所有服务工具，无需 OSDSS 账号或登录。以后可在日志与更新中更改偏好。

主窗口的使用登记卡片显示已保存的计算机名称、国家/城市及登记分享偏好。“编辑”重新打开登记表单，保存后卡片刷新。分享指示反映的是同意状态，不表示服务器连接或送达确认。

用 X 或 Escape 关闭登记表单不会保存选择，也不会改变现有资料或同意状态。如果尚未保存决定，下次启动会再次询问。只有“保存偏好”或“不登记并继续”会记录决定；此前明确跳过的选择会被保留。不会重置现有偏好。

随附数据快照包含 250 个国家或地区及 155,262 条可选位置记录。土耳其的城市选择只列出 81 个省，不含区县或街区；标签仅显示省名，例如 İstanbul。其他国家保留社区数据中的城市、城镇和区县记录；26 个国家或地区没有城市记录。数据覆盖全球，但不包含每个聚居地。位置为可选项：可以将两项留空，也可只选国家而不选城市。土耳其以外的城市标签包含地区；仍然重名时附加来源 ID。保存值使用规范英文国家名称及所选位置标签，不随界面语言改变。

旧国家/城市记录只有唯一匹配时才自动恢复选择。无法识别或有歧义的旧文本会保留显示供检查，保存前须改为列表选项或清空。“不登记并继续”保留之前保存的位置并关闭同意。城市列表为空与数据加载失败会分别提示。

数据来自 [Countries States Cities Database](https://github.com/dr5hn/countries-states-cities-database)，快照 v5.2.0-export.1；国家标签采用 Unicode CLDR 48.0.0。参见[数据署名与许可](../THIRD_PARTY_NOTICES.zh.md)。

![离线国家和城市选择](../examples/reference-ui/registration-zh.png)

截图使用虚构计算机名称“OSDSS Demo PC”和土耳其/伊斯坦布尔示例选择，并非用户位置记录。

使用登记同意与诊断日志分享独立。使用随机持久安装 UUID，不使用硬件指纹。仅登记同意后才发送计算机名称、选定的国家/城市及使用活动；此时诊断报告可通过 installation_id 关联。未配置 HTTPS 连接时登记保持待发送。应用运行时，已同意的活动每 15 分钟发送心跳；撤销同意即停止后续登记/活动发送。

接收器源码包含管理面板，可查看计算机名称、选定的国家/城市、首次/最后出现时间及 24 小时内活动，并按机型、已安装固件和状态过滤诊断。first_seen/last_seen 使用服务器 UTC。登记记录默认从最后一次心跳起保留 90 天；诊断事件单独保留 30 天。接收器及五语言管理面板已于 2026-12-06 部署。

登记偏好及随机 UUID 保存在日志文件夹旁的本地 `installation-registration.json`。拒绝也会保存选择；计算机名称/国家/城市不会复制到普通诊断日志。撤销同意会停止后续发送，但不会删除服务器此前已接受的记录。

## 服务器状态

PHP 接收器源码要求 PHP 8.1+、PDO/pdo_sqlite 和 HTTPS。自行托管的 Apache 还需 mod_rewrite、.htaccess AllowOverride 及向 PHP 转发 Authorization 请求头；部署后请验证路由和经过身份验证的 API。仅供公开访问的文件放在 Web 根目录；接收器代码、私有配置和 SQLite 数据放在目录外。管理面板仅在内存中保留 bearer 令牌，不写入浏览器持久存储。管理员 bearer 令牌和 IP 哈希密钥保存在私有配置中。诊断事件默认保留 30 天，并限制请求/事件量。生产端点为 `https://djiservicetool.com/api/osdss/diagnostics`。

2026-12-06 的在线验证确认了一条合成登记和一个诊断事件的送达、队列确认/移除以及管理 API 回读。未发送真实计算机名称/位置或无人机数据；这是服务器投递测试，不是实机验证。

## cPanel 接收器设置

接收器管理面板支持英语、土耳其语、简体中文、印地语和阿拉伯语，默认土耳其语。其语言选择器与 12 语言桌面界面独立。

1. 将私有包放在 `/home/ACCOUNT/osdss-diagnostics/`：包含 `src/`、`bin/` 及从示例复制的 `config.php`。以 `0700` 权限创建数据目录，在私有配置中设置互相独立的随机 `admin_token` 和 `ip_hash_secret`。
2. 将公开文件 `index.php`、`.htaccess`、`admin.html`、`admin.js`、`admin.css` 直接放入 `public_html/api/osdss/`。不要创建 `diagnostics/` 子目录：路由为 `/api/osdss/diagnostics`，客户端拒绝重定向。
3. 设置 `OSDSS_DIAGNOSTICS_CONFIG`，或将公开入口的配置路径指向私有 `config.php`。将下方命令中的 `PHP_BINARY` 和 `ACCOUNT` 替换为实际托管值，配置每日清理任务。

```text
PHP_BINARY /home/ACCOUNT/osdss-diagnostics/bin/cleanup.php /home/ACCOUNT/osdss-diagnostics/config.php /home/ACCOUNT/public_html
```

管理页面为 `/api/osdss/admin.html`，获取数据需要管理员 bearer 令牌。这些说明仍可用于自行托管。

[接收入口与配置示例](../server/diagnostics/public/index.php) · [config.example.php](../server/diagnostics/config.example.php)

## GitHub 源码检查

GitHub 检查将可用的本地源码修订与仓库当前修订及近期变更比较。它不会安装更新、执行下载代码或上传应用 EXE。未知的本地修订不得显示为最新。

源码检查结果缓存 15 分钟。在 GitHub 查看变更会打开源码比较或提交历史；API 失败仍显示为错误，缺少构建修订时显示未知而非最新。
