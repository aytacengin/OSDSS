# Normal device services

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/normal-services.ar.md)

</div>

![Classic calibration progress](images/calibration/gimbal-classic-en.png)

On a physical DJI Spark (WM100A) running firmware `01.00.1000`, OSDSS read the aircraft serial number and package version over COM. The gimbal confirmed Joint Coarse in 13 seconds and Linear Hall in 27 seconds. Select Standard Gimbal Calibration once to run both stages. The window shows progress as a percentage. When the aircraft confirms completion, select Done to close the window.

The library now contains real serial/COM and LibUSB backends, model reading, indexed parameter operations. These are callable code paths; offline tests do not establish hardware compatibility for a particular model/firmware. These normal services do not provide complete 10016 repair. The separate advanced relay workflow is described below.

## Install and select a device

```bash
python -m pip install -e ".[transport]"
python -m drone_service service devices --kind serial
python -m drone_service service devices --kind libusb
```

The `transport` extra installs `pyserial`, `pyusb` and `libusb-package`. Native backend selection first follows PyUSB's system order: `libusb1`, `openusb`, then `libusb0`. If none loads, it tries `libusb_package.get_libusb1_backend()`. If neither path provides a usable backend, `USBBackendUnavailable` reports the missing native support. Installing a package without a usable native library is not enough. The selected backend is not replaced merely because opening a device later fails.

This supplies a user-space native library where available; it does not install an OS USB device driver, change driver binding or grant permissions. The backends discover endpoints and open only the explicitly selected locator. Listing endpoints does not open a service session. An explicitly supplied backend is preserved; callers that inject a test `usb_core` do not trigger automatic native-backend discovery.

Replace `COM3` below with the exact locator reported by discovery, and choose the actual aircraft profile. For the normal serial/LibUSB commands below, every operation except `devices` requires `--kind`, `--locator` and `--profile`; the runtime reads the aircraft model and rejects a mismatch before the requested operation. This model check is not authentication or proof of firmware compatibility. `--timeout` defaults to 2 seconds; serial `--baudrate` defaults to 115200. CLI help and errors remain English.

## Read information and save a local backup

```bash
python -m drone_service service info --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service camera-serial --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-count --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-read 0 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-list --limit 100 --kind serial --locator COM3 --profile mavic-air-2
python -m drone_service service parameters-backup parameters.json --limit 100 --kind serial --locator COM3 --profile mavic-air-2
```

These examples query the device; `parameters-backup` also writes a local JSON file and refuses to overwrite an existing file. Index `0` is only a read example, not a recommended setting. Parameter enumeration is bounded by `--limit` (default 100). Camera identity queries currently cover Air 2 (`WM231`, profile `mavic-air-2`) and Air 2S (`WM232`, profile `air-2s`). See [their source and actual reference images](air-camera-files.md).

## Write one numeric parameter

The following is syntax, with placeholders rather than a prescribed device setting:

```text
python -m drone_service service parameters-write INDEX VALUE --expected CURRENT --confirm-write --kind serial --locator COM3 --profile mavic-air-2
```

Replace `INDEX`, `VALUE` and `CURRENT` using the definition and current value read from the actual device. The client checks the expected current value, known type, device-reported bounds, write acknowledgment and readback. Supported write codecs are 8/16/32-bit signed or unsigned integers and float32. It does not write 64-bit integers, doubles, strings or arbitrary binary data, and does not provide bulk restore. Parameter CLI actions are enabled only for the declared `WM231`, `WM232`, `WM162` and `WA140` profiles; other profiles are rejected before device discovery. Parameter protocol support is experimental; no exact model/firmware combination is marked hardware-verified.

## Python interfaces and limits

- `live_transport.SerialBackend` and `LibUSBBackend`: discovery, explicit selection/open, bounded I/O and close. `LegacyTransportAdapter` supplies the already-open connection contract used by the service code.
- `identity.read_aircraft_identity`: reads and checks the model. It does not authenticate a physical device or verify reconnect/mode transitions.
- `parameter_service.ParameterClient`: `count`, `definition`, `read`, `read_all`, `backup_json` and `write`. Read results are immutable `ParameterRecord` values containing the definition, raw bytes and decoded value; the write API uses an expected current record.

Tests use simulated transports and local reference assets. They check parsing, error handling, write prerequisites/readback without operating a drone. No GUI, EXE, factory-mode automation or boot/partition-writing workflow is part of these services. [Architecture](architecture.md), [connections](transport-and-modes.md), [testing](testing.md).

Advanced calibration is available on the 18 models listed in the guide. Open the local controller relay at `127.0.0.1:40007` and follow the orientation prompts. Spark uses classic calibration. [Advanced calibration guide](advanced-gimbal.md).

The `transport` extra now includes `libusb-package` as a fallback after existing PyUSB system backends. A separate Google Platform-Tools 33.0.3 Windows x86 fastboot bundle is available with companion DLLs and original notices. Neither installs OS USB drivers or completes 10016 repair; Air reference files, including `libusbex.exe`, are available separately; an OSDSS execution adapter is not implemented. [Air helper files and details](../assets/tools/windows-x86/air-camera-service/README.md). [Fastboot files](../assets/tools/windows-x86/fastboot/README.md).
