# DJI drone models and calibration references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/model-matrix.ar.md)

</div>

On a physical DJI Spark (WM100A) running firmware `01.00.1000`, OSDSS read the aircraft serial number and package version over COM. The gimbal confirmed Joint Coarse in 13 seconds and Linear Hall in 27 seconds. Select Standard Gimbal Calibration once to run both stages. The window shows progress as a percentage. When the aircraft confirms completion, select Done to close the window.

Open the gimbal menu for your aircraft. Its first card launches Standard Gimbal Calibration or Advanced Gimbal Calibration. The code cards below are model-specific. 40021 applies to all catalog aircraft except Spark, Mavic Pro and Mavic Air. 40011 (except on Spark) appears on models with standard calibration. The combined 10016 / 10017 camera card appears on these 15 models — Mavic Air 2, Air 2S, Mini 3 Pro, Mini 4 Pro, Mini 5 Pro, Mavic 4 Pro, Air 3, Air 3S, Flip, Neo, Neo 2, Avata 2, Avata 360, Lito 1, Lito X1.

[Türkçe liste](model-matrix.md)

**60 aircraft-code records. DJI drones only; controllers are outside the current scope.** Codes and names come from the supplied references, including legacy alternatives and an unresolved Mini 4K code difference.

**The Android calibration and desktop DevTool methods have separate columns.** The earlier single advanced-calibration column showed only the desktop registry rule; it did not describe the Android method.

How to read the table:

- **Named; shared workflow:** the Android source recognizes this code and reaches a common calibration routine. It has no model-specific compatibility allowlist and can also continue with an unknown model that responds. This is code-path evidence, not a passed device test.
- **Not listed:** the exact code is absent from Android recognition. This does not mean unsupported.
- **Enabled: DevMode / Joint Coarse:** the desktop registry enables that method. Its bulk default is not a separate successful test of every model.
- **Disabled: DevTool:** the desktop application blocks that method. It says nothing about the separate Android method.
- **No registry entry / No mapping:** the reviewed source supplies no exact mapping.

Advanced calibration is available on the 18 models listed in the guide. Open the local controller relay at `127.0.0.1:40007` and follow the orientation prompts. Spark uses classic calibration. [Advanced calibration guide](advanced-gimbal.md).

## Recorded device-test reports in the source

| Model | Source report | What it establishes |
| --- | --- | --- |
| Mavic 3 Enterprise (`WM265E`) | Successful Joint Coarse repair reported on 2026-09-03 | Source reports a live success; exact firmware and a reviewed test log are not supplied here. OSDSS is not yet verified. |
| Lito X1 (`WA151`) | Failed calibration reported on 2026-09-04; yaw did not center | Enabled in the registry, but this recorded attempt failed. It is not a blanket Android or all-firmware exclusion. |

## Model list

Factory-mode and firmware columns also describe the primary reference. “USB route disabled” refers to the primary USB firmware-update method, not every possible update method.

