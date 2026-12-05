# Camera service files by model

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

This page provides actual reference assets in four aircraft folders and read-only Python components for Air 2/Air 2S. File types are identified separately: Air calibration filesystem images, the Air E1E boot/recovery reference, and Mini JSON calibration templates. These files do not provide a complete executable 10016 repair.

## Downloads and model differences

| Aircraft | Code | Reference image | Uncompressed size | Download |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 bytes | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 bytes | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/air2s-wm232-cali.zip) |

Each ZIP contains the named original image and `manifest.json`. The image bytes are unchanged from the maintainer's reference collection. The [asset manifest](../assets/camera-service/manifest.json) records model/file metadata and hashes; each device folder also has its own `manifest.json`.

Air 2's image contains camera calibration data and a board identifier. Air 2S's image also contains vision, ToF and RF calibration data. They are different filesystem snapshots and are not interchangeable. Both preserve the original template camera identity; neither is a universal calibration file for every camera or firmware.

## Device folders and E1E reference file

The four device-named folders under `assets/camera-service` are `dji-air-2/`, `dji-air-2s/`, `dji-mini-3-pro/` and `dji-mini-4-pro/`; each contains actual reference files. The ZIP names and their `factory.img` / `cali.img` contents are unchanged; the Air download paths now include the device folder.

Each Air folder also contains `e1e-bootarea.img.pro.enc`, the same **163,840-byte** E1E file from the reference project's temporary camera-service boot/recovery resources. This is a separate boot-related reference file, not either model's calibration filesystem image.

| Aircraft | Folder | Download |
| --- | --- | --- |
| DJI Air 2 / `WM231` | `dji-air-2/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2/e1e-bootarea.img.pro.enc) |
| DJI Air 2S / `WM232` | `dji-air-2s/` | [E1E](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-air-2s/e1e-bootarea.img.pro.enc) |

Both copies have SHA-256 `96ff0da46fe56e7ebdafe349b00a09cb8373c042923a61e7f862c85b01409fdb`. Matching the source bytes establishes file identity, not manufacturer stock authenticity, firmware compatibility or a successful physical-device test. Its availability does not implement a bootloader adapter, partition-writing procedure or automatic 10016 repair. The read-only image helpers below are for `factory.img` / `cali.img`; they do not parse or launch the E1E file.

## Mini JSON calibration templates

`mini3p.cali` and `mini4p.cali` contain static JSON camera calibration tables. Their model mapping was checked against the reference source's `MINI_CALI_PROFILES` / `cali_hazirlama` constants. They are different model templates, not Air E1E files or boot images. No `.sig` firmware package is included in this addition. Publishing the templates does not implement a device-writing or automatic repair workflow and does not establish model/firmware hardware compatibility. The Mini 3 Pro template is preserved unchanged and the Mini 4 Pro template retains its original `SERIAL_NUMBER` field; neither is a universal file ready to write directly to any camera.

| Aircraft | Code | File | Bytes | Download |
| --- | --- | --- | --- | --- |
| DJI Mini 3 Pro | `WM162` | `mini3p.cali` | 1,282,413 | [Mini 3 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-3-pro/mini3p.cali) |
| DJI Mini 4 Pro | `WA140` | `mini4p.cali` | 1,038,948 | [Mini 4 Pro](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/dji-mini-4-pro/mini4p.cali) |

SHA-256:

- `mini3p.cali`: `9ffd22a92cf241965719c5efa3264983bda71f81eb7320a664d2135cf9c0d1ed`.
- `mini4p.cali`: `478ad835f3bfe11add9bcb744627e46db0e213f4c10b4cdb723d04ac4be00c99`.

## Read-only source

The [Python source](../src/drone_service/camera_service/__init__.py) includes separate `air2` and `air2s` modules derived from the reference project. Each exposes:

- `MODEL_CODE` and `IMAGE_NAME` for its aircraft.
- `packaged_camera_serial(path)` to inspect the camera identity stored in a local image.
- `read_camera_serial(transport, timeout=6.0)` to request the camera identity through an existing connection.

After installing the library and extracting the image archives locally, this example reads files only:

```python
from pathlib import Path
from drone_service.camera_service import air2, air2s

print(air2.MODEL_CODE, air2.IMAGE_NAME)
print(air2.packaged_camera_serial(Path("factory.img")))
print(air2s.MODEL_CODE, air2s.IMAGE_NAME)
print(air2s.packaged_camera_serial(Path("cali.img")))
```

The returned identity is image metadata, not a compatibility certificate. No image is changed by these functions.

The device query requires an already-open transport with `read(size)`, `write(bytes)` and optional `reset_input_buffer()`. The caller must select and verify the actual aircraft; this component does not open a driver or select a device. The timeout applies per attempt, with up to three attempts. An identity prefix is not authentication.

## Scope and verification

Offline tests cover image/archive integrity and serial-response parsing through simulated transports. They do not establish a successful repair on physical hardware. An E1E boot-related reference file is included as described above. No bootloader driver, partition-writing or image-personalization workflow is implemented. The profiles' `gimbal_errors.clear_after_repair` status remains `planned`.

See [10016 model records](error-10016.md) and [testing](testing.md).
