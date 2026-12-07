# Connections, sessions and factory mode

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB and serial/COM share one connection layer. Factory-mode entry and exit remain separate, unimplemented service capabilities declared per aircraft profile.

## Manual desktop connection selection

OSDSS automatically identifies a DJI aircraft over COM or LibUSB and shows its name and port in the fixed header. While it remains connected, OSDSS checks that the endpoint is present without reopening it. The USB device list is on the customer’s USB Bridge screen.

Return to the service module. OSDSS identifies the attached aircraft automatically. If the USB identity changes, check the new connection before continuing.

Advanced calibration uses the separate controller relay at `127.0.0.1:40007`. Physical service operations require their usual confirmations.

## Implemented normal connections

- `transport.py`: shared endpoint/discovery/read/write/close contracts.
- `live_transport.py`: optional `SerialBackend` and `LibUSBBackend`, exact endpoint selection, bounded reads/writes, short-write/disconnection reporting and close. `LegacyTransportAdapter` connects these backends to the reference service interfaces.
- `identity.py` and `service_cli.py`: read and compare the aircraft model before the requested operation. Each command owns its connection and closes it afterwards. A model string is not authentication.
- Normal services: camera identity queries on Air 2/Air 2S; experimental parameter operations on WM231/WM232/WM162/WA140; separate experimental centering on WM162 only. [Commands and Python API](normal-services.md).
- `device_session.py`: the existing offline identity/reconnect/mode observation model, tested with synthetic observations. It is not integrated proof of physical device continuity across reconnects.
- `device_modes`: profile definitions for mode query, factory entry and normal return; no device-mode command implementation.

## Mode changes and reconnects remain future work

The intended mode-changing sequence is: select the exact profile; discover current endpoints; corroborate model, identity and physical topology; check implementation, firmware and required mode; make a reviewed model-specific transition and invalidate old observations; rediscover the same physical device in the expected mode; perform the operation and report the actual outcome and last known mode. This complete sequence is an architectural contract, not the behavior promised by the current normal-service commands.

Reboot may change USB address, PID, interfaces, endpoints and COM name. Another device can occupy the same port. The current CLI does not automatically reconnect or validate a factory-mode transition. A connection or acknowledgment alone does not prove completion, and missing/ambiguous identity must not be guessed.

`required_mode` records an operation's prerequisite; `unknown` means unresolved. The separate 40021 repair does not establish a factory-mode requirement for advanced calibration. Existing normal-service source and offline tests do not establish hardware/firmware compatibility. [Architecture](architecture.md), [testing](testing.md).

The Android-derived advanced calibration workflow is available for the 23 aircraft codes recognized by the Android app. Open Advanced gimbal calibration with the authorized local controller relay running at `127.0.0.1:40007`. Follow the position prompts. Spark is absent from that Android table. Physical model and firmware validation is still pending. [Advanced calibration guide](advanced-gimbal.md).

This local controller relay is a separate transport from PC serial/COM and LibUSB. No controller service profile is added, and the Android USB-host/permission layer is not ported. `controller_relay.open_controller_relay` uses the standard library; it does not install or forward a relay.
