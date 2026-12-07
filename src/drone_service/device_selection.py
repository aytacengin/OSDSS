"""Manual COM/USB inventory and identification of one explicitly chosen endpoint.

Inventory reads standard OS/USB descriptors only. DJI identity commands run only
when the caller invokes detect_selected_device after an explicit Connect action.
There is no enumeration-order preference and no fallback to a different device.
"""
from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace

from .live_transport import LibUSBBackend, SerialBackend, SelectionError
from .transport import Endpoint


@dataclass(frozen=True)
class EndpointChoice:
    endpoint: Endpoint | None
    label: str
    vendor_id: int | None = None
    product_id: int | None = None
    can_connect: bool = True
    reason: str = ""


class AllUSBBackend(LibUSBBackend):
    """Normal LibUSB transport, enumerating all vendors for explicit selection."""

    def _candidates(self):
        self._load()
        arguments = {"find_all": True}
        if self._backend is not None:
            arguments["backend"] = self._backend
        devices = list(self._core.find(**arguments) or ())
        candidates = []
        for device in devices:
            try:
                candidates.extend(self._describe([device]))
            except Exception:
                # An inaccessible USB device stays visible in the inventory,
                # but has no selectable bulk endpoint. Never guess one.
                continue
        return candidates, devices


def discover_device_endpoints(*, port_enumerator=None, usb_backend=None):
    """List every COM and USB candidate; send no DJI service/identity query."""
    if port_enumerator is None:
        from serial.tools.list_ports import comports
        port_enumerator = comports
    choices = []
    try:
        ports = tuple(port_enumerator())
    except Exception:
        ports = ()
        choices.append(EndpointChoice(None, "COM", can_connect=False, reason="serial_unavailable"))
    serial = SerialBackend(port_enumerator=lambda: ports)
    for endpoint, port in zip(serial.discover(), ports):
        description = str(getattr(port, "description", "") or "")
        choices.append(EndpointChoice(endpoint, f"{endpoint.locator} / {description}".rstrip(" /"),
                                      getattr(port, "vid", None), getattr(port, "pid", None)))
    usb_backend = usb_backend or AllUSBBackend()
    try:
        candidates, devices = usb_backend._candidates()
    except Exception:
        choices.append(EndpointChoice(None, "USB / LibUSB", can_connect=False, reason="usb_unavailable"))
        return tuple(choices)
    try:
        for device in devices:
            vendor, product = int(device.idVendor), int(device.idProduct)
            name = ""
            for attribute in ("product", "manufacturer"):
                try:
                    value = getattr(device, attribute, None)
                    if isinstance(value, str) and value.strip():
                        name = " ".join(value.split())[:80]
                        break
                except Exception:
                    pass
            label = f"USB {name} ({vendor:04X}:{product:04X})" if name else f"USB {vendor:04X}:{product:04X}"
            endpoints = [row[0] for row in candidates if row[1] is device]
            if endpoints:
                for endpoint in endpoints:
                    interface = endpoint.locator.split(":")[6]
                    choices.append(EndpointChoice(endpoint, f"{label} / #{interface}", vendor, product))
            else:
                choices.append(EndpointChoice(None, label, vendor, product, False, "no_bulk_endpoint"))
    finally:
        for device in {id(item): item for item in devices}.values():
            usb_backend._util.dispose_resources(device)
    return tuple(choices)


def _validate_endpoint(endpoint):
    if not isinstance(endpoint, Endpoint) or endpoint.kind not in {"serial", "libusb"} or not endpoint.locator:
        raise SelectionError("Select an exact COM or LibUSB endpoint")


def endpoint_present(endpoint, *, serial_backend=None, usb_backend=None, raise_errors=False):
    """Recheck exact endpoint metadata, not just a recycled COM/USB address."""
    _validate_endpoint(endpoint)
    backend = ((serial_backend or SerialBackend()) if endpoint.kind == "serial"
               else (usb_backend or AllUSBBackend()))
    try:
        return sum(item == endpoint for item in backend.discover()) == 1
    except Exception:
        if raise_errors:
            raise
        return False


def _transport_serial(endpoint, backend):
    """Standard descriptor/COM metadata, distinct from an aircraft serial reply."""
    try:
        if endpoint.kind == "serial":
            enumerator = backend._enumerator
            if enumerator is None:
                from serial.tools.list_ports import comports
                enumerator = comports
            ports = [port for port in enumerator() if str(port.device) == endpoint.locator]
            value = getattr(ports[0], "serial_number", None) if len(ports) == 1 else None
        else:
            candidates, devices = backend._candidates()
            try:
                matches = [row[1] for row in candidates if row[0] == endpoint]
                value = matches[0].serial_number if len(matches) == 1 else None
            finally:
                for device in {id(item): item for item in devices}.values():
                    backend._util.dispose_resources(device)
        if isinstance(value, str) and value.strip():
            return value.strip()
    except Exception:
        pass
    return None


def detect_selected_device(endpoint, *, baudrate=115200, expected_identity=None,
                           serial_backend=None, usb_backend=None, transport_serial_reader=None,
                           **detection_options):
    """Identify only the explicitly selected endpoint; reject stale selection.

    ``expected_identity`` is a previous detection result. Known model and serial
    fields must still agree; unavailable serials are never invented. Firmware
    remains diagnostic metadata because a successful flash intentionally changes it.
    This cannot authenticate a physical aircraft whose firmware exposes no
    unique serial. The caller must clear selection after unplug or mode change.
    """
    from .device_detection import detect_device
    _validate_endpoint(endpoint)
    serial_backend = serial_backend or SerialBackend(baudrate=baudrate)
    usb_backend = usb_backend or AllUSBBackend()

    class ScopedBackend:
        def __init__(self, backend):
            self.backend = backend
            self.baudrate = baudrate

        def discover(self):
            return tuple(item for item in self.backend.discover() if item == endpoint)

        def open(self, selected, **kwargs):
            if selected != endpoint or self.discover() != (endpoint,):
                raise SelectionError("Selected endpoint disappeared or changed")
            return self.backend.open(selected, **kwargs)

    # The endpoint was explicitly selected by the user. Synthetic enumeration
    # metadata scopes the existing detector; it is not evidence of DJI identity.
    ports = ([SimpleNamespace(device=endpoint.locator, vid=0x2CA3, hwid="",
                              description="Selected endpoint")]
             if endpoint.kind == "serial" else [])
    result = detect_device(port_enumerator=lambda: ports,
                           serial_backend=ScopedBackend(serial_backend),
                           usb_backend=ScopedBackend(usb_backend), **detection_options)
    if result.get("status") != "detected":
        return result
    if not endpoint_present(endpoint, serial_backend=serial_backend, usb_backend=usb_backend):
        return {"status": "waiting", "errors": ["selected_endpoint_changed"]}
    backend = serial_backend if endpoint.kind == "serial" else usb_backend
    serial_number = (transport_serial_reader(endpoint) if transport_serial_reader
                     else _transport_serial(endpoint, backend))
    if isinstance(serial_number, str) and serial_number:
        result["transport_serial_number"] = serial_number
        result["transport_serial_source"] = "serial_port_metadata" if endpoint.kind == "serial" else "usb_descriptor"
    if expected_identity is not None:
        for key in ("model_code", "serial_number", "transport_serial_number"):
            expected = expected_identity.get(key)
            if expected is not None and result.get(key) != expected:
                return {"status": "identity_changed", "errors": [f"selected_{key}_changed"],
                        "endpoint": endpoint}
    return result
