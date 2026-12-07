"""Read-only binding of a Nexus attachment to one Windows service endpoint.

Nexus 1.1.3 AttachmentView exposes the usbip-win2 import ``port`` (api.rs
467-468, windows.rs 81-115), not a Windows device instance. usbip-win2 0.9.8.0
passes that same port to UdecxUsbDevicePlugIn (vhci_ioctl.cpp 196-202).
We require its USBIP controller ancestry and root-hub port in Windows PnP.
VID/PID, a model reply, or the appearance of one new USB device is insufficient.
No discovery failure falls back to a local device. No driver is changed here.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
import re
from types import SimpleNamespace

from .live_transport import LibUSBBackend, SerialBackend, SelectionError
from .transport import Endpoint


@dataclass(frozen=True)
class PnpNode:
    instance_id: str
    parent: str = ""
    service: str = ""
    location_paths: tuple[str, ...] = ()
    hardware_ids: tuple[str, ...] = ()
    port_name: str = ""
    address: int | None = None
    location_info: str = ""


@dataclass(frozen=True)
class UsbObservation:
    endpoint: Endpoint
    serial_number: str | None


@dataclass(frozen=True)
class BindingResult:
    status: str
    endpoint: Endpoint | None = None
    reason: str = ""
    instance_id: str | None = None
    baudrate: int = 115200
    server: str = ""
    device: str = ""
    port: int | None = None

    @property
    def identity(self):
        return (self.server, self.device, self.port, self.instance_id, self.endpoint)


_PHYSICAL_USB = re.compile(r"USB\\VID_([0-9A-F]{4})&PID_([0-9A-F]{4})\\([^\\]+)", re.I)
def read_windows_pnp_snapshot() -> tuple[PnpNode, ...]:
    """Read present PnP ancestry through CfgMgr32; no PowerShell/CIM or admin."""
    if os.name != "nt":
        raise OSError("Windows PnP binding is unavailable on this platform")
    import ctypes
    from ctypes import wintypes
    import uuid
    import winreg

    class PropertyKey(ctypes.Structure):
        _fields_ = [("fmtid", ctypes.c_ubyte * 16), ("pid", wintypes.DWORD)]

    cm = ctypes.WinDLL("cfgmgr32", use_last_error=True)
    pointer = ctypes.POINTER
    cm.CM_Get_Device_ID_List_SizeW.argtypes = [pointer(wintypes.ULONG), wintypes.LPCWSTR, wintypes.ULONG]
    cm.CM_Get_Device_ID_List_SizeW.restype = wintypes.ULONG
    cm.CM_Get_Device_ID_ListW.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.ULONG, wintypes.ULONG]
    cm.CM_Get_Device_ID_ListW.restype = wintypes.ULONG
    cm.CM_Locate_DevNodeW.argtypes = [pointer(wintypes.ULONG), wintypes.LPWSTR, wintypes.ULONG]
    cm.CM_Locate_DevNodeW.restype = wintypes.ULONG
    cm.CM_Get_DevNode_PropertyW.argtypes = [wintypes.ULONG, pointer(PropertyKey), pointer(wintypes.ULONG),
                                          ctypes.c_void_p, pointer(wintypes.ULONG), wintypes.ULONG]
    cm.CM_Get_DevNode_PropertyW.restype = wintypes.ULONG
    # Public Windows SDK devpkey.h: Service=6, HardwareIds=3, LocationPaths=37.
    device_guid = uuid.UUID("a45c254e-df1c-4efd-8020-67d146a850e0").bytes_le
    parent_guid = uuid.UUID("4340a6c5-93fa-4706-972c-7b648008a5a7").bytes_le

    def property_values(devinst, pid, *, parent=False):
        key = PropertyKey((ctypes.c_ubyte * 16).from_buffer_copy(parent_guid if parent else device_guid), pid)
        size, kind = wintypes.ULONG(), wintypes.ULONG()
        code = cm.CM_Get_DevNode_PropertyW(devinst, ctypes.byref(key), ctypes.byref(kind), None,
                                         ctypes.byref(size), 0)
        if code not in (0, 26) or not 0 < size.value <= 65536:
            return ()
        buf = ctypes.create_string_buffer(size.value)
        if cm.CM_Get_DevNode_PropertyW(devinst, ctypes.byref(key), ctypes.byref(kind), buf,
                                      ctypes.byref(size), 0) or kind.value not in (18, 0x2012):
            return ()
        return tuple(value for value in bytes(buf[:size.value]).decode("utf-16-le").split("\0") if value)

    def address_value(devinst):
        key = PropertyKey((ctypes.c_ubyte * 16).from_buffer_copy(device_guid), 30)
        size, kind, value = wintypes.ULONG(4), wintypes.ULONG(), wintypes.ULONG()
        code = cm.CM_Get_DevNode_PropertyW(devinst, ctypes.byref(key), ctypes.byref(kind),
                                         ctypes.byref(value), ctypes.byref(size), 0)
        return value.value if code == 0 and size.value == 4 and kind.value == 7 else None

    present = 0x100  # CM_GETIDLIST_FILTER_PRESENT, not the service filter that creates nodes.
    for _ in range(3):
        size = wintypes.ULONG()
        if cm.CM_Get_Device_ID_List_SizeW(ctypes.byref(size), None, present) or not 0 < size.value <= 1048576:
            raise OSError("Windows PnP device list is unavailable")
        buf = ctypes.create_unicode_buffer(size.value)
        code = cm.CM_Get_Device_ID_ListW(None, buf, size.value, present)
        if code == 0:
            break
        if code != 26:
            raise OSError("Windows PnP device list failed")
    else:
        raise OSError("Windows PnP device list changed repeatedly")
    identifiers = [value for value in buf[:].split("\0")
                   if value.upper().startswith(("USB\\", "ROOT\\USBIP_WIN2\\", "ROOT\\USB\\"))]
    if len(identifiers) > 4096:
        raise OSError("Windows PnP device list exceeds limit")
    rows = []
    for instance_id in identifiers:
        devinst = wintypes.ULONG()
        if cm.CM_Locate_DevNodeW(ctypes.byref(devinst), instance_id, 0):
            continue  # Disappeared after the present-only enumeration.
        parent = property_values(devinst, 8, parent=True)
        service = property_values(devinst, 6)
        port_name = ""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                    "SYSTEM\\CurrentControlSet\\Enum\\" + instance_id + "\\Device Parameters") as key:
                value, _ = winreg.QueryValueEx(key, "PortName")
                if isinstance(value, str) and re.fullmatch(r"COM[0-9]+", value, re.I):
                    port_name = value
        except OSError:
            pass
        location = property_values(devinst, 15)
        rows.append(PnpNode(instance_id, parent[0] if parent else "", service[0] if service else "",
                            property_values(devinst, 37), property_values(devinst, 3), port_name,
                            address_value(devinst), location[0] if location else ""))
    return tuple(rows)


def _ancestors(node, by_id):
    seen = {node.instance_id.upper()}
    for _ in range(20):
        parent = by_id.get(node.parent.upper())
        if parent is None or parent.instance_id.upper() in seen:
            return
        yield parent
        seen.add(parent.instance_id.upper())
        node = parent


def _root_port(node):
    ports = set()
    for value in node.location_paths:
        # Only a direct root-hub child is accepted; no guessed nested-hub map.
        match = re.search(r"#USBROOT\(\d+\)#USB\((\d+)\)$", value, re.I)
        if match:
            ports.add(int(match.group(1)))
    if len(ports) == 1:
        port = next(iter(ports))
        return port if node.address is None or node.address == port else None
    # Observed with the real WinUSB synthetic device in Windows Sandbox:
    # usbip port 1 -> direct root-hub child, Address=1, LocationInfo port 1,
    # LocationPaths absent. Require both independent PnP properties to agree.
    if not node.location_paths and type(node.address) is int:
        match = re.fullmatch(r"Port_#(\d+)\.Hub_#\d+", node.location_info)
        if match and int(match.group(1)) == node.address:
            return node.address
    return None


def _usb_observations(backend):
    """Read standard USB serial descriptors; never send a DJI service command."""
    candidates, devices = backend._candidates()
    try:
        serials = {}
        for endpoint, device, *_ in candidates:
            if id(device) not in serials:
                try:
                    serials[id(device)] = device.serial_number
                except Exception:
                    serials[id(device)] = None
            yield UsbObservation(endpoint, serials[id(device)])
    finally:
        for device in {id(item): item for item in devices}.values():
            backend._util.dispose_resources(device)


def resolve_imported_endpoint(attachment, *, snapshot_reader=None,
                              serial_backend=None, usb_backend=None,
                              usb_inventory_reader=None):
    """Return a verified endpoint or a non-resolved result, never a fallback.

    LibUSB currently requires an unambiguous USB serial descriptor in addition
    to PnP ancestry/port. Serial-less or unreadable devices stay waiting.
    The caller must also keep the Nexus server/device/port and session current.
    """
    def result(status, reason="", endpoint=None, node=None):
        return BindingResult(status, endpoint, reason,
                             node.instance_id.upper() if node else None,
                             getattr(serial_backend, "baudrate", 115200),
                             attachment.get("server", ""), attachment.get("device", ""),
                             attachment.get("port"))

    if (not isinstance(attachment, dict) or attachment.get("state") != "attached"
            or not isinstance(attachment.get("server"), str) or not attachment["server"]
            or not isinstance(attachment.get("device"), str) or not attachment["device"]
            or type(attachment.get("port")) is not int or not 1 <= attachment["port"] <= 255
            or attachment.get("vendor_id") != 0x2CA3
            or type(attachment.get("product_id")) is not int
            or not 0 <= attachment["product_id"] <= 0xFFFF):
        # Do not trust incomplete connecting/retrying API rows.
        return BindingResult("waiting", reason="attachment_not_ready")
    try:
        nodes = tuple((snapshot_reader or read_windows_pnp_snapshot)())
        by_id = {node.instance_id.upper(): node for node in nodes}
        if len(by_id) != len(nodes):
            return result("ambiguous", "duplicate_pnp_instance")
        controllers = [node for node in nodes if node.service.lower() == "usbip2_ude"
                       and any(value.upper() == r"ROOT\USBIP_WIN2\UDE" for value in node.hardware_ids)]
        if len(controllers) != 1:
            return result("unavailable", "import_controller_not_unique")
        controller_id = controllers[0].instance_id.upper()
        matches = []
        for node in nodes:
            physical = _PHYSICAL_USB.fullmatch(node.instance_id)
            if not physical or tuple(int(value, 16) for value in physical.groups()[:2]) != (
                    attachment["vendor_id"], attachment["product_id"]):
                continue
            ancestry = list(_ancestors(node, by_id))
            if (len(ancestry) >= 2 and ancestry[0].instance_id.upper().startswith("USB\\ROOT_HUB")
                    and ancestry[1].instance_id.upper() == controller_id
                    and _root_port(node) == attachment["port"]):
                matches.append(node)
        if len(matches) != 1:
            return result("ambiguous" if matches else "waiting", "imported_pnp_not_unique")
        selected = matches[0]
        serial_backend = serial_backend or SerialBackend()
        port_names = {node.port_name.upper() for node in nodes if node.port_name
                      and (node == selected or any(parent == selected for parent in _ancestors(node, by_id)))}
        serial = [endpoint for endpoint in serial_backend.discover() if endpoint.locator.upper() in port_names]
        if attachment["product_id"] not in {0x0020, 0x1021, 0x1023} and serial:
            if len(serial) == 1:
                return result("resolved", endpoint=serial[0], node=selected)
            return result("ambiguous", "imported_serial_not_unique")
        physical = _PHYSICAL_USB.fullmatch(selected.instance_id)
        serial_number = physical.group(3)
        if "&" in serial_number or not serial_number.strip():
            return result("waiting", "usb_serial_unavailable")
        usb_backend = usb_backend or LibUSBBackend()
        observations = tuple(usb_inventory_reader() if usb_inventory_reader else _usb_observations(usb_backend))
        usb = []
        for observation in observations:
            parts = observation.endpoint.locator.split(":")
            if (observation.endpoint.kind == "libusb" and len(parts) == 9
                    and parts[1:3] == [f'{attachment["vendor_id"]:04x}', f'{attachment["product_id"]:04x}']):
                # An unreadable same-product device could be the imported one;
                # do not mistake a readable local duplicate for it.
                if not isinstance(observation.serial_number, str) or not observation.serial_number:
                    return result("waiting", "usb_serial_unavailable")
                if observation.serial_number.upper() == serial_number.upper():
                    usb.append(observation.endpoint)
        if len(usb) == 1:
            return result("resolved", endpoint=usb[0], node=selected)
        return result("ambiguous" if usb else "waiting", "imported_usb_endpoint_not_unique")
    except Exception:
        return result("unavailable", "binding_observation_failed")


def detect_imported_device(attachment, *, expected_binding=None, resolver=None,
                           serial_backend=None, usb_backend=None, **detection_options):
    """Use the normal read-only detector, scoped to one rechecked endpoint."""
    from .device_detection import detect_device
    serial_backend = serial_backend or SerialBackend()
    usb_backend = usb_backend or LibUSBBackend()
    resolve = resolver or (lambda row: resolve_imported_endpoint(
        row, serial_backend=serial_backend, usb_backend=usb_backend))
    binding = resolve(attachment)
    def waiting(reason):
        return {"status": "waiting", "errors": [reason], "bridge_binding": binding}
    if binding.status != "resolved" or binding.endpoint is None:
        return waiting(binding.reason)
    if expected_binding is not None and expected_binding.identity != binding.identity:
        return waiting("bridge_binding_changed")

    class ScopedBackend:
        def __init__(self, backend):
            self.backend = backend
            self.baudrate = binding.baudrate

        def discover(self):
            return tuple(endpoint for endpoint in self.backend.discover() if endpoint == binding.endpoint)

        def open(self, endpoint, **kwargs):
            current = resolve(attachment)
            if endpoint != binding.endpoint or current.status != "resolved" or current.identity != binding.identity:
                raise SelectionError("bridge_binding_changed")
            return self.backend.open(endpoint, **kwargs)

    ports = ([SimpleNamespace(device=binding.endpoint.locator, vid=0x2CA3,
                              description="DJI imported USB", hwid="")]
             if binding.endpoint.kind == "serial" else [])
    observed = detect_device(port_enumerator=lambda: ports,
                             serial_backend=ScopedBackend(serial_backend),
                             usb_backend=ScopedBackend(usb_backend), **detection_options)
    current = resolve(attachment)
    if current.status != "resolved" or current.identity != binding.identity:
        return waiting("bridge_binding_changed")
    observed["bridge_binding"] = binding
    return observed
