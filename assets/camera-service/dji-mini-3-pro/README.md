# DJI Mini 3 Pro files (WM162)

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-3-pro/README.ar.md)

</div>

Choose the file you need below. The `.cali` file is a static JSON camera-calibration template stored in this folder. The separate `.sig` firmware file is downloaded from GitHub Releases; it is not an E1E boot image.

## Downloads

| File | Type | Bytes | Download |
| --- | --- | --- | --- |
| `mini3p.cali` | JSON calibration template | 1,282,413 | [Download template](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| `wm162_0802_v10.01.39.28_20230414.pro.fw.sig` | Standalone firmware file | 221,913,280 | [Download firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wm162_0802_v10.01.39.28_20230414.pro.fw.sig) |

Each `.sig` file is larger than 100 MiB, so it is a release asset under `camera-service-firmware-v1`, outside the Git checkout. **`git clone` and GitHub's “Code → Download ZIP” do not include it.** Use the firmware download link above. This model folder contains the `.cali` template, metadata and direct download links.

## File identity and scope

The firmware was extracted unchanged from the reference v3_4 EXE's CArchive `fw` members without executing that EXE. Its bytes also match the corresponding reference `cali_fw` copy. Source EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `wm162_0802_v10.01.39.28_20230414.pro.fw.sig`: `f6b772bb7d3e673b4e70808f8f3e4d96c6c3c8355880571c611b5e2f50605381`.

These hashes establish the identity of the supplied files; they do not authenticate a manufacturer signature or verify hardware/firmware compatibility. This publication provides standalone files, not an executable access or complete 10016 repair workflow.

The Mini 3 Pro calibration template is preserved unchanged; it is not a universal template ready to write directly to any camera.

[Model metadata](manifest.json) · [All camera-service files](../../../docs/air-camera-files.md)
