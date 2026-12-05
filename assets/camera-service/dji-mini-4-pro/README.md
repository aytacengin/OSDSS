# DJI Mini 4 Pro files (WA140)

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/camera-service/dji-mini-4-pro/README.ar.md)

</div>

Choose the file you need below. The `.cali` file is a static JSON camera-calibration template stored in this folder. The separate `.sig` firmware file is downloaded from GitHub Releases; it is not an E1E boot image.

## Downloads

| File | Type | Bytes | Download |
| --- | --- | --- | --- |
| `mini4p.cali` | JSON calibration template | 1,038,948 | [Download template](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |
| `wa140_0802_v10.08.04.08_20231220.pro.fw.sig` | Standalone firmware file | 165,668,256 | [Download firmware](https://github.com/aytacengin/OSDSS/releases/download/camera-service-firmware-v1/wa140_0802_v10.08.04.08_20231220.pro.fw.sig) |

Each `.sig` file is larger than 100 MiB, so it is a release asset under `camera-service-firmware-v1`, outside the Git checkout. **`git clone` and GitHub's “Code → Download ZIP” do not include it.** Use the firmware download link above. This model folder contains the `.cali` template, metadata and direct download links.

## File identity and scope

The firmware was extracted unchanged from the reference v3_4 EXE's CArchive `fw` members without executing that EXE. Its bytes also match the corresponding reference `cali_fw` copy. Source EXE SHA-256: `ad65f863d5fde018c99f233a89d01f2f5df737a199beaa54943a61a4487c3f5f`.

SHA-256:

- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.
- `wa140_0802_v10.08.04.08_20231220.pro.fw.sig`: `9d11a28cb5ec1e5bfff7f21b5d3ef99ed6e633ed46fbc18079d4544bdcc42085`.

These hashes establish the identity of the supplied files; they do not authenticate a manufacturer signature or verify hardware/firmware compatibility. This publication provides standalone files, not an executable access or complete 10016 repair workflow.

The Mini 4 Pro template retains its original `SERIAL_NUMBER` field; it is not a universal template ready to write directly to any camera.

[Model metadata](manifest.json) · [All camera-service files](../../../docs/air-camera-files.md)
