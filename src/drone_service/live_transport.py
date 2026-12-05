"""Normal serial/USB I/O adapted from DJI Service Tool's baglanti.py.

Devices are selected explicitly. No service-mode, firmware, authentication or
repair commands are sent by this module. Optional drivers are loaded on use.
USB location and serial-port metadata are selectors, not authenticated identity.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable, Iterable

from .transport import Endpoint
from .transport_backends import get_usb_backend


class SelectionError(ConnectionError):
    """The selected physical endpoint is missing, ambiguous or changed."""


def _timeout(value: float) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Timeout must be a positive finite number of seconds")
    return value


def _size(value: int) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("Read size must be a nonnegative integer")
    return value


def select_endpoint(endpoints: Iterable[Endpoint], locator: str) -> Endpoint:
    """Require exactly one match for a locator chosen by the caller."""
    matches = [item for item in endpoints if item.locator == locator]
    if len(matches) != 1:
        raise SelectionError("Select exactly one current endpoint locator")
    return matches[0]


class _ContextTransport:
    def __enter__(self):
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc, traceback):
        if exc_type is None:
            self.close()
        else:
            try:
                self.close()
            except Exception:
                pass  # Preserve the original operation failure.

    def _ensure_open(self):
        if self._closed or self._failed:
            raise ConnectionError("Connection is closed or failed; open a freshly selected endpoint")


class SerialBackend:
    """Explicit COM/tty discovery and opening using optional pyserial.

    Factory/enumerator injection is for tests or an embedding application's
    driver. Discovery does not open a serial port.
    """

    def __init__(self, baudrate: int = 115200, *, serial_factory: Callable | None = None,
                 port_enumerator: Callable | None = None):
        if type(baudrate) is not int or baudrate <= 0:
            raise ValueError("Baud rate must be a positive integer")
        self.baudrate = baudrate
        self._factory = serial_factory
        self._enumerator = port_enumerator

    def discover(self) -> tuple[Endpoint, ...]:
        enumerate_ports = self._enumerator
        if enumerate_ports is None:
            try:
                from serial.tools.list_ports import comports
            except ImportError as exc:
                raise ImportError("Serial support requires installation of .[transport]") from exc
            enumerate_ports = comports
        endpoints = []
        for port in enumerate_ports():
            locator = str(port.device)
            location = getattr(port, "location", None)
            # An unavailable physical location is reported honestly; the port
            # name alone must not be used as reconnect identity evidence.
            topology = f"serial-location:{location}" if location else f"serial-port:{locator}"
            endpoints.append(Endpoint("serial", locator, topology))
        return tuple(endpoints)

    def open(self, endpoint: Endpoint, *, timeout: float = 0.5) -> SerialConnection:
        timeout = _timeout(timeout)
        if endpoint.kind != "serial":
            raise SelectionError("A serial endpoint is required")
        selected = select_endpoint(self.discover(), endpoint.locator)
        if selected != endpoint:
            raise SelectionError("Serial endpoint metadata changed; rediscover and select it again")
        factory = self._factory
        if factory is None:
            try:
                from serial import Serial
            except ImportError as exc:
                raise ImportError("Serial support requires installation of .[transport]") from exc
            factory = Serial
        driver = factory(port=endpoint.locator, baudrate=self.baudrate,
                         timeout=timeout, write_timeout=timeout)
        return SerialConnection(driver, endpoint)


class SerialConnection(_ContextTransport):
    """Bounded serial I/O; partial writes are returned, not treated as success."""

    def __init__(self, driver, endpoint: Endpoint):
        self.endpoint = endpoint
        self._driver = driver
        self._closed = False
        self._failed = False

    def read(self, size: int, *, timeout: float) -> bytes:
        self._ensure_open()
        size, timeout = _size(size), _timeout(timeout)
        if not size:
            return b""
        self._driver.timeout = timeout
        try:
            return bytes(self._driver.read(size))
        except OSError:
            self._failed = True
            raise

    def write(self, data: bytes, *, timeout: float) -> int:
        self._ensure_open()
        timeout = _timeout(timeout)
        data = bytes(data)
        if not data:
            return 0
        self._driver.write_timeout = timeout
        try:
            written = self._driver.write(data)
        except OSError:
            self._failed = True
            raise
        if type(written) is not int or not 0 <= written <= len(data):
            self._failed = True
            raise OSError("Serial driver returned an invalid write count")
        return written

    def reset_input_buffer(self, *, timeout: float = 0.5) -> None:
        self._ensure_open()
        _timeout(timeout)
        self._driver.reset_input_buffer()

    def drain_input(self, *, timeout: float = 0.5) -> None:
        self.reset_input_buffer(timeout=timeout)

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._driver.close()


def _usb_topology(device) -> str:
    ports = getattr(device, "port_numbers", None)
    bus = getattr(device, "bus", None)
    if ports:
        return f"usb-port:{bus}:" + ".".join(str(part) for part in ports)
    return f"usb-address:{bus}:{getattr(device, 'address', None)}"


class LibUSBBackend:
    """Normal PyUSB bulk I/O with exact device/configuration/interface selection.

    Uses a system backend, then libusb-package's native library if needed.
    An explicitly supplied backend or USB core keeps its own driver selection.
    It never searches the working directory for DLLs, installs drivers, detaches
    kernel drivers, selects the first device or changes USB configurations.
    """

    def __init__(self, vid: int = 0x2CA3, *, backend=None, usb_core=None, usb_util=None):
        if type(vid) is not int or not 0 <= vid <= 0xFFFF:
            raise ValueError("USB vendor ID must be an unsigned 16-bit integer")
        self.vid = vid
        self._backend = backend
        self._core = usb_core
        self._util = usb_util
        self._resolve_backend = backend is None and usb_core is None

    def _load(self):
        if self._core is None or self._util is None:
            try:
                import usb.core
                import usb.util
            except ImportError as exc:
                raise ImportError("USB support requires installation of .[transport]") from exc
            if self._core is None:
                self._core = usb.core
            if self._util is None:
                self._util = usb.util
        if self._resolve_backend and self._backend is None:
            self._backend = get_usb_backend()

    def _candidates(self):
        self._load()
        arguments = {"find_all": True, "idVendor": self.vid}
        if self._backend is not None:
            arguments["backend"] = self._backend
        found = self._core.find(**arguments)
        devices = list(() if found is None else found)
        try:
            return self._describe(devices), devices
        except Exception:
            for device in {id(item): item for item in devices}.values():
                self._util.dispose_resources(device)
            raise

    def _describe(self, devices):
        candidates = []
        for device in devices:
            bus, address = getattr(device, "bus", None), getattr(device, "address", None)
            # There is no defensible explicit selector if a backend supplies
            # neither location nor address. Never guess by enumeration order.
            if bus is None or address is None:
                continue
            for configuration in device:
                for interface in configuration:
                    if int(getattr(interface, "bAlternateSetting", 0)) != 0:
                        continue
                    endpoints = list(interface)
                    outgoing = [ep for ep in endpoints if int(ep.bmAttributes) & 3 == 2
                                and not int(ep.bEndpointAddress) & 0x80]
                    incoming = [ep for ep in endpoints if int(ep.bmAttributes) & 3 == 2
                                and int(ep.bEndpointAddress) & 0x80]
                    if len(outgoing) != 1 or len(incoming) != 1:
                        continue
                    configuration_value = int(configuration.bConfigurationValue)
                    interface_number = int(interface.bInterfaceNumber)
                    out_address = int(outgoing[0].bEndpointAddress)
                    in_address = int(incoming[0].bEndpointAddress)
                    locator = (f"usb:{int(device.idVendor):04x}:{int(device.idProduct):04x}:"
                               f"{bus}:{address}:{configuration_value}:{interface_number}:"
                               f"{out_address:02x}:{in_address:02x}")
                    endpoint = Endpoint("libusb", locator, _usb_topology(device))
                    candidates.append((endpoint, device, configuration_value,
                                       interface_number, out_address, in_address,
                                       int(getattr(incoming[0], "wMaxPacketSize", 512))))
        return candidates

    def discover(self) -> tuple[Endpoint, ...]:
        candidates, devices = self._candidates()
        try:
            return tuple(row[0] for row in candidates)
        finally:
            for device in {id(item): item for item in devices}.values():
                self._util.dispose_resources(device)

    def open(self, endpoint: Endpoint, *, timeout: float = 0.5) -> USBConnection:
        _timeout(timeout)
        if endpoint.kind != "libusb":
            raise SelectionError("A USB endpoint is required")
        candidates, devices = self._candidates()
        selected = [row for row in candidates if row[0] == endpoint]
        keep = None
        try:
            if len(selected) != 1:
                raise SelectionError("USB endpoint is missing or ambiguous; rediscover it")
            _, device, configuration, interface, ep_out, ep_in, packet_size = selected[0]
            active = device.get_active_configuration()
            if int(active.bConfigurationValue) != configuration:
                raise SelectionError("Selected USB configuration is not active")
            self._util.claim_interface(device, interface)
            connection = USBConnection(device, self._util, self._core, endpoint,
                                       interface, ep_out, ep_in, packet_size)
            keep = device
            return connection
        finally:
            for device in {id(item): item for item in devices}.values():
                if device is not keep:
                    self._util.dispose_resources(device)


class USBConnection(_ContextTransport):
    """One claimed normal bulk interface, with a serial-style receive buffer."""

    def __init__(self, device, util, core, endpoint, interface, ep_out, ep_in, packet_size):
        self.endpoint = endpoint
        self._device, self._util, self._core = device, util, core
        self._interface, self._ep_out, self._ep_in = interface, ep_out, ep_in
        self._packet_size = max(1, packet_size)
        self._buffer = bytearray()
        self._closed = False
        self._failed = False

    def _is_timeout(self, error):
        timeout_type = getattr(self._core, "USBTimeoutError", None)
        return timeout_type is not None and isinstance(error, timeout_type)

    def read(self, size: int, *, timeout: float) -> bytes:
        self._ensure_open()
        size, timeout = _size(size), _timeout(timeout)
        deadline = time.monotonic() + timeout
        while len(self._buffer) < size:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                chunk = self._device.read(self._ep_in, self._packet_size,
                                          timeout=max(1, math.ceil(remaining * 1000)))
            except Exception as exc:
                if self._is_timeout(exc):
                    break
                self._failed = True
                self._buffer.clear()
                raise
            if not len(chunk):
                break
            self._buffer.extend(bytes(chunk))
        data = bytes(self._buffer[:size])
        del self._buffer[:size]
        return data

    def write(self, data: bytes, *, timeout: float) -> int:
        self._ensure_open()
        timeout, data = _timeout(timeout), bytes(data)
        if not data:
            return 0
        try:
            written = self._device.write(self._ep_out, data,
                                         timeout=max(1, math.ceil(timeout * 1000)))
        except Exception as exc:
            if self._is_timeout(exc):
                self._failed = True
                raise TimeoutError("USB write timed out; completion is unknown") from exc
            self._failed = True
            raise
        if not isinstance(written, int) or not 0 <= written <= len(data):
            self._failed = True
            raise OSError("USB driver returned an invalid write count")
        return written

    def reset_input_buffer(self, *, timeout: float = 0.5) -> None:
        self.drain_input(timeout=timeout)

    def drain_input(self, *, timeout: float = 0.5, max_bytes: int = 65536) -> None:
        """Discard queued data until a short quiet interval, or fail boundedly.

        A busy stream cannot be mistaken for a fresh transaction boundary.
        Nothing is written to the device by this operation.
        """
        self._ensure_open()
        timeout = _timeout(timeout)
        if type(max_bytes) is not int or max_bytes <= 0:
            raise ValueError("Input drain byte limit must be positive")
        self._buffer.clear()
        deadline = time.monotonic() + timeout
        consumed = 0
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                chunk = self._device.read(self._ep_in, self._packet_size,
                                          timeout=max(1, math.ceil(min(0.02, remaining) * 1000)))
            except Exception as exc:
                if self._is_timeout(exc):
                    return
                self._failed = True
                raise
            consumed += len(chunk)
            if consumed >= max_bytes:
                raise TimeoutError("USB input stayed busy; no fresh transaction boundary")
        raise TimeoutError("USB input did not become quiet before the drain deadline")

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._buffer.clear()
            try:
                self._util.release_interface(self._device, self._interface)
            finally:
                self._util.dispose_resources(self._device)


class LegacyTransportAdapter:
    """Bounded read(size)/write(bytes) compatibility for extracted service code.

    Does not acquire or own a connection. Use the underlying connection's context
    manager to close it. The timeout applies to each driver call.
    """

    def __init__(self, transport, *, timeout: float = 0.5):
        self.transport = transport
        self.timeout = _timeout(timeout)

    def read(self, size: int = 1) -> bytes:
        return self.transport.read(size, timeout=self.timeout)

    def write(self, data: bytes) -> int:
        return self.transport.write(data, timeout=self.timeout)

    def reset_input_buffer(self) -> None:
        reset = getattr(self.transport, "reset_input_buffer", None)
        if reset is None:
            raise NotImplementedError("The connection cannot establish a fresh input boundary")
        reset(timeout=self.timeout)

    def drain_input(self) -> None:
        drain = getattr(self.transport, "drain_input", None)
        if drain is None:
            self.reset_input_buffer()
        else:
            drain(timeout=self.timeout)
