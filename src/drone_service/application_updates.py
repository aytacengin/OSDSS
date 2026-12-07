"""Read-only update checks and a validated download link; never run installers."""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, build_opener

from .diagnostics import APP_VERSION, NoRedirect

REPOSITORY = "https://github.com/aytacengin/OSDSS"
API = "https://api.github.com/repos/aytacengin/OSDSS"
WINDOWS_APPLICATION = "OSDSS-Service-Test"
CUSTOMER_DOWNLOAD_URL = "https://djiservicetool.com/api/download/customer.exe"


def build_manifest_path(directory):
    """Onefile metadata is authoritative inside its own extraction directory."""
    if getattr(sys, "frozen", False) and getattr(sys, "_osdss_service_onefile", False):
        return Path(sys._MEIPASS) / "build-manifest.json"
    return Path(directory) / "build-manifest.json"


def customer_package_url(directory=None, *, version=None):
    """Return the fixed customer download route after validating build identity.

    Packaged callers provide the executable directory containing their build
    manifest. Source callers use APP_VERSION. Manifest URLs and filenames are
    deliberately ignored. The branded route selects its server-pinned release;
    it does not expose a caller-controlled target or a version query parameter.
    """
    if directory is not None and version is not None:
        raise ValueError("Choose a build directory or an explicit version")
    if directory is not None:
        try:
            info = json.loads(build_manifest_path(directory).read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError) as error:
            raise ValueError("The application build manifest is unavailable") from error
        if (not isinstance(info, dict) or info.get("application") != WINDOWS_APPLICATION
                or info.get("platform") != "windows-x64" or info.get("source_repository") != REPOSITORY):
            raise ValueError("The application build manifest does not identify this package")
        version = info.get("version")
    elif version is None:
        version = APP_VERSION
    if (not isinstance(version, str) or len(version) > 64
            or re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z]+(?:[.-][0-9A-Za-z]+)*)?", version) is None):
        raise ValueError("The package version is invalid")
    return CUSTOMER_DOWNLOAD_URL


def build_identity(directory):
    try:
        info = json.loads(build_manifest_path(directory).read_text(encoding="utf-8"))
        commit = info.get("source_commit") if isinstance(info, dict) else None
        if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
            return commit
    except (OSError, ValueError, TypeError):
        pass
    return None


def check_updates(current_commit, cache_path, *, opener=None, now=None):
    """Cache for 15 minutes; ETag thereafter. Anonymous API errors remain errors."""
    if not isinstance(current_commit, str) or re.fullmatch(r"[0-9a-f]{40}", current_commit) is None:
        return {"status": "unknown", "url": REPOSITORY, "current_commit": None}
    now = time.time() if now is None else now
    cache_path = Path(cache_path)
    cached = {}
    try:
        cached = json.loads(cache_path.read_text(encoding="utf-8"))
        if not _valid_cache(cached, current_commit):
            cached = {}
        if cached and 0 <= now - cached["checked_at"] < 900:
            return cached
    except (OSError, ValueError, TypeError, KeyError):
        cached = {}
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "OSDSS-update-check",
               "X-GitHub-Api-Version": "2022-11-28"}
    if cached.get("current_commit") == current_commit and isinstance(cached.get("etag"), str):
        headers["If-None-Match"] = cached["etag"]
    request = Request(API + "/git/ref/heads/main", headers=headers)
    transport = opener or build_opener(NoRedirect())
    try:
        with transport.open(request, timeout=8) as response:
            data = response.read(512 * 1024 + 1)
            etag = response.headers.get("ETag")
        if len(data) > 512 * 1024:
            raise ValueError("GitHub update response is too large")
        latest = json.loads(data)["object"]["sha"]
        if not isinstance(latest, str) or re.fullmatch(r"[0-9a-f]{40}", latest) is None:
            raise ValueError("GitHub did not return a valid source commit")
        state = "current" if latest == current_commit else "available"
        if state == "available":
            # GitHub returns file patches on the first comparison page only.
            # Page two retains ancestry counts even for a single new commit.
            comparison = Request(API + "/compare/" + current_commit + "..." + latest + "?per_page=1&page=2",
                                 headers={k: v for k, v in headers.items() if k != "If-None-Match"})
            with transport.open(comparison, timeout=8) as response:
                comparison_data = response.read(512 * 1024 + 1)
            if len(comparison_data) > 512 * 1024:
                raise ValueError("GitHub comparison response is too large")
            relation = json.loads(comparison_data).get("status")
            state = "available" if relation == "ahead" else "current" if relation == "identical" else "unknown"
        cached = {"status": state, "current_commit": current_commit, "latest_commit": latest,
                  "url": REPOSITORY + ("/compare/" + current_commit + "..." + latest if state == "available" else "/commits/main"),
                  "etag": etag, "checked_at": now}
    except HTTPError as error:
        if error.code != 304 or cached.get("current_commit") != current_commit or "status" not in cached:
            raise
        cached["checked_at"] = now
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = cache_path.with_suffix(".tmp")
    temporary.write_text(json.dumps(cached), encoding="utf-8")
    temporary.replace(cache_path)
    return cached


def _valid_cache(value, current_commit):
    if not isinstance(value, dict):
        return False
    latest = value.get("latest_commit")
    if (value.get("current_commit") != current_commit or not isinstance(latest, str)
            or re.fullmatch(r"[0-9a-f]{40}", latest) is None
            or value.get("status") not in {"current", "available", "unknown"}
            or not isinstance(value.get("checked_at"), (int, float))):
        return False
    expected = REPOSITORY + ("/compare/" + current_commit + "..." + latest if value["status"] == "available" else "/commits/main")
    return value.get("url") == expected
