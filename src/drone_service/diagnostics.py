"""Bounded local operation journal and opt-in, minimal HTTPS diagnostics.

Never serialize a service result wholesale: responses can contain serial numbers,
raw packets, parameter values and local paths. Only the fields below leave the
operation layer. Diagnostics are observations, not proof of hardware success.
"""
from __future__ import annotations

from datetime import datetime
import json
import os
from pathlib import Path
import platform
import re
import sys
import threading
import time
import traceback
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
import uuid
import zipfile

APP_VERSION = "0.1.0-alpha.10"
MAX_BYTES = 1024 * 1024
MAX_EVENT_BYTES = 12 * 1024
CONTEXT_FIELDS = ("model_name", "model_code", "profile_id", "firmware_version",
                  "firmware_status", "firmware_source", "firmware_observed_at")
SUMMARY_FIELDS = ("status", "reason", "ok", "code", "stage", "parameter_count", "firmware_target_version")


def timestamp():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def state_directory():
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData/Local"))) / "OSDSS"
    return Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state"))) / "OSDSS"


def redact(value, limit=700):
    text = str(value)
    text = re.sub(r"(?i)https?://[^\s<>]+", "[url]", text)
    text = re.sub(r"(?i)\b(?:bearer\s+\S+|(?:token|password|secret|api[_-]?key|serial(?:_number)?|camera_serial|sn)\s*[:=]\s*[^\s,;}]+)", "[redacted]", text)
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", "[email]", text)
    text = re.sub(r"(?:[A-Za-z]:[\\/]|\\\\)[^\r\n\"'<>]+", "[path]", text)
    text = re.sub(r"(?<!\w)/(?:home|Users|tmp|var|mnt|opt|media|run)/[^\s\"'<>]+", "[path]", text)
    text = re.sub(r"\b[0-9a-fA-F]{24,}\b", "[data]", text)
    return text.replace("\x00", "")[:limit]


def error_details(error):
    if error is None:
        return None
    result = {"type": type(error).__name__ if isinstance(error, BaseException) else "OperationError",
              "message": redact(error), "stack": []}
    if isinstance(error, BaseException):
        result["stack"] = [{"file": Path(frame.filename).name[:100], "function": frame.name[:100], "line": frame.lineno}
                           for frame in traceback.extract_tb(error.__traceback__)[-12:]]
    return result


def device_context(value=None):
    value = value or {}
    context = {field: (redact(value[field], 160) if value.get(field) is not None else None)
               for field in CONTEXT_FIELDS}
    context["profile_id"] = value.get("profile_id") or value.get("profile")
    context["firmware_status"] = context["firmware_status"] or "unavailable"
    if context["firmware_status"] != "read":
        context["firmware_version"] = None
    if context["profile_id"]:
        try:
            from .profiles import load_profile
            profile = load_profile(context["profile_id"])
            context["model_name"] = profile.name
            context["model_code"] = profile.model_code
        except (OSError, ValueError, KeyError):
            context["profile_id"] = redact(context["profile_id"], 100)
    return context


def outcome(result, exit_code=0):
    detail = result.get("result", result) if isinstance(result, dict) else {}
    detail = detail if isinstance(detail, dict) else {}
    state = detail.get("status")
    if state in {"cancelled", "canceled"} or detail.get("reason") in {"cancelled", "canceled"}:
        return "cancelled"
    if detail.get("error") or state in {"failed", "error"}:
        return "failed"
    if state in {"unverified", "interrupted", "unknown"}:
        return "unverified"
    if exit_code != 0 or detail.get("ok") is False:
        return "failed"
    return "success"


def result_summary(result):
    detail = result.get("result", result) if isinstance(result, dict) else {}
    if not isinstance(detail, dict):
        return {}
    return {key: (value if isinstance(value, (bool, int, float)) else redact(value, 180))
            for key, value in detail.items() if key in SUMMARY_FIELDS and value is not None}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, file, code, message, headers, newurl):
        raise ValueError("Diagnostics endpoint redirected; check its HTTPS configuration")


def validate_endpoint(url):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.hostname not in {"djiservicetool.com", "www.djiservicetool.com"}
            or parsed.username or parsed.password or parsed.query or parsed.fragment or parsed.port not in {None, 443}
            or not parsed.path.startswith("/") or parsed.path == "/"):
        raise ValueError("Use an HTTPS diagnostics endpoint on djiservicetool.com")
    return url