| Aircraft / profile | Code | Android advanced calibration | Desktop advanced calibration | Factory mode | Firmware update |
| --- | --- | --- | --- | --- | --- |
| [DJI Agras MG-1](../src/drone_service/profiles/agras-mg-1.json) | `MG1` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Agras MG-1S](../src/drone_service/profiles/agras-mg-1s.json) | `MG1S` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Air 2](../src/drone_service/profiles/mavic-air-2.json) | `WM231` | Named; shared workflow | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Air 2S](../src/drone_service/profiles/air-2s.json) | `WM232` | Named; shared workflow | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Air 3](../src/drone_service/profiles/air-3.json) | `WA233` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Air 3S](../src/drone_service/profiles/air-3s.json) | `WA234` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Avata](../src/drone_service/profiles/avata.json) | `WM169` | Not listed | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Avata 2](../src/drone_service/profiles/avata-2.json) | `WA520` | Not listed | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Avata 360](../src/drone_service/profiles/avata-360.json) | `WA530` | Named; shared workflow | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI FPV](../src/drone_service/profiles/fpv.json) | `WM170` | Not listed | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Flip](../src/drone_service/profiles/flip.json) | `WA141` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Inspire 1](../src/drone_service/profiles/inspire-1.json) | `WM600` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Inspire 1 Pro](../src/drone_service/profiles/inspire-1-pro.json) | `WM610` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Inspire 2](../src/drone_service/profiles/inspire-2.json) | `WM620` | Not listed | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Inspire 3](../src/drone_service/profiles/inspire-3.json) | `WM630` | Not listed | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Lito 1](../src/drone_service/profiles/lito-1.json) | `WA152` | Named; shared workflow | No registry entry | Declared in project notes | No mapping |
| [DJI Lito X1](../src/drone_service/profiles/lito-x1.json) | `WA151` | Named; shared workflow | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Matrice 100](../src/drone_service/profiles/matrice-100.json) | `MAT100` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Matrice 200](../src/drone_service/profiles/matrice-200.json) | `MAT200` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Matrice 4T](../src/drone_service/profiles/matrice-4t.json) | `WA345T` | — | — | Declared in project notes | — |
| [DJI Matrice 600](../src/drone_service/profiles/matrice-600.json) | `MAT600` | Not listed | Enabled: DevMode | Enabled by registry | No mapping |
| [DJI Mavic 2](../src/drone_service/profiles/mavic-2.json) | `WM240` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mavic 2 Enterprise](../src/drone_service/profiles/mavic-2-enterprise.json) | `WM245` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mavic 2 Enterprise (RTK)](../src/drone_service/profiles/mavic-2-enterprise-rtk.json) | `WM247` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mavic 2 Enterprise Dual](../src/drone_service/profiles/mavic-2-enterprise-dual.json) | `WM246` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mavic 3](../src/drone_service/profiles/mavic-3.json) | `WM260` | Named; shared workflow | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 3 Classic](../src/drone_service/profiles/mavic-3-classic.json) | `WM2605` | Named; shared workflow | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 3 Enterprise](../src/drone_service/profiles/mavic-3-enterprise.json) | `WM265E` | Not listed | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 3 Multispectral](../src/drone_service/profiles/mavic-3-multispectral.json) | `WM265M` | Not listed | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 3 Pro](../src/drone_service/profiles/mavic-3-pro.json) | `WM261` | Named; shared workflow | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 3 Thermal](../src/drone_service/profiles/mavic-3-thermal.json) | `WM265T` | Not listed | Enabled: Joint Coarse | Enabled by registry | Route defined |
| [DJI Mavic 4 Pro](../src/drone_service/profiles/mavic-4-pro.json) | `WA341` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Mavic Air](../src/drone_service/profiles/mavic-air.json) | `WM230` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mavic Mini](../src/drone_service/profiles/mavic-mini.json) | `WM160` | Named; shared workflow | Enabled: DevMode | Disabled by registry | Route defined |
| [DJI Mavic Pro](../src/drone_service/profiles/mavic-pro.json) | `WM220` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |
| [DJI Mini 2](../src/drone_service/profiles/mini-2.json) | `WM161` | Named; shared workflow | Enabled: DevMode | Disabled by registry | Route defined |
| [DJI Mini 2 SE](../src/drone_service/profiles/mini-2-se.json) | `WM1615` | Named; shared workflow | Enabled: DevMode | Disabled by registry | Route defined |
| [DJI Mini 3](../src/drone_service/profiles/mini-3.json) | `WM163` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Mini 3 Pro](../src/drone_service/profiles/mini-3-pro.json) | `WM162` | Named; shared workflow | Disabled: DevTool | Enabled by registry | Route defined |
| [DJI Mini 4 Pro](../src/drone_service/profiles/mini-4-pro.json) | `WA140` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k.json) | `WA1617` | Not listed | Enabled: DevMode | Disabled by registry | Route defined |
| [DJI Mini 4K](../src/drone_service/profiles/mini-4k-wm1617.json) | `WM1617` | Named; shared workflow | No registry entry | Excluded in project notes | No mapping |
| [DJI Mini 5 Pro](../src/drone_service/profiles/mini-5-pro.json) | `WA150` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Mini SE](../src/drone_service/profiles/mini-se.json) | `WM1605` | Named; shared workflow | Enabled: DevMode | Disabled by registry | Route defined |
| [DJI Neo](../src/drone_service/profiles/neo.json) | `WA521` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Neo 2](../src/drone_service/profiles/neo-2.json) | `WA020` | Named; shared workflow | Enabled: DevMode | Enabled by registry | Route defined |
| [DJI Phantom 3 4K](../src/drone_service/profiles/phantom-3-4k.json) | `WM325` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced-p3s.json) | `P3S` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Advanced](../src/drone_service/profiles/phantom-3-advanced.json) | `WM322` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional-p3x.json) | `P3X` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Professional](../src/drone_service/profiles/phantom-3-professional.json) | `WM323` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard-p3c.json) | `P3C` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 3 Standard](../src/drone_service/profiles/phantom-3-standard.json) | `WM321` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 Advanced](../src/drone_service/profiles/phantom-4-advanced.json) | `WM332` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 Multispectral](../src/drone_service/profiles/phantom-4-multispectral.json) | `WM336` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 Pro 2.0](../src/drone_service/profiles/phantom-4-pro-2-0.json) | `WM335` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 Professional](../src/drone_service/profiles/phantom-4-professional.json) | `WM331` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 RTK](../src/drone_service/profiles/phantom-4-rtk.json) | `WM334` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Phantom 4 Standard](../src/drone_service/profiles/phantom-4-standard.json) | `WM330` | Not listed | Enabled: DevMode | Enabled by registry | USB route disabled |
| [DJI Spark](../src/drone_service/profiles/spark.json) | `WM100` / `WM100A` | Not listed | Disabled: DevTool | Disabled by registry | Route defined |

## Source differences and evidence

- Air 2 (`WM231`), Air 2S (`WM232`) and Mini 3 Pro (`WM162`): desktop DevTool is disabled, while Android recognizes the models and has a shared calibration path. A single unsupported label would conflate these methods.
- Mini 4K: primary registry `WA1617`, Android `WM1617`. No automatic alias or capability transfer before identity review.
- Lito 1 (`WA152`): named by Android, without a primary desktop registry entry.
- Mavic 3 Cine occurs in a family-selection set but has no standalone primary model record; no extra profile is inferred.

Reviewed paths, line locators and SHA-256 hashes are recorded in `advanced_calibration_review` in the [reference catalog](../src/drone_service/reference_catalog.json). See the [advanced-calibration review](advanced-gimbal.md) for method details.
