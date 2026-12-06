# Primary reference and migration

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

The primary technical reference is the maintainer's existing **DJI Service Tool** project. It contains separate connection/protocol code, a central model registry, gimbal work and a parameter editor, alongside the original application.

The initial open-source foundation used model names/codes as catalog metadata and architectural reference. Selected normal service implementations are now ported as independent library components. OSDSS does not import or execute the original application as a whole.

The expanded inventory contains 57 aircraft codes from the primary registry plus two additional Android recognition codes. Controller records are excluded. Selected declarations are extracted using Python AST literals without importing the reference application. Source fingerprints, unresolved differences and board filename hints are in `reference_catalog.json`; see the [model inventory](model-matrix.md).

This covers the central registry, selected current service components, Android gimbal reference, board archive and battery distribution. It is not an audit of every historical backup, binary or unrelated analysis folder. Exact model mappings that have not been established remain `unmapped`.

## Migrated executable components and files

`live_transport` provides explicit serial/COM and LibUSB endpoint selection and bounded I/O; `identity` reads the aircraft model. `camera_service.air2` and `camera_service.air2s` port the normal camera-identity and read-only local image inspection functions. `parameter_service` ports indexed count/definition/value/list/backup and single numeric writes with decoded type/bounds, a matching acknowledgment and readback. Parameter CLI trial profiles are WM231, WM232, WM162 and WA140. `gimbal_service` ports normal zero-point centering only within the WM162 reference test context; it is separate from general and advanced calibration. Source files and adaptations are recorded in the modules; [normal-service usage](normal-services.md) describes the runtime limits.

Actual reference image archives are available under `assets/camera-service/`: Air 2 / WM231 uses `factory.img`; Air 2S / WM232 uses `cali.img`. They preserve the provided image contents and include file-size/hash manifests. [Air camera files](air-camera-files.md) links each archive and its model distinction. Their presence is not a complete 10016 repair implementation.

This migration covers selected components, not all capabilities or files from the original project. The interface and a local alpha build now exist, but complete 10016 repair and all-module coverage remain unimplemented. Tests use simulated connections and local assets; no OSDSS model/firmware combination is hardware-verified.

## Advanced Android gimbal reference

The source folder `android/digitech-gimbal` and supplied APK are tracked as separate versions. Recognition metadata, shared-workflow control flow and procedure boundaries were inspected. Desktop registry exclusions and source-reported device-test results are recorded separately; see [artifact identity and method-specific findings](advanced-gimbal.md). The shared advanced workflow is now ported into `advanced_gimbal_service`, with physical prompts exposed as callbacks. The Android UI, APK and Android USB-host/permission layer are not imported.

## Review one component at a time

For each proposed component, record:

1. Original file and responsible author/source.
2. License or permission allowing redistribution.
3. Dependencies, including vendor binaries and other projects' code.
4. UI, activation, account or payment dependencies that must be decoupled.
5. Device/model/firmware assumptions.
6. Offline tests and separate hardware evidence.

Keep device command implementations out of a migration until their source, behavior and compatibility have been reviewed. Preserve third-party license notices when permitted code is reused.

## Board-document reference

The repository now includes the supplied collection of 48 board documents (29 PCB and 19 PDF), with original paths and file bytes preserved. Readable model labels and the maintainer-identified Phantom 4 Pro IMU association are metadata, not board-revision verification. [Board library](../assets/board-library/README.md).

PDF, board images, PCB layout data and electrical schematics are different document types. File extensions and names are metadata, not proof that a file contains an electrical schematic or a particular board revision.

## Battery reference

The two supplied BatteryKiller executables were inspected statically without running them. Normal CP2112/SBS reading is now implemented independently in Python. The ReadInfo flow supplied four cell-register mappings; its separate ReadFW and CellVoltage handlers were empty. Five original managed-resource PNGs were extracted unchanged, and tab/control associations match in both versions. The reference EXEs and DLLs are not imported as the battery runtime. [Battery guide](battery-service.md).

## Related open-source work

[o-gs/dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) is a useful example of a source-based tool collection with both file-oriented and hardware-oriented tools. It is a related reference, not the primary codebase or a dependency of this foundation.

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](advanced-gimbal.md).

## Additional static operation review

The five Unseal / Unseal 2 / Clear PF / Clear PF 2 / Reset Chip handlers are non-empty and match between the two supplied versions. The separate Reset control resets the CP2112 bridge and closes its connection, rather than performing Reset Chip. Selected handler bodies contain no model/chip/firmware or voltage/temperature gate and no expected-result readback; transfer checks are not hardware-result verification. See the [operation comparison](battery-service.md#battery-killer-service-review).

Unseal and PF changes remain unimplemented. OSDSS separately adds a conditional R2 BMS restart: explicit adapter/profile/confirmation, fresh consistent chip and firmware identity, and an already unsealed/full-access state are required. Standard SBS reading stays read-only. The restart sends at most one request, with no automatic retry or security-state change; its result is never treated as a verified restart. Custom firmware may report the same identity, and no battery/model/firmware combination is hardware-verified.

| Source distribution label | Executable | SHA-256 |
| --- | --- | --- |
| 2021-06-13 | `DJI_Battery_Killer.exe` | `07f790a3d91b17f9608aa2b397b4df68f123eec75941eae9e7334822f9d0edea` |
| 2021-06-26 | `DJIBatteryKiller.exe` | `c407dd8f1fae270459d780214f3d676d589161a8f810f4066d99fda31f778c36` |

These dates identify the supplied distributions, not an embedded PE FileVersion. The binaries were not run and no command/key values or device procedure are published in this review.
