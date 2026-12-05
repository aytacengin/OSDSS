# Advanced gimbal calibration reference

`advanced_gimbal_calibration` is separate from standard `gimbal_calibration`. No live calibration procedure has been ported.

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
- Mini 3 Pro (`WM162`): recognized by Android but excluded from the primary advanced DevTool variant. Recognition does not prove support.
- Lito 1 (`WA152`): present only in Android recognition among the inspected model registries. Its profile remains reference-only.

Only descriptive metadata is published. No APK, Android implementation or raw device command is bundled. Review origin, dependencies and redistribution permissions before reusing implementation code.

**Türkçe:** Gelişmiş gimbal kalibrasyonu ayrı modüldür. APK'daki model tanıma kaydı, o drone'da kalibrasyonun çalıştığını kanıtlamaz. Gerçek cihaz uygulaması, iptal davranışı ve firmware doğrulaması henüz tamamlanmamıştır.
