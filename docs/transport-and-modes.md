# Connections, sessions and factory mode

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/transport-and-modes.ar.md)

</div>

LibUSB and serial/COM belong to one shared connection layer. Factory mode is a service module declared separately for each aircraft profile.

- `transport.py`: common discovery/read/write/close contracts; real drivers are not yet ported.
- Protocol adapters: planned model-specific framing and reply interpretation.
- `device_session.py`: an offline state model for identity, connection and mode observations, with synthetic tests.
- `device_modes`: per-profile mode query, factory entry and normal-mode return definitions; no hardware commands implemented.
- Service modules: future model-specific gimbal, parameter, Vision and battery operations.

The intended sequence is: select the exact profile; discover current endpoints; corroborate model, device identity and physical USB topology; check implementation, exact firmware and required mode; perform a reviewed model-specific transition if needed and invalidate old observations; rediscover and verify the same physical device in the expected mode; run the operation through the common session; report the actual result and last known mode. A connection or acknowledgement is not completion, and a normal-mode return cannot be called successful without verification.

This is an architectural contract, not working device automation. Reboot may change USB address, PID, interfaces, endpoints and COM name; another device may occupy the same port. Missing or ambiguous identity must stop automatic continuation. Real drivers and operation adapters remain to be implemented.

`required_mode` is each operation's prerequisite. `unknown` means unresolved. The separate 40021 repair workflow does not establish a factory-mode requirement for advanced calibration.
