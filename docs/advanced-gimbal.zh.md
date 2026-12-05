# 高级云台校准参考

<div dir="ltr">

[English](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.md) · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · **简体中文** · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

`advanced_gimbal_calibration` 独立于普通 `gimbal_calibration`，OSDSS 尚未迁移真实设备校准。[机型表](model-matrix.zh.md)。

当前 `MainActivity.smali` 与原始 Java 视图中的 `runWorker` 共用流程，型号分支只改变显示名称；未知但有响应的设备也能继续。此路径无机型兼容白名单。23 条识别记录不等于 23 个已成功验证的实现，缺席也不证明不兼容。

桌面 `_ADVANCED_DEVTOOL_UNSUPPORTED` 屏蔽 10 个无人机代码，启动前检查，其中 Air 2、Air 2S、Mini 3 Pro 被 Android 识别。六个已登记 Mavic 3 代码选 Joint Coarse，其余启用代码选 DevMode；批量启用不是成功证据。来源报告 WM265E 在 2026-09-03 实机维修成功，WA151 在 2026-09-04 因 yaw 未居中失败；此元数据不含准确固件与已审原始日志。

所给 APK 与 `android/digitech-gimbal/inceleme/original.apk` 相同：`com.openfcc.advcali121v3`，`1.21.4`，25,060 字节，SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`。当前源码 manifest 为 `com.digitech.gimbal`、`1.25.3`，不是该 APK 的可复现构建证明。23 对名称在 APK DEX、保存的原 Java 和当前 smali 中核对，未运行设备测试。

`calibrate` 是含准备/换姿势的单一流程，准确机型/固件和所需模式待确认。`observe_progress` 属于流程中的进度/终止消息，不证明独立查询。`cancel` 是应用 STOP 请求，不证明设备中止。竖直姿势是阶段，不是另一能力；独立 40021 Gimbal IMU 修复的工厂模式条件不能继承。

保留 Mini 4K 的 `WA1617`/`WM1617` 差异，不自动别名；Mini 3 Pro 桌面禁用、Android 共享流程识别；Lito 1 `WA152` 仅有 Android 记录。复用前审查来源、依赖与分发许可；不发布 APK 或原始命令。路径、hash 和定位见[参考目录](../src/drone_service/reference_catalog.json)的 `advanced_calibration_review`。
