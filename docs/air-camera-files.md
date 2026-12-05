# Air 2 and Air 2S camera source and image downloads

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/air-camera-files.ar.md)

</div>

This page provides actual reference image files and read-only Python components, separated by aircraft. It does not provide a complete executable 10016 repair.

## Downloads and model differences

| Aircraft | Code | Reference image | Uncompressed size | Download |
| --- | --- | --- | --- | --- |
| DJI Air 2 | `WM231` | `factory.img` | 17,563,648 bytes | [Air 2 ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2-wm231-factory.zip) |
| DJI Air 2S | `WM232` | `cali.img` | 67,108,864 bytes | [Air 2S ZIP](https://github.com/aytacengin/OSDSS/raw/refs/heads/main/assets/camera-service/air2s-wm232-cali.zip) |

Each ZIP contains the named original image and `manifest.json`. The image bytes are unchanged from the maintainer's reference collection. The [asset manifest](../assets/camera-service/manifest.json) records the model, filename, size and SHA-256 hashes of the image and archive.

Air 2's image contains camera calibration data and a board identifier. Air 2S's image also contains vision, ToF and RF calibration data. They are different filesystem snapshots and are not interchangeable. Both preserve the original template camera identity; neither is a universal calibration file for every camera or firmware.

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

Offline tests cover image/archive integrity and serial-response parsing through simulated transports. They do not establish a successful repair on physical hardware. There is no boot loader, boot image, partition-writing or image-personalization workflow in this increment. The profiles' `gimbal_errors.clear_after_repair` status remains `planned`.

See [10016 model records](error-10016.md) and [testing](testing.md).
