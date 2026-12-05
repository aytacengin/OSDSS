# Architecture

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

OSDSS currently focuses on DJI drones. Controllers and other brands are outside the current scope; future brand expansion remains a separate decision.

```mermaid
flowchart TD
    API[Python API / CLI] --> Profiles[Exact aircraft profiles]
    API --> Runtime[service_cli: explicit endpoint and model check]
    Profiles --> Runtime
    Runtime --> Normal[Identity / camera / parameters / centering]
    Normal --> Legacy[LegacyTransportAdapter]
    Legacy --> Contract[transport: common I/O contract]
    Contract --> USB[live_transport: LibUSBBackend]
    Contract --> COM[live_transport: SerialBackend]
    Profiles -. future mode integration .-> Session[device_session: offline reconnect model]
    API --> Offline[Local board documents and reference metadata]
```

## Board interaction

`board_reader` decodes the file; `board_model` indexes exact pin/net relationships and source layers; optional `board_widget.BoardWidget` renders a native Qt component. The host owns its window, event loop and future EXE packaging. The component does not import device adapters or perform hardware operations. [Widget contract](pcb-widget.md).

## What exists

- Schema 2 profiles separate OSDSS implementation status from reference declarations.
- The inventory contains 57 aircraft codes from the primary registry plus two additional Android recognition codes: 59 reference records, including alternative legacy codes. It is not 59 verified aircraft products.
- Eleven service modules separate standard and advanced gimbal calibration and device-mode management.
- `transport.py` defines `Endpoint`, `Transport` and `TransportBackend` contracts. `live_transport.py` implements optional serial/COM and LibUSB backends with explicit endpoint selection and bounded I/O.
- `service_cli.py` owns one connection per command, reads the aircraft model, applies the declared profile scope and closes the connection after the operation. Normal camera queries, indexed parameter operations and separate experimental WM162 centering have executable code. [Service guide](normal-services.md).
- `device_session.py` implements an offline identity/reconnect state model. Tests use synthetic observations and perform no device communication.
- Local document tools, translated catalog labels and CLI inspection work without hardware.

## Connection responsibilities

Transport moves bytes and reports partial writes, timeouts and disconnects. It does not interpret gimbal operations, choose a device mode or assume a USB address identifies a physical device. The normal-service implementations use `camera_service.protocol` framing and `LegacyTransportAdapter`. Each CLI command owns its selected connection; callers of the Python API must also serialize access. The complete mode-changing/reconnect session runtime remains future work.

`DeviceSession` tracks the selected profile, a corroborated device identity and physical topology. Each reconnection requires a new discovery generation. Changing USB addresses, PIDs or COM names must not change the target identity. Multiple matches, another device on the same port, missing evidence or an unexpected mode leave the session unready.

This offline model checks caller-supplied observations; it cannot authenticate hardware. A real adapter must acquire fresh identity and mode evidence. A generic USB serial or COM name alone is insufficient. If a bootloader cannot provide enough evidence, automatic continuation must stop rather than guess.

## Device modes

`device_modes` declares `read_mode`, `enter_factory` and `exit_factory` per profile. `expect_reconnect()` invalidates stale observations; it sends no command. `reconnect()` accepts fresh observations of the expected device and mode. A connection is not proof of a successful mode transition or completed service operation.

Each capability has `required_mode`: `unknown`, `normal`, `factory`, `bootloader` or `any`. Unknown means unresolved. Do not borrow the separate 40021 repair preconditions for advanced Android calibration.

Future mode-changing execution must check implementation availability, exact model/firmware support, prerequisites and completion separately. Current normal-service CLI model checks do not authenticate hardware or establish firmware compatibility. Neither `session.ready` nor a `verified` metadata value dispatches a command. On failure, report the actual known mode and outcome; do not claim successful cleanup or blindly send commands to an unverified device.

## Module boundaries

- Normal zero-point centering has a separate experimental WM162 entry point; general automatic calibration remains planned, while advanced calibration has its own experimental relay engine. Standard and advanced gimbal calibration are separate. Position changes are procedure stages, not additional verified capabilities.
- Advanced progress is delivered through engine callbacks. Cancellation stops monitoring; no device-side abort command is implemented.
- Gimbal errors, parameters, Vision/ToF, firmware, radio settings, board documents and battery diagnostics remain separate modules.
- Batteries require battery/controller identity and boards require explicit board/revision matching. Aircraft identity alone is insufficient.

See [profiles](device-profiles.md), [model inventory](model-matrix.md), [advanced gimbal reference](advanced-gimbal.md) and [Türkçe bağlantı rehberi](transport-and-modes.md).

Experimental advanced calibration now uses the Android-derived engine and the existing controller relay at `127.0.0.1:40007`. CLI trial profiles are WM231, WM232, WM162 and WA140; these are not hardware support claims. Physical-position prompts are delivered as events. Cancellation stops monitoring without confirming device stop; device-side `cancel` remains planned. No OSDSS model/firmware combination is hardware-verified. [Advanced calibration guide](advanced-gimbal.md).

This local controller relay is a separate transport from PC serial/COM and LibUSB. No controller service profile is added, and the Android USB-host/permission layer is not ported. `controller_relay.open_controller_relay` uses the standard library; it does not install or forward a relay.
