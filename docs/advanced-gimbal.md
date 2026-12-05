# Advanced gimbal calibration reference

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

`advanced_gimbal_calibration` is separate from standard `gimbal_calibration`. No live calibration procedure has been ported.

[Model-by-model table](model-matrix.md) · [Türkçe model listesi](model-matrix.md)

## Model support depends on the method

The Android folder was rechecked beyond its model names: the current `MainActivity.smali` `runWorker` method and the saved original Java view both use a shared calibration routine. After detection, the model-specific branch changes the displayed name. A responding device whose model is unknown can also reach the same routine. There is no per-model compatibility allowlist in this path. The Android model guide itself calls these entries a recognition list.

All 23 named Android codes therefore have **recognition plus a shared calibration path**, not 23 independently verified calibration implementations. Codes absent from that table cannot be marked incompatible on this evidence alone.

The desktop project has a different rule: `_ADVANCED_DEVTOOL_UNSUPPORTED` disables 10 aircraft codes, and `uygulama.py` checks this before starting advanced calibration. This includes Air 2, Air 2S and Mini 3 Pro, which Android recognizes. Other primary codes are enabled by a bulk registry rule: six registered Mavic 3 family codes select Joint Coarse; the remaining enabled codes select DevMode. An enabled flag does not prove success on each model.

Two source comments provide more specific results:

- **Mavic 3 Enterprise (`WM265E`):** a successful live Joint Coarse repair is reported on 2026-09-03; this is the only code marked `advanced_gimbal_live_verified` by that registry. The reviewed metadata does not include its exact firmware version or raw test log.
- **Lito X1 (`WA151`):** a failed attempt is reported on 2026-09-04 because yaw did not center. Its enabled registry flag must not be presented as a passed test.

These are reference-project observations. OSDSS still needs its own implementation and model/firmware validation. File hashes and precise inspection locations are in `advanced_calibration_review` in the [reference catalog](../src/drone_service/reference_catalog.json).

## Artifact and source identity

The supplied `gelismis-gimbal-kalibrasyonuv3.apk` is byte-identical to `android/digitech-gimbal/inceleme/original.apk` in the primary reference.

| Reference | Identity |
| --- | --- |
| Supplied APK | `com.openfcc.advcali121v3`, version `1.21.4`, 25,060 bytes |
| APK SHA-256 | `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942` |
| Current source manifest | `com.digitech.gimbal`, version `1.25.3` |

The current source is a different version, not a reproduced build of the supplied APK. The 23-entry recognition table was checked in APK DEX declarations, the saved original Java view and current `MainActivity.smali`. These are ordinary offline package/source observations, not runtime or hardware tests. Fingerprints and locations are in the [reference catalog](../src/drone_service/reference_catalog.json).

## API boundaries

| Operation | Reference observation | Unresolved |
| --- | --- | --- |
| `calibrate` | One workflow with preparation and position-change stages | Exact model/firmware compatibility and required mode |
| `observe_progress` | Progress and terminal messages inside the workflow | A standalone status query is not established |
| `cancel` | Application STOP control | Device-side abort and physical stop require separate confirmation |

A vertical-position instruction is a stage, not another verified calibration capability. The newer source's separate 40021 Gimbal IMU Data repair belongs under `gimbal_errors`; its factory-mode behavior does not establish this workflow's prerequisites.

## Preserved differences

- Mini 4K: `WA1617` in the primary registry, `WM1617` in Android recognition. Separate records preserve this unresolved disagreement; no automatic alias transfers capabilities.
- Mini 3 Pro (`WM162`): desktop DevTool is disabled; Android recognizes it and reaches the shared workflow. Neither observation establishes verified OSDSS support.
- Lito 1 (`WA152`): present only in Android recognition among the inspected model registries. Its profile remains reference-only.

Only descriptive metadata is published. No APK, Android implementation or raw device command is bundled. Review origin, dependencies and redistribution permissions before reusing implementation code.

**Türkçe:** Android kaynağında 23 model tanınıyor ve ortak kalibrasyon akışı bulunuyor; tanınmayan model de yanıt verirse aynı akışa girebiliyor. Masaüstü DevTool'un kapsam dışı bırakması ayrı bir yöntem kararıdır. [Türkçe tabloda](model-matrix.md) iki yöntem ile kaynakta kayıtlı başarılı/başarısız denemeler ayrı gösterilir. OSDSS'nin canlı cihaz uygulaması henüz tamamlanmadı.
