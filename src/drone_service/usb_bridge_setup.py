"""Explicit Windows support setup behind OSDSS's own interface.

The upstream service retains its original identity. A compatible installation
is reused without changing its path, existing roles, pairing or shared devices.
Only an explicit elevated setup action may call the installers in this module.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time

from .usb_bridge import UsbBridgeClient, UsbBridgeError
from .usb_bridge_runtime import support_payload_files

SETUP_OK = 0
SETUP_FAILED = 1
SETUP_CONFLICT = 2
SETUP_PORT_BUSY = 3
SETUP_RESTART_REQUIRED = 3010
OWNER = "OSDSS USB Support"
PAYLOAD_VERSION = "1.1.3"


def nexus_port_busy():
    """The pinned Windows service always binds TCP 3241, even in client-only mode."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            probe.bind(("0.0.0.0", 3241))
        except OSError as exc:
            if exc.errno in (98, 48, 10048, 10013):
                return True
            raise
    return False


class SetupFailure(RuntimeError):
    def __init__(self, code: str, exit_code: int = SETUP_FAILED):
        self.code, self.exit_code = code, exit_code
        super().__init__(code)


def _known_folder(csidl: int) -> Path:
    from ctypes import wintypes
    buffer = ctypes.create_unicode_buffer(32768)
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.SHGetFolderPathW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.HANDLE,
                                     wintypes.DWORD, wintypes.LPWSTR]
    shell.SHGetFolderPathW.restype = ctypes.c_long
    if shell.SHGetFolderPathW(None, csidl, None, 0, buffer) != 0 or not buffer.value:
        raise SetupFailure("system_folder_unavailable")
    return Path(buffer.value)


def _plain_directory(path: Path, anchor: Path) -> None:
    """Refuse redirected installer paths, including Windows junctions."""
    path.relative_to(anchor)
    current = anchor
    for part in path.relative_to(anchor).parts:
        current /= part
        if current.exists():
            if not current.is_dir() or current.is_symlink() or getattr(current.stat(), "st_file_attributes", 0) & 0x400:
                raise SetupFailure("redirected_install_path")
        else:
            current.mkdir()


def _digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def installed_service_executable() -> Path | None:
    """The SCM registry is authoritative; ignore per-process executable overrides."""
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                            r"SYSTEM\CurrentControlSet\Services\usbnexus") as key:
            image, _ = winreg.QueryValueEx(key, "ImagePath")
    except FileNotFoundError:
        return None
    except OSError as exc:
        raise SetupFailure("service_registry_unavailable") from exc
    match = re.match(r'^\s*"([^"\r\n]+\.exe)"(?:\s|$)', image, re.I) if isinstance(image, str) else None
    if not match and isinstance(image, str):
        match = re.match(r'^\s*([^\s]+\.exe)(?:\s|$)', image, re.I)
    path = Path(os.path.expandvars(match.group(1))) if match else None
    if path is None or not path.is_absolute() or not path.is_file():
        raise SetupFailure("existing_service_conflict", SETUP_CONFLICT)
    return path.resolve()


def _compatible_version(value: str) -> bool:
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+].+)?", value)
    version = tuple(map(int, match.groups())) if match else ()
    return bool(version and version >= (1, 1, 3) and version[0] == 1)


def _usbip_executable(program_files: Path) -> Path | None:
    import winreg
    key_name = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{199505b0-b93d-4521-a8c7-897818e0205a}_is1"
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_name, 0,
                            winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
            version, _ = winreg.QueryValueEx(key, "DisplayVersion")
            location, _ = winreg.QueryValueEx(key, "InstallLocation")
        numbers = tuple(int(part) for part in str(version).split("."))
        directory = Path(location) if location else program_files / "USBip"
        path = directory / "usbip.exe"
        return path if numbers >= (0, 9, 7, 6) and directory.is_absolute() and path.is_file() else None
    except (OSError, ValueError, TypeError):
        return None


