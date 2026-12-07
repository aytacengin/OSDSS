# Connections, sessions and factory mode

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB and serial/COM share one connection layer. Factory-mode entry and exit remain separate, unimplemented service capabilities declared per aircraft profile.

## Manual desktop connection selection

The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement.

On the technician computer, refresh the service workspace's connections, select the intended COM or USB/LibUSB endpoint and choose **Connect**. Only that selected endpoint is queried. A **Verified remote connection** label requires supporting bridge-origin evidence; manual selection alone is insufficient, and an unverified origin is shown as **Source not verified**. Losing the connection never switches the target to another device.

Advanced calibration still requires the separate existing controller relay at `127.0.0.1:40007`; selecting a COM/LibUSB connection or using USB Bridge does not create that relay. Flashing or a mode change can alter the USB PID, interface or COM locator. Automatic continuation across those changes is not promised: refresh the list, select the returned connection explicitly and check its identity before a further operation. Remote transport availability does not establish that every service module works remotely or that a model/firmware combination is hardware-verified.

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

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](advanced-gimbal.md).

This local controller relay is a separate transport from PC serial/COM and LibUSB. No controller service profile is added, and the Android USB-host/permission layer is not ported. `controller_relay.open_controller_relay` uses the standard library; it does not install or forward a relay.
