"""Short-lived rendezvous records. The directory receives neither the code nor the tunnel token."""
import base64
import hashlib
import hmac
import json
import re
import secrets
import time
from urllib.error import HTTPError
from urllib.request import Request, HTTPRedirectHandler, build_opener

from .usb_bridge_tunnel import ConnectionCode, HOST, LIFETIME, TunnelError

ENDPOINT = "https://djiservicetool.com/api/bridge-code.php"
ALPHABET = "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _post(body):
    request = Request(ENDPOINT, data=json.dumps(body).encode(), headers={
        "Content-Type": "application/json", "User-Agent": "OSDSS-USB-Bridge/2"})
    try:
        with build_opener(_NoRedirect()).open(request, timeout=8) as response:
            raw = response.read(2049)
        if len(raw) > 2048:
            raise ValueError()
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise ValueError()
        return result
    except HTTPError as exc:
        if exc.code == 409 and body["action"] == "publish":
            return {"collision": True}
        if exc.code == 404 and body["action"] == "resolve":
            raise TunnelError("invalid_code") from None
        raise TunnelError("code_directory_unavailable") from None
    except (OSError, ValueError):
        raise TunnelError("code_directory_unavailable") from None


def _keys(short):
    if not isinstance(short, str) or len(short) != 8 or any(c not in ALPHABET for c in short):
        raise TunnelError("invalid_code")
    key = hashlib.scrypt(short.encode("ascii"), salt=b"OSDSS-USB-code-v2", n=16384, r=8, p=1)
    return key, hmac.digest(key, b"directory-lookup", "sha256").hex()


def _proof(key, host, expiry, nonce):
    record = f"{host}|{expiry}|{nonce}".encode("ascii")
    tag = hmac.digest(key, b"record:" + record, "sha256").hex()
    token = base64.urlsafe_b64encode(hmac.digest(key, b"tunnel:" + record, "sha256")).decode().rstrip("=")
    return tag, token


def publish(host, expiry, *, post=_post):
    for _ in range(4):
        short = "".join(secrets.choice(ALPHABET) for _ in range(8))
        key, lookup = _keys(short)
        nonce = secrets.token_hex(16)
        tag, token = _proof(key, host, expiry, nonce)
        result = post(dict(action="publish", lookup=lookup, host=host, expires=expiry, nonce=nonce, tag=tag))
        if result.get("ok") is True:
            return short, token
        if not result.get("collision"):
            break
    raise TunnelError("code_directory_unavailable")


def resolve(short, *, post=_post):
    key, lookup = _keys(short.strip().upper() if isinstance(short, str) and short.isascii() else "")
    data = post(dict(action="resolve", lookup=lookup))
    host, expiry, nonce, tag = (data.get(k) for k in ("host", "expires", "nonce", "tag"))
    if (not isinstance(host, str) or len(host) > 253 or not HOST.fullmatch(host) or type(expiry) is not int
            or not isinstance(nonce, str) or not re.fullmatch(r"[0-9a-f]{32}", nonce)
            or not isinstance(tag, str) or not re.fullmatch(r"[0-9a-f]{64}", tag)):
        raise TunnelError("invalid_code")
    expected, token = _proof(key, host, expiry, nonce)
    if not hmac.compare_digest(tag, expected) or expiry > time.time() + LIFETIME + 120:
        raise TunnelError("invalid_code")
    if expiry <= time.time():
        raise TunnelError("code_expired")
    return ConnectionCode(host, token, expiry)
