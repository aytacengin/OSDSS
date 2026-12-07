"""Read-only DJI detection using the reference desktop transport preference.

Only DJI-labelled serial ports and vendor 2CA3 USB bulk endpoints are queried.
The model comes from a device reply, never from a USB product ID. Service writes
retain their separate identity check. No factory mode, update or calibration is
started here. A caller must pause detection during every active device operation.
"""
from __future__ import annotations

from .identity import detect_aircraft_identity, read_aircraft_serial
from .camera_service.transport import validate_timeout
from .live_transport import LegacyTransportAdapter, LibUSBBackend, SerialBackend
from .profiles import list_profiles
from .firmware_identity import read_firmware_identity, unavailable_firmware, endpoint_usb_pid


def detect_device(*, port_enumerator=None, usb_backend=None, serial_backend=None,
                  query=detect_aircraft_identity, firmware_query=read_firmware_identity, serial_query=read_aircraft_serial, timeout=1.2):
    timeout = validate_timeout(timeout)
    if port_enumerator is None:
        from serial.tools.list_ports import comports
        port_enumerator = comports
    errors = []
    try:
        ports = list(port_enumerator())
    except Exception as error:
        ports = []
        errors.append(str(error))
    marked, explicit = set(), set()
    for port in ports:
        description = str(getattr(port, 'description', '')).upper()
        hardware = str(getattr(port, 'hwid', '')).upper()
        dji_vid = getattr(port, 'vid', None) == 0x2CA3 or '2CA3' in hardware
        if dji_vid or 'DJI' in description:
            marked.add(str(port.device))
        if 'DJI' in description or (dji_vid and 'DEVICE USB VIRTUAL COM' in description):
            explicit.add(str(port.device))
    serial_backend = serial_backend or SerialBackend(port_enumerator=lambda: ports)
    usb_backend = usb_backend or LibUSBBackend()
    try:
        serial = [item for item in serial_backend.discover() if item.locator in marked]
    except Exception as error:
        serial = []
        errors.append(str(error))
    try:
        usb = list(usb_backend.discover())
    except Exception as error:
        usb = []
        errors.append(str(error))
    if len({item.topology for item in usb}) > 1 or len(serial) > 1:
        return {'status': 'multiple', 'errors': errors}
    force_usb = any(item.locator.split(':')[2].lower() in {'0020', '1021', '1023'} for item in usb)
    preferred_serial = [item for item in serial if item.locator in explicit]
    candidates = ([(usb_backend, item) for item in usb] if force_usb else
                  [(serial_backend, item) for item in preferred_serial] if preferred_serial else
                  [(usb_backend, item) for item in usb] if usb else
                  [(serial_backend, item) for item in serial])
    known = {code: profile for profile in list_profiles() if profile.device_kind == 'aircraft'
             for code in (profile.model_code, *profile.reported_codes)}
    for backend, endpoint in candidates[:8]:
        try:
            with backend.open(endpoint, timeout=min(timeout, .5)) as connection:
                transport = LegacyTransportAdapter(connection, timeout=min(timeout, .5))
                identity = query(transport, timeout=timeout)
                try:
                    firmware = firmware_query(
                        LegacyTransportAdapter(connection, timeout=min(timeout, .1)),
                        expected_model=identity.model_code, usb_pid=endpoint_usb_pid(endpoint),
                        timeout=min(5.0, timeout * 4))
                except Exception as error:
                    firmware = unavailable_firmware(error=error)
                try:
                    serial_number = serial_query(LegacyTransportAdapter(connection, timeout=min(timeout, .08)),
                                                 timeout=min(3.0, timeout * 2.5))
                except Exception as error:
                    errors.append(str(error))
                    serial_number = None
            profile = known.get(identity.model_code)
            return {'status': 'detected' if profile else 'unknown', 'model_code': identity.model_code,
                    'profile_id': profile.id if profile else None, 'endpoint': endpoint,
                    **({'serial_number': serial_number} if serial_number else {}),
                    'baudrate': getattr(backend, 'baudrate', 115200), 'errors': errors, **firmware}
        except Exception as error:
            errors.append(str(error))
    return {'status': 'waiting', 'errors': errors}