def _usbip_ready(program_files: Path, *, runner=subprocess.run) -> bool:
    executable = _usbip_executable(program_files)
    if executable is None:
        return False
    try:
        result = runner([str(executable), "port"], stdin=subprocess.DEVNULL, capture_output=True,
                        text=True, encoding="utf-8", errors="replace", timeout=10, shell=False,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return False
    output = (result.stdout or "") + (result.stderr or "")
    # An installed usbip.exe alone does not prove that the VHCI driver loaded.
    return result.returncode == 0 and not re.search(r"error:|driver not loaded|VHCI device not found", output, re.I)


def client_support_ready() -> bool:
    """Read-only native driver check for the technician's preparation screen."""
    if sys.platform != "win32":
        return False
    try:
        return _usbip_ready(_known_folder(0x26))
    except SetupFailure:
        return False


def _release_process_handle(process) -> None:
    if sys.platform == "win32":
        # CPython exposes no public detach method. Close only our Windows process
        # handle; the child and its inherited output handles continue normally.
        handle = getattr(process, "_handle", None)
        if handle is not None:
            handle.Close()
            process._child_created = False


def _run_setup_process(arguments, *, timeout, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", **kwargs):
    """Bounded observation of installers, without pipe blocking or timeout kills."""
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        process = subprocess.Popen(arguments, stdout=stdout, stderr=stderr, **kwargs)
        try:
            code = process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            if sys.platform == "win32":
                _release_process_handle(process)
            else:
                # Non-Windows unit/integration fixtures still need eventual reap.
                threading.Thread(target=process.wait, daemon=True, name="osdss-setup-reap").start()
            raise
        _release_process_handle(process)
        for stream in (stdout, stderr):
            stream.seek(0, os.SEEK_END)
            stream.seek(max(0, stream.tell() - 65536))
        output, error = stdout.read(65536), stderr.read(65536)
        if text:
            output, error = output.decode(encoding, errors), error.decode(encoding, errors)
        return subprocess.CompletedProcess(arguments, code, output, error)


def _boot_started() -> float:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetTickCount64.restype = ctypes.c_ulonglong
    return time.time() - kernel.GetTickCount64() / 1000


def support_restart_required() -> bool:
    """Keep prerequisite reboot requests visible until Windows really restarts."""
    if sys.platform != "win32":
        return False
    try:
        marker = _known_folder(0x23) / "OSDSS/USB Support/restart-required.json"
        data = json.loads(marker.read_text(encoding="utf-8"))
        return abs(float(data["boot_started"]) - _boot_started()) < 120
    except (OSError, ValueError, KeyError, TypeError, SetupFailure):
        return False


class SupportSetup:
    """Testable setup coordinator; all process launches are explicit and bounded."""

    def __init__(self, program_files: Path, program_data: Path, *, runner=None,
                 client_factory=UsbBridgeClient, service_lookup=installed_service_executable,
                 clock=time.monotonic, sleep=time.sleep):
        self.program_files = program_files
        self.program_data = program_data
        self.destination = program_files / "OSDSS/USB Support" / PAYLOAD_VERSION
        self.logs = program_data / "OSDSS/USB Support"
        self.runner = runner or _run_setup_process
        self.query_runner = runner or subprocess.run
        self.client_factory = client_factory
        self.service_lookup = service_lookup
        self.clock, self.sleep = clock, sleep

    def environment(self) -> dict[str, str]:
        environment = os.environ.copy()
        # A test app may use an isolated pipe. Elevated installation must only
        # configure/check the real registered service and its machine-wide state.
        environment["USBNEXUS_SOCKET"] = r"\\.\pipe\usbnexus"
        environment["ProgramData"] = str(self.program_data)
        environment["PATH"] = str(_known_folder(0x25)) + os.pathsep + str(_known_folder(0x24))
        environment.pop("RUST_LOG", None)
        return environment

    def api_runner(self, arguments, **kwargs):
        kwargs.update(env=self.environment(), cwd=str(self.program_files))
        return self.query_runner(arguments, **kwargs)

    def client(self, executable):
        return self.client_factory(executable, timeout=5, runner=self.api_runner)

    def log(self, stage: str, **values) -> None:
        _plain_directory(self.logs, self.program_data)
        with (self.logs / "install.log").open("a", encoding="utf-8") as output:
            output.write(json.dumps({"time": time.time(), "stage": stage, **values}, ensure_ascii=True) + "\n")

    def command(self, arguments: list[str], stage: str, *, timeout=180):
        self.log(stage, state="started")
        try:
            result = self.runner(arguments, stdin=subprocess.DEVNULL, capture_output=True,
                                 text=True, encoding="utf-8", errors="replace", shell=False,
                                 timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                                 env=self.environment(), cwd=str(self.program_files))
        except subprocess.TimeoutExpired as exc:
            # Do not terminate a service-owned driver installer. The caller gets
            # a failure, never a successful-ready result from a timed-out stage.
            self.log(stage, state="timeout")
            raise SetupFailure("setup_timeout") from exc
        except OSError as exc:
            self.log(stage, state="launch_failed", error=type(exc).__name__)
            raise SetupFailure("support_process_failed") from exc
        self.log(stage, state="completed", exit_code=result.returncode,
                 stdout=(result.stdout or "")[-8192:], stderr=(result.stderr or "")[-8192:])
        return result

    def copy_payload(self, payload: dict[str, Path]) -> Path:
        parent = self.destination.parent
        _plain_directory(parent, self.program_files)
        marker = self.destination / "installation-owner.json"
        if self.destination.exists():
            _plain_directory(self.destination, self.program_files)
            try:
                owner = json.loads(marker.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise SetupFailure("existing_support_directory", SETUP_CONFLICT) from exc
            if owner != {"owner": OWNER, "version": PAYLOAD_VERSION}:
                raise SetupFailure("existing_support_directory", SETUP_CONFLICT)
        else:
            self.destination.mkdir()
            marker.write_text(json.dumps({"owner": OWNER, "version": PAYLOAD_VERSION}), encoding="utf-8")
        for name, source in payload.items():
            expected = getattr(payload, "sha256", {}).get(name)
            if not expected or _digest(source) != expected:
                raise SetupFailure("payload_changed_after_verification")
            destination = self.destination.joinpath(*name.split("/"))
            destination.relative_to(self.destination)
            _plain_directory(destination.parent, self.program_files)
            if destination.exists():
                if destination.is_symlink() or getattr(destination.stat(), "st_file_attributes", 0) & 0x400:
                    raise SetupFailure("redirected_install_path")
                if _digest(destination) == expected:
                    continue
                # Never replace a changed/running dependency from an earlier
                # installation. Updating that installation needs a separate plan.
                raise SetupFailure("installed_payload_changed", SETUP_CONFLICT)
            temporary = destination.with_name(destination.name + ".installing")
            if temporary.exists() or temporary.is_symlink():
                raise SetupFailure("existing_setup_temporary_file", SETUP_CONFLICT)
            try:
                with source.open("rb") as incoming, temporary.open("xb") as outgoing:
                    shutil.copyfileobj(incoming, outgoing, 1024 * 1024)
                if _digest(temporary) != expected:
                    raise SetupFailure("payload_copy_mismatch")
                temporary.replace(destination)
            finally:
                if temporary.exists() and not temporary.is_symlink():
                    temporary.unlink()
        self.log("payload", state="verified_copy")
        return self.destination / "usbnexus.exe"

    def record_restart(self) -> int:
        _plain_directory(self.logs, self.program_data)
        (self.logs / "restart-required.json").write_text(
            json.dumps({"boot_started": _boot_started()}), encoding="utf-8")
        self.log("setup", state="restart_required")
        return SETUP_RESTART_REQUIRED

    def status(self, client) -> dict | None:
        try:
            status = client.status()
        except UsbBridgeError:
            return None
        if not _compatible_version(str(status.get("version", ""))):
            raise SetupFailure("unsupported_existing_version", SETUP_CONFLICT)
        roles = status.get("roles")
        if not isinstance(roles, dict) or any(type(roles.get(key)) is not bool for key in ("server", "client")):
            raise SetupFailure("invalid_service_status")
        return status

    def wait_status(self, client, *, timeout=75) -> dict:
        deadline = self.clock() + timeout
        while self.clock() < deadline:
            status = self.status(client)
            if status is not None:
                return status
            self.sleep(.5)
        raise SetupFailure("service_start_timeout")

    def install(self, role: str, payload: dict[str, Path]) -> int:
        if role not in ("server", "client"):
            raise SetupFailure("invalid_role")
        self.log("setup", state="started", role=role)
        if support_restart_required():
            return SETUP_RESTART_REQUIRED
        existing = self.service_lookup()
        client = self.client(existing) if existing else None
        status = self.status(client) if client is not None else None
        if status is None and nexus_port_busy():
            raise SetupFailure("usb_port_busy", SETUP_PORT_BUSY)
        if status is not None:
            if status.get("reboot_required"):
                return self.record_restart()
            if (status["roles"][role] and not status.get("setup_issues")
                    and (role != "client" or _usbip_ready(self.program_files, runner=self.api_runner))):
                self.log("setup", state="existing_service_ready")
                return SETUP_OK
        if existing and status is None and _digest(existing) != getattr(payload, "sha256", {}).get("usbnexus.exe"):
            # Reject incompatible/unidentifiable external installs before any
            # prerequisite mutation. The exact locked CLI is known compatible
            # even when its missing CRT prevents it from starting yet.
            version = self.command([str(existing), "--lang", "en", "--version"], "existing_service_version", timeout=15)
            match = re.search(r"(?:usbnexus|USB Nexus)\s+(\S+)", version.stdout or "", re.I)
            if version.returncode != 0 or not match or not _compatible_version(match.group(1)):
                raise SetupFailure("unsupported_existing_version", SETUP_CONFLICT)
        own_executable = self.copy_payload(payload)
        # CLI imports VCRUNTIME140.dll. Install its signed Microsoft prerequisite
        # before invoking the CLI on a clean Windows installation.
        vc = self.command([str(self.destination / "vc_redist.x64.exe"), "/install", "/quiet", "/norestart",
                           "/log", str(self.logs / "vc-runtime.log")], "vc_runtime", timeout=600)
        if vc.returncode == SETUP_RESTART_REQUIRED:
            return self.record_restart()
        if vc.returncode not in (0, 1638, 0x80070666):
            raise SetupFailure("vc_runtime_failed")
        if role == "client" and not _usbip_ready(self.program_files, runner=self.api_runner):
            usbip = self.command([str(self.destination / "usbip-win2/usbip-win2-setup.exe"),
                                  "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NOCANCEL", "/SP-", "/NORESTART",
                                  "/RESTARTEXITCODE=3010", "/CLOSEAPPLICATIONS", "/COMPONENTS=main,client",
                                  "/TASKS=vcredist", "/LOG=" + str(self.logs / "usbip-install.log")],
                                 "usbip_driver", timeout=240)
            if usbip.returncode == SETUP_RESTART_REQUIRED:
                return self.record_restart()
            if usbip.returncode != 0 or not _usbip_ready(self.program_files, runner=self.api_runner):
                raise SetupFailure("usbip_driver_failed")
        executable = existing or own_executable
        version = self.command([str(executable), "--lang", "en", "--version"], "service_version", timeout=15)
        match = re.search(r"(?:usbnexus|USB Nexus)\s+(\S+)", version.stdout or "", re.I)
        if version.returncode != 0 or not match or not _compatible_version(match.group(1)):
            raise SetupFailure("unsupported_existing_version", SETUP_CONFLICT)
        if not existing:
            # Recheck immediately before creating the global upstream service.
            # Never overwrite an installation that appeared while prerequisites ran.
            if self.service_lookup() is not None:
                raise SetupFailure("service_created_concurrently", SETUP_CONFLICT)
            result = self.command([str(executable), "--lang", "en", "service", "install",
                                   "--no-client" if role == "server" else "--no-server", "--web", "off"],
                                  "service_install", timeout=180)
            registered = self.service_lookup()
            if registered is None or registered.resolve() != executable.resolve():
                raise SetupFailure("service_registration_failed")
            if result.returncode:
                self.log("service_install", state="checking_observed_service_after_error")
        client = self.client(executable)
        status = self.status(client)
        if status is None:
            # A slow first service start may outlive SCM's initial timeout.
            # Start only the registered service; do not rewrite its configuration.
            system = _known_folder(0x25) / "sc.exe"  # CSIDL_SYSTEM
            started = self.command([str(system), "start", "usbnexus"], "service_start", timeout=30)
            if started.returncode not in (0, 1056):
                self.log("service_start", state="waiting_for_api", start_code=started.returncode)
            status = self.wait_status(client)
        if status.get("reboot_required"):
            return self.record_restart()
        if not status["roles"][role] or status.get("setup_issues"):
            if role == "server" and not all((executable.parent / "drivers/x64" / name).is_file()
                                            for name in ("VBoxUSB.inf", "VBoxUSB.sys", "VBoxUSB.cat", "VBoxUSBMon.sys")):
                raise SetupFailure("existing_driver_payload_missing")
            roles = {name: status["roles"][name] or name == role for name in ("server", "client")}
            result = self.command([str(executable), "--lang", "en", "api",
                                   json.dumps({"cmd": "set_roles", **roles}, separators=(",", ":"))],
                                  "service_role", timeout=180)
            if result.returncode:
                raise SetupFailure("service_role_failed")
            try:
                response = json.loads(result.stdout)
                if response.get("reboot_required") is True:
                    return self.record_restart()
            except (ValueError, AttributeError) as exc:
                raise SetupFailure("invalid_role_response") from exc
        # Readiness must come from the running service, never installer exit alone.
        try:
            client.readiness(role)
        except UsbBridgeError as exc:
            if exc.code == "restart_required":
                return self.record_restart()
            raise SetupFailure("service_not_ready") from exc
        self.log("setup", state="ready", role=role, reused_existing=existing is not None)
        return SETUP_OK


def run_support_install(role: str) -> int:
    """Main EXE's elevated bootstrap entry; no Qt or third-party desktop UI."""
    if sys.platform != "win32" or role not in ("server", "client") or ctypes.sizeof(ctypes.c_void_p) != 8:
        return SETUP_FAILED
    from ctypes import wintypes
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.IsUserAnAdmin.restype = wintypes.BOOL
    if not shell.IsUserAnAdmin():
        return SETUP_FAILED
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL
    kernel.SetErrorMode.argtypes = [wintypes.UINT]
    kernel.SetErrorMode.restype = wintypes.UINT
    handle = kernel.CreateMutexW(None, False, "Global\\OSDSS.USB.Support.Setup")
    if not handle:
        return SETUP_FAILED
    if ctypes.get_last_error() == 183:
        kernel.CloseHandle(handle)
        return SETUP_FAILED
    previous_error_mode = kernel.SetErrorMode(0x0001 | 0x0002 | 0x8000)
    setup = None
    try:
        payload = support_payload_files()
        setup = SupportSetup(_known_folder(0x26), _known_folder(0x23))
        return setup.install(role, payload)
    except Exception as exc:
        if setup is not None:
            try:
                setup.log("setup", state="failed", code=getattr(exc, "code", type(exc).__name__))
            except OSError:
                pass
        return exc.exit_code if isinstance(exc, SetupFailure) else SETUP_FAILED
    finally:
        kernel.SetErrorMode(previous_error_mode)
        kernel.CloseHandle(handle)
