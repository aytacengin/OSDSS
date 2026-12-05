# Architecture

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/architecture.ar.md)

</div>

OSDSS currently focuses on DJI drones. Controllers and other brands are outside the current scope; future brand expansion remains a separate decision.

```mermaid
flowchart TD
    API[Python API / CLI] --> Profiles[Exact aircraft profiles]
    API --> Service[Independent service modules]
    Profiles --> Service
    Service --> Modes[device_modes: observe / enter / exit]
    Service --> Session[device_session: identity and reconnect state]
    Modes --> Session
    Session --> Protocol[Future model-specific protocol adapters]
    Protocol --> Contract[transport: common I/O contract]
    Contract --> USB[Future LibUSB driver]
    Contract --> COM[Future serial / COM driver]
    API --> Offline[Local board documents and reference metadata]
```

## Board interaction

`board_reader` decodes the file; `board_model` indexes exact pin/net relationships and source layers; optional `board_widget.BoardWidget` renders a native Qt component. The host owns its window, event loop and future EXE packaging. The component does not import device adapters or perform hardware operations. [Widget contract](pcb-widget.md).

## What exists

- Schema 2 profiles separate OSDSS implementation status from reference declarations.
- The inventory contains 57 aircraft codes from the primary registry plus two additional Android recognition codes: 59 reference records, including alternative legacy codes. It is not 59 verified aircraft products.
- Eleven service modules separate standard and advanced gimbal calibration and device-mode management.
- `transport.py` defines `Endpoint`, `Transport` and `TransportBackend` contracts. Real LibUSB and serial drivers have not been ported yet.
- `device_session.py` implements an offline identity/reconnect state model. Tests use synthetic observations and perform no device communication.
- Local document tools, translated catalog labels and CLI inspection work without hardware.

## Connection responsibilities

Transport moves bytes and reports partial writes, timeouts and disconnects. It does not interpret gimbal operations, choose a device mode or assume a USB address identifies a physical device. Protocol adapters will handle framing and documented model-specific messages. A future session runtime will own one connection and serialize transactions from modules, instead of letting modules compete for an endpoint.

`DeviceSession` tracks the selected profile, a corroborated device identity and physical topology. Each reconnection requires a new discovery generation. Changing USB addresses, PIDs or COM names must not change the target identity. Multiple matches, another device on the same port, missing evidence or an unexpected mode leave the session unready.

This offline model checks caller-supplied observations; it cannot authenticate hardware. A real adapter must acquire fresh identity and mode evidence. A generic USB serial or COM name alone is insufficient. If a bootloader cannot provide enough evidence, automatic continuation must stop rather than guess.

## Device modes

`device_modes` declares `read_mode`, `enter_factory` and `exit_factory` per profile. `expect_reconnect()` invalidates stale observations; it sends no command. `reconnect()` accepts fresh observations of the expected device and mode. A connection is not proof of a successful mode transition or completed service operation.

Each capability has `required_mode`: `unknown`, `normal`, `factory`, `bootloader` or `any`. Unknown means unresolved. Do not borrow the separate 40021 repair preconditions for advanced Android calibration.

Future execution must check implementation availability, exact model/firmware support, prerequisites and completion separately. Neither `session.ready` nor a `verified` metadata value dispatches a command. On failure, report the actual known mode and outcome; do not claim successful cleanup or blindly send commands to an unverified device.

## Module boundaries

- Standard and advanced gimbal calibration are separate. Position changes are procedure stages, not additional verified capabilities.
- Advanced progress observation and cancellation are proposed API boundaries; device-side abort is not established by a STOP button.
- Gimbal errors, parameters, Vision/ToF, firmware, radio settings, board documents and battery diagnostics remain separate modules.
- Batteries require battery/controller identity and boards require explicit board/revision matching. Aircraft identity alone is insufficient.

See [profiles](device-profiles.md), [model inventory](model-matrix.md), [advanced gimbal reference](advanced-gimbal.md) and [Türkçe bağlantı rehberi](transport-and-modes.md).
