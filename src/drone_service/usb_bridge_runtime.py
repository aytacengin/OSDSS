"""Verified packaged dependencies for USB Bridge; installation is explicit."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from .usb_bridge_tunnel import TunnelError


class VerifiedSupportPayload(dict):
    """Paths accompanied by the manifest digests that were actually verified."""

    def __init__(self):
        super().__init__()
        self.sha256: dict[str, str] = {}


def package_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parents[2]


def runtime_file(artifact_id: str) -> Path:
    """Resolve only a locked, size/hash-verified dependency, never arbitrary PATH."""
    root = package_root()
    try:
        lock = json.loads((root / "third_party/usb-nexus/dependency-lock.json").read_text(encoding="utf-8"))
        entry = next(item for item in lock["artifacts"] if item["id"] == artifact_id)
        name = entry["filename"]
        if Path(name).name != name or "/" in name or "\\" in name:
            raise ValueError("Invalid dependency name")
        folder = root / ("usb-bridge-runtime" if getattr(sys, "frozen", False)
                         else ".test-output/usb-bridge-runtime")
        path = folder / name
        if path.stat().st_size != entry["size_bytes"]:
            raise ValueError("Dependency size mismatch")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != entry["sha256"]:
            raise ValueError("Dependency hash mismatch")
        return path
    except (OSError, ValueError, KeyError, StopIteration, TypeError):
        raise TunnelError("runtime_missing") from None


def support_payload_files() -> dict[str, Path]:
    """Verify the complete service/driver payload without executing anything."""
    root = package_root()
    try:
        lock = json.loads((root / "third_party/usb-nexus/dependency-lock.json").read_text(encoding="utf-8"))
        payload = lock["support_payload"]
        if payload["root"] != "usb-nexus-support" or payload["platform"] != "windows-x64":
            raise ValueError("Unsupported support payload")
        cache = root / ("usb-bridge-runtime" if getattr(sys, "frozen", False)
                        else ".test-output/usb-bridge-runtime")
        base = cache / payload["root"]
        files = payload["files"]
        if not isinstance(files, list) or not 1 <= len(files) <= 100:
            raise ValueError("Invalid support manifest")
        verified = VerifiedSupportPayload()
        names = set()
        for entry in files:
            name = entry["path"]
            if not isinstance(name, str) or any(c in name for c in "\\:\x00"):
                raise ValueError("Invalid support path")
            parts = name.split("/")
            if any(part in ("", ".", "..") for part in parts) or name.casefold() in names:
                raise ValueError("Unsafe or duplicate support path")
            names.add(name.casefold())
            path = base.joinpath(*parts)
            path.resolve().relative_to(base.resolve())
            for parent in (path, *path.parents):
                if parent == base.parent:
                    break
                if parent.is_symlink() or getattr(parent.stat(), "st_file_attributes", 0) & 0x400:
                    raise ValueError("Support payload cannot contain links")
            if path.stat().st_size != entry["size_bytes"]:
                raise ValueError("Support size mismatch")
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != entry["sha256"]:
                raise ValueError("Support digest mismatch")
            verified[name] = path
            verified.sha256[name] = entry["sha256"]
        required = {"usbnexus.exe", "drivers/x64/VBoxUSB.inf", "drivers/x64/VBoxUSB.sys",
                    "drivers/x64/VBoxUSB.cat", "drivers/x64/VBoxUSBMon.sys",
                    "usbip-win2/usbip-win2-setup.exe", "vc_redist.x64.exe", "LICENSE.usb-nexus.txt"}
        if not required <= verified.keys():
            raise ValueError("Incomplete support payload")
        return verified
    except (OSError, ValueError, KeyError, TypeError):
        raise TunnelError("runtime_missing") from None


def verify_support_payload() -> dict[str, Path]:
    """Public package self-check: no driver or service installation."""
    return support_payload_files()


class SupportInstallProcess:
    """A normal elevated setup process; polling never starts another install."""

    def __init__(self, handle: int):
        self._handle = handle
        self._exit_code: int | None = None

    def poll(self) -> int | None:
        if self._handle is None:
            return self._exit_code
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
        kernel.GetExitCodeProcess.restype = wintypes.BOOL
        code = wintypes.DWORD()
        if not kernel.GetExitCodeProcess(self._handle, ctypes.byref(code)):
            raise TunnelError("setup_failed")
        if code.value == 259:  # STILL_ACTIVE
            return None
        self._exit_code = code.value
        self.close()
        return self._exit_code

    def close(self) -> None:
        """Release the observation handle; never terminate an active installer."""
        if self._handle is not None:
            import ctypes
            from ctypes import wintypes
            kernel = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel.CloseHandle.argtypes = [wintypes.HANDLE]
            kernel.CloseHandle.restype = wintypes.BOOL
            kernel.CloseHandle(self._handle)
            self._handle = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass


def _launch_elevated(executable: Path, arguments: list[str], directory: Path) -> SupportInstallProcess:
    import ctypes
    from ctypes import wintypes

    class ShellExecuteInfo(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", wintypes.ULONG),
                    ("hwnd", wintypes.HWND), ("lpVerb", wintypes.LPCWSTR),
                    ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR),
                    ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int),
                    ("hInstApp", wintypes.HINSTANCE), ("lpIDList", ctypes.c_void_p),
                    ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY),
                    ("dwHotKey", wintypes.DWORD), ("hIcon", wintypes.HANDLE),
                    ("hProcess", wintypes.HANDLE)]

    info = ShellExecuteInfo()
    info.cbSize = ctypes.sizeof(info)
    info.fMask = 0x40 | 0x400  # SEE_MASK_NOCLOSEPROCESS | SEE_MASK_FLAG_NO_UI
    info.lpVerb = "runas"  # Windows itself presents the UAC consent prompt.
    info.lpFile = str(executable)
    info.lpParameters = subprocess.list2cmdline(arguments)
    info.lpDirectory = str(directory)
    info.nShow = 0
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.ShellExecuteExW.argtypes = [ctypes.POINTER(ShellExecuteInfo)]
    shell.ShellExecuteExW.restype = wintypes.BOOL
    if not shell.ShellExecuteExW(ctypes.byref(info)) or not info.hProcess:
        code = ctypes.get_last_error()
        raise TunnelError("setup_cancelled" if code == 1223 else "setup_failed")
    return SupportInstallProcess(info.hProcess)


def _observe_child(process: subprocess.Popen) -> SupportInstallProcess:
    """Transfer a Windows process handle; closing it must never kill the child."""
    # Popen owns a subprocess.Handle on Windows. Detach transfers that handle
    # rather than closing it. Its destructor must no longer poll the transferred
    # handle; SupportInstallProcess is now its single owner.
    handle = process._handle.Detach()
    process._child_created = False
    return SupportInstallProcess(handle)


def _start_support_coordinator(executable: Path, role: str) -> SupportInstallProcess:
    """Start a separate onefile instance with its own extracted resources."""
    environment = dict(os.environ)
    environment["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    try:
        process = subprocess.Popen(
            [str(executable), "--support-install-coordinator", role],
            env=environment, cwd=str(executable.parent), shell=False,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            close_fds=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return _observe_child(process)
    except (OSError, AttributeError, ValueError):
        # A successfully spawned coordinator owns independent resources. A
        # failure to observe it is not permission to terminate its installer.
        raise TunnelError("setup_failed") from None


def _is_onefile_support_app() -> bool:
    return bool(getattr(sys, "frozen", False) and (
        getattr(sys, "_osdss_customer_onefile", False) or getattr(sys, "_osdss_service_onefile", False)))


def run_support_install_coordinator(role: str) -> int:
    """Single-file application branch, before Qt: elevate setup and wait for it.

    The GUI starts this process with PYINSTALLER_RESET_ENVIRONMENT=1, so closing
    the GUI cannot delete this process's extraction. Elevation gets another
    independent instance: a UAC broker need not preserve the onefile ancestry
    required by newer PyInstaller bootloaders. Only this dedicated, single-thread
    coordinator temporarily changes its own environment; the GUI never does.
    """
    if (role not in ("server", "client") or sys.platform != "win32"
            or not _is_onefile_support_app()):
        return 1
    observer = None
    try:
        support_payload_files()
        executable = Path(sys.executable).resolve()
        previous = os.environ.get("PYINSTALLER_RESET_ENVIRONMENT")
        os.environ["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
        try:
            observer = _launch_elevated(executable, ["--install-usb-support", role], executable.parent)
        finally:
            if previous is None:
                os.environ.pop("PYINSTALLER_RESET_ENVIRONMENT", None)
            else:
                os.environ["PYINSTALLER_RESET_ENVIRONMENT"] = previous
        # Individual setup stages have their own deadlines. Never impose a
        # coordinator timeout that might destroy resources of an active helper.
        while True:
            code = observer.poll()
            if code is not None:
                return code
            time.sleep(0.2)
    except Exception:
        return 1
    finally:
        if observer is not None:
            try:
                observer.close()  # Releases observation only, never terminates setup.
            except Exception:
                pass


def install_support(role: str = "server") -> SupportInstallProcess:
    """Start OSDSS's own support setup after an explicit user action.

    Only the original CLI, drivers and signed prerequisites are installed;
    neither the USB Nexus desktop nor its graphical installer is launched.
    """
    if role not in ("server", "client"):
        raise TunnelError("setup_failed")
    if sys.platform != "win32":
        raise TunnelError("setup_required")
    support_payload_files()
    if _is_onefile_support_app():
        return _start_support_coordinator(Path(sys.executable).resolve(), role)
    root = package_root()
    args = ["--install-usb-support", role]
    if not getattr(sys, "frozen", False):
        entry = root / "examples/reference-ui/main.py"
        if not entry.is_file():
            raise TunnelError("runtime_missing")
        args.insert(0, str(entry))
    return _launch_elevated(Path(sys.executable).resolve(), args, root)
