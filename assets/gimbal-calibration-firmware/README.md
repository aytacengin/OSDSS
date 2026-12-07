# Calibration firmware catalog

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/assets/gimbal-calibration-firmware/README.ar.md)

</div>

Browse all model folders and download firmware without a connected aircraft. Flash appears beside the connected model’s packages. The Parameters page opens for every aircraft profile. Read the live table and double-click a supported numeric setting to edit it. OSDSS checks the current value, device bounds, acknowledgement and readback. New model coverage includes the reference editor’s stick response, sensitivity and camera roll settings when the device reports them. Progress reaches 100% after the operation completes.

Firmware now accepts complete model-matched packages for Mavic Mini, Mini 2, Mini 4K (WA1617), Mavic 3 Enterprise/Thermal/Multispectral, Inspire 3, FPV, Avata, Air 3, Air 3S, Mini 5 Pro, Flip, Neo, Neo 2 and Avata 2. The model list covers 26 aircraft profiles. Tests simulate transfer, installation confirmation and device rejection for the 16 additional profiles. Physical installation on those models remains unverified. Mini 2 SE, Mini 3 and Mavic 3 Classic retain their dedicated settings. Mavic 4 Pro has no active flash route.

Firmware Flasher accepts a complete local package or a download from the model catalog. Local files are checked against their embedded model, version and ARB data before transfer. Mini 2 SE and Mini 3 use the legacy Mini update protocol. Mavic 3 Classic has a separate update profile. The three added routes have been exercised with simulated devices. Installation on those three aircraft has not been tested in this release.

Local and catalog packages appear in the Firmware list. Click Flash beside the package to start installation on the connected aircraft. The progress window shows a percentage and closes when you select Done.

Opening Firmware or selecting Refresh reads the connected aircraft’s model folder in Google Drive. Files are sorted by numeric ARB level, then version. Flash downloads the selected package, checks its SHA-256, embedded model, version and ARB, and starts the supported update. The progress window shows percentages through download, transfer and installation.

Keep one folder per model under the shared Drive root. Use the exact model name or aircraft code. For example, put Mini 3 packages in `Mini3` and Mini 3 Pro packages in `Mini 3 Pro`. For profiles with the same product name, use the aircraft code. Use complete packages in each folder. Newly uploaded, replaced and removed files appear on the next refresh.

The Category column and filter distinguish gimbal calibration packages from standard firmware. Keep `Calibration` anywhere in a calibration file’s name. The catalog reads the model, version and numeric ARB for the active release from the package header. You can upload packages without adding ARB to their names. An unreadable ARB appears as Unknown and the package remains available to download.

## Hosting your own catalog

To build against your own catalog, enable Google Drive API v3 in your Google Cloud project and create your own API key restricted to the Drive API. Give the catalog folder and its files public read access. Install PHP with cURL, SimpleXML and zlib and upload `server/firmware/firmware-drive.php` to `public_html/api/`. Store your key on the server in `OSDSS_DRIVE_API_KEY` or in `~/osdss-drive-key.txt` outside the web root with permissions `0600`. Set `DRIVE_ROOT` to your Drive folder ID and `MEDIA_ENDPOINT` to your HTTPS endpoint in PHP. Set `DRIVE_SERVICE` in `src/drone_service/calibration_firmware.py` to the same endpoint before building. Keep keys out of Git and the executable.

## Registering a static package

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

Before transfer, the runtime reads and checks the actual aircraft model. Transfer completion alone is not success: transfer, installation and version-verification evidence remain separate. In `--demo`, Firmware shows local operation metadata instead of this panel and performs no network/device action.

[catalog.json](catalog.json) · [Interface guide](../../examples/reference-ui/README.md)
