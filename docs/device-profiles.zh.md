# 设备配置

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.ar.md)

</div>

每个型号在 `src/drone_service/profiles/` 下有一个 JSON；使用 `mini-3-pro` 等准确 ID，不按相似名称猜测。Schema 2 字段为 `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints`, `modules`。所有模块/操作须明确声明，仅接受无人机配置；外部 schema 1 文件需要显式迁移。

`planned` 为候选操作；`experimental` 为有限制的开发；`verified` 为明确固件版本的已审证据；`unsupported` 为说明原因的不可用。加载器拒绝缺失/未知操作、重复 JSON 键及错误 schema。验证标记需版本和证据，但证据真实性仍须审查。空固件列表不表示全部版本，不能使用通配验证。

[59 条记录](model-matrix.zh.md)保留旧/替代代码，排除遥控器且不合并冲突代码。新增时复制结构，选唯一 ID，替换全部机型数据，记录来源，以 `planned` 或有依据的 `unsupported` 开始；不要继承另一机型的验证。运行 `python -m drone_service check-profiles` 与测试，随 PR 提交配置及相关测试。

配置不含猜测的 USB 端点或命令。未来映射需模式、固件、身份与重连证据。文件夹名称不能验证板修订，电池还需独立电池/控制器配置。

`reference.state` 中 `declared` 指来源声明，`excluded` 指该来源方法排除，`unmapped` 指无准确映射，不是执行状态。`source_ids` 指向参考目录。高级 `calibrate` 此字段仅表示主要桌面路线；Android 识别/共享流程另记于 `advanced_calibration_review`。桌面排除不排除 Android，共享流程也不证明成功。

`required_mode` 为 `unknown`, `normal`, `factory`, `bootloader`, `any`；未知不能当默认许可。`transport_hints` 只记录来源偏好。配置无命令包或可执行导入。可用 `python -m drone_service` 加 `matrix device_modes`、`matrix advanced_gimbal_calibration` 或 `references` 检查。

## 命令与 API 示例

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending.",
  "required_mode": "unknown",
  "reference": {
    "state": "unmapped",
    "source_ids": [],
    "notes": "No exact model-specific reference mapping established."
  }
}
```
