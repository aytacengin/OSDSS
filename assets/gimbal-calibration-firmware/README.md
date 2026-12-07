# Calibration firmware catalog

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

Firmware Flasher accepts a complete local package or a download from the model catalog. Local files are checked against their embedded model, version and ARB data before transfer. Mini 2 SE and Mini 3 use the legacy Mini update protocol. Mavic 3 Classic has a separate update profile. The three added routes have been exercised with simulated devices. Installation on those three aircraft has not been tested in this release.

Local and catalog packages appear in the Firmware list. Click Flash beside the package to start installation on the connected aircraft. The progress window shows a percentage and closes when you select Done.

The initial catalog is empty: no calibration firmware has been added here. This catalog keeps each aircraft profile separate and orders records by numeric ARB level, then natural version order.

The maintainer supplies the model and ARB declarations; the software does not read ARB from the device or infer it from filenames. SHA-256 and exact size verify file identity, not manufacturer signatures or hardware compatibility.

The root catalog uses `schema_version: 1` and a `firmware` array. Each record contains:

```json
{"schema_version": 1, "firmware": []}
```

- `id`, `profile_id`, `model_code`: Unique record and exact aircraft profile/code
- `arb`: Nonnegative integer ARB declaration
- `version`, `filename`: Version and unchanged filename
- `size_bytes`, `sha256`: Byte count and SHA-256
- `download_url`: Project download address
- `purpose`: Always `gimbal_calibration`
- `model_arb_basis`, `vendor_signature_verified`: Always `user_declared` and `false`
- `compatibility_source`: Optional declaration-source description

From the repository root, register an existing file using your actual profile, ARB level and version:

```bash
python tools/register_calibration_firmware.py --file FILE --profile PROFILE --arb LEVEL --version VERSION
```

Files smaller than 100 MiB are copied unchanged under `PROFILE/arb-N/VERSION/FILENAME`. Files of 100 MiB or more require `--download-url EXISTING_RELEASE_URL` and are not copied into Git. Registration neither uploads nor executes the file. Downloads are limited to this project’s raw assets/releases and checked against exact size and SHA-256.

The calibration-firmware catalog is initially empty, so there are no package rows to download or flash yet. Refreshing the catalog and downloading files are explicit actions. Downloads verify exact size and SHA-256; Flash also requires explicit device selection and confirmation that the model and ARB match. ARB is not read automatically.

Before transfer, the runtime reads and checks the actual aircraft model. Transfer completion alone is not success: transfer, installation and version-verification evidence remain separate. In `--demo`, Firmware shows local operation metadata instead of this panel and performs no network/device action.

[catalog.json](catalog.json) · [Interface guide](../../examples/reference-ui/README.md)