class Journal:
    """One application session. All writes are bounded and serialized per instance."""
    def __init__(self, directory=None, *, source_commit=None, language="en", max_bytes=MAX_BYTES,
                 default_endpoint=None):
        self.root = Path(directory) if directory else state_directory()
        self.log_dir = self.root / "logs"
        self.session_id = str(uuid.uuid4())
        self.path = self.log_dir / (self.session_id + ".jsonl")
        self.source_commit = source_commit if isinstance(source_commit, str) and re.fullmatch(r"[0-9a-f]{40}", source_commit) else None
        self.language = language
        self.installation_id = None
        self.max_bytes = max_bytes
        self.last_error = None
        self.last_share_error = None
        self._lock = threading.RLock()
        self.sharing = False
        self.endpoint = ""
        self._device_id = None
        self._device_fingerprint = None
        self.context = device_context()
        try:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            self._prune()
            try:
                saved = (self.root / "diagnostics-settings.json").read_text(encoding="utf-8")
            except FileNotFoundError:
                # Prefill only a new installation. A saved empty address or an
                # invalid/unreadable preference must not be replaced silently.
                if default_endpoint:
                    self.endpoint = validate_endpoint(default_endpoint)
                return
            settings = json.loads(saved)
            if not isinstance(settings, dict) or type(settings.get("sharing")) is not bool:
                raise ValueError("Invalid diagnostic sharing preference; sharing is disabled")
            self.endpoint = validate_endpoint(settings["endpoint"]) if settings.get("endpoint") else ""
            self.sharing = settings["sharing"] is True and bool(self.endpoint)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            self.last_error = redact(error)

    def _prune(self):
        bases = sorted((p for p in self.log_dir.glob("*.jsonl") if re.fullmatch(r"[0-9a-f-]{36}\.jsonl", p.name)),
                       key=lambda p: p.stat().st_mtime, reverse=True)
        for old in bases[9:]:
            for path in [old] + [old.with_suffix(f".jsonl.{i}") for i in range(1, 5)]:
                path.unlink(missing_ok=True)

    def configure_sharing(self, enabled, endpoint):
        endpoint = endpoint.strip()
        if endpoint:
            validate_endpoint(endpoint)
        if enabled and not endpoint:
            raise ValueError("Server connection is not configured")
        with self._lock:
            self.root.mkdir(parents=True, exist_ok=True)
            path = self.root / "diagnostics-settings.json"
            temporary = path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"sharing": bool(enabled), "endpoint": endpoint}), encoding="utf-8")
            temporary.replace(path)
            self.sharing, self.endpoint = bool(enabled), endpoint

    def set_device(self, value):
        context = device_context(value)
        endpoint = (value or {}).get("endpoint")
        fingerprint = (context["model_code"], getattr(endpoint, "locator", None)) if value else None
        with self._lock:
            if fingerprint != self._device_fingerprint:
                if self._device_id:
                    self.record("device_disconnected", status="unverified")
                self._device_id = str(uuid.uuid4()) if value else None
                self._device_fingerprint = fingerprint
                self.context = context
                if value:
                    self.record("device_connected", status="success")
            else:
                self.context = context

    def record(self, event, *, status="info", operation=None, operation_id=None,
               context=None, started_at=None, duration_ms=None, error=None, summary=None):
        with self._lock:
            item = {"schema_version": 1, "event_id": str(uuid.uuid4()), "session_id": self.session_id,
                    "installation_id": self.installation_id,
                    "device_session_id": self._device_id, "operation_id": operation_id,
                    "timestamp": timestamp(), "started_at": started_at, "duration_ms": duration_ms,
                    "event": event, "status": status, "operation": operation,
                    "app_version": APP_VERSION, "source_commit": self.source_commit,
                    "os": platform.system(), "language": self.language,
                    **device_context(context if context is not None else self.context),
                    "error": error_details(error), "summary": result_summary(summary or {})}
            try:
                encoded = (json.dumps(item, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
                if len(encoded) > MAX_EVENT_BYTES:
                    raise ValueError("Diagnostic event exceeds its size limit")
                self.log_dir.mkdir(parents=True, exist_ok=True)
                if self.path.exists() and self.path.stat().st_size + len(encoded) > self.max_bytes:
                    self.path.with_suffix(".jsonl.4").unlink(missing_ok=True)
                    for i in range(3, 0, -1):
                        old = self.path.with_suffix(f".jsonl.{i}")
                        if old.exists():
                            old.replace(self.path.with_suffix(f".jsonl.{i + 1}"))
                    self.path.replace(self.path.with_suffix(".jsonl.1"))
                with self.path.open("ab") as stream:
                    stream.write(encoded)
                    stream.flush()
                self.last_error = None
                if self.sharing and self.endpoint:
                    self._queue(item, encoded)
            except (OSError, ValueError, TypeError) as failure:
                self.last_error = redact(failure)
            return item

    def begin(self, operation, *, context=None):
        return Operation(self, operation, context)

    def _queue(self, item, encoded):
        try:
            folder = self.root / "outbox"
            folder.mkdir(parents=True, exist_ok=True)
            files = list(folder.glob("*.json"))
            if len(files) >= 500 or sum(p.stat().st_size for p in files) + len(encoded) > 8 * MAX_BYTES:
                raise OSError("Diagnostic upload queue is full; local logs are retained")
            path = folder / (item["event_id"] + ".json")
            temporary = path.with_suffix(".tmp")
            temporary.write_bytes(encoded)
            temporary.replace(path)
        except OSError as failure:
            self.last_share_error = redact(failure)

    @property
    def pending_count(self):
        return len(list((self.root / "outbox").glob("*.json")))

    def send_pending(self, *, opener=None):
        with self._lock:
            if not self.sharing or not self.endpoint:
                return 0
            # Another running instance can revoke consent while this one is open.
            settings = json.loads((self.root / "diagnostics-settings.json").read_text(encoding="utf-8"))
            if not isinstance(settings, dict) or settings.get("sharing") is not True or settings.get("endpoint") != self.endpoint:
                self.sharing = False
                return 0
            endpoint = validate_endpoint(self.endpoint)
            files = sorted((self.root / "outbox").glob("*.json"))[:50]
            events, selected, size = [], [], 40
            for path in files:
                data = path.read_bytes()
                if size + len(data) > 120 * 1024:
                    break
                item = json.loads(data)
                events.append(item)
                selected.append(path)
                size += len(data)
            if not events:
                return 0
        request = Request(endpoint, data=json.dumps({"schema_version": 1, "events": events}, ensure_ascii=False).encode("utf-8"),
                          headers={"Content-Type": "application/json", "User-Agent": "OSDSS/" + APP_VERSION}, method="POST")
        try:
            transport = opener or build_opener(NoRedirect())
            with transport.open(request, timeout=8) as response:
                if response.status not in {200, 201, 202}:
                    raise ValueError("Diagnostics server did not accept the report")
                body = response.read(32 * 1024 + 1)
            if len(body) > 32 * 1024:
                raise ValueError("Diagnostic acknowledgement is too large")
            acknowledgement = json.loads(body)
            accepted = acknowledgement.get("accepted_event_ids")
            sent_ids = {event["event_id"] for event in events}
            if not isinstance(accepted, list) or any(not isinstance(i, str) or i not in sent_ids for i in accepted):
                raise ValueError("Invalid diagnostic acknowledgement")
            with self._lock:
                for event, path in zip(events, selected):
                    if event["event_id"] in accepted:
                        path.unlink(missing_ok=True)
                self.last_share_error = None
            return len(set(accepted))
        except Exception as failure:
            self.last_share_error = redact(failure)
            raise

    def export(self, destination):
        destination = Path(destination)
        with self._lock:
            with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
                for path in [self.path] + [self.path.with_suffix(f".jsonl.{i}") for i in range(1, 5)]:
                    if path.is_file():
                        archive.write(path, arcname=path.name)
                archive.writestr("report.json", json.dumps({"schema_version": 1, "session_id": self.session_id,
                                 "app_version": APP_VERSION, "source_commit": self.source_commit,
                                 "exported_at": timestamp()}, indent=2))
        return destination

    def install_exception_hooks(self):
        previous = sys.excepthook
        def unhandled(kind, error, tb):
            self.record("application_error", status="failed", error=error.with_traceback(tb))
            previous(kind, error, tb)
        sys.excepthook = unhandled
        old_thread = threading.excepthook
        def thread_error(args):
            self.record("thread_error", status="failed", error=args.exc_value.with_traceback(args.exc_traceback))
            old_thread(args)
        threading.excepthook = thread_error


class Operation:
    def __init__(self, journal, name, context):
        self.journal, self.name = journal, name
        self.context = device_context(context if context is not None else journal.context)
        self.id = str(uuid.uuid4())
        self.started = timestamp()
        self.clock = time.monotonic()
        self.done = False
        journal.record("operation_started", status="started", operation=name, operation_id=self.id,
                       context=self.context, started_at=self.started)

    def set_context(self, context):
        self.context = device_context(context)
        if context.get("firmware_diagnostics") and self.context["firmware_status"] != "read":
            self.journal.record("firmware_identity_unavailable", status="unverified", operation=self.name,
                                operation_id=self.id, context=self.context,
                                error="; ".join(map(str, context["firmware_diagnostics"][:4])))

    def finish(self, result=None, exit_code=0, *, error=None, status=None):
        if self.done:
            return
        self.done = True
        if isinstance(result, dict) and result.get("device_context"):
            self.set_context(result["device_context"])
        if error is not None and getattr(error, "device_context", None):
            self.set_context(error.device_context)
        detail = result.get("result", result) if isinstance(result, dict) else {}
        embedded_error = detail.get("error") if isinstance(detail, dict) else None
        return self.journal.record("operation_finished", status=status or ("failed" if error else outcome(result, exit_code)),
                                  operation=self.name, operation_id=self.id, context=self.context, started_at=self.started,
                                  duration_ms=round((time.monotonic() - self.clock) * 1000), error=error or embedded_error,
                                  summary=result_summary(result))
