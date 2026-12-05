"""Resolve an optional native PyUSB backend without discovering devices.

Use PyUSB's normal system-backend order first, then libusb-package's public
backend API. No driver installation or device/interface operation happens here.
"""

from importlib import import_module


class USBBackendUnavailable(RuntimeError):
    """Neither a system nor the packaged native USB backend can be loaded."""


def get_usb_backend():
    """Return a native backend, without enumerating or opening USB devices.

    The transport extra supplies libusb-package's native library on supported
    platforms. OS device drivers and permissions remain separate requirements.
    Explicitly supplied backends bypass this resolver in LibUSBBackend.
    """
    last_error = None
    for name in ("usb.backend.libusb1", "usb.backend.openusb", "usb.backend.libusb0"):
        try:
            backend = import_module(name).get_backend()
        except (ImportError, OSError) as exc:
            last_error = exc
            continue
        if backend is not None:
            return backend

    try:
        backend = import_module("libusb_package").get_libusb1_backend()
    except (ImportError, OSError) as exc:
        last_error = exc
    else:
        if backend is not None:
            return backend

    raise USBBackendUnavailable(
        "No native USB backend could be loaded. Install OSDSS with the "
        "[transport] extra, which includes libusb-package, or provide a "
        "compatible system libusb library. If the package has no library for "
        "this platform, a compatible native build is required. "
        "OS USB device drivers and access permissions are separate requirements."
    ) from last_error
