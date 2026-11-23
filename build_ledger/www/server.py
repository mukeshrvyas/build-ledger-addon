#!/usr/bin/env python3
"""Build Ledger add-on server.

Serves the web app and stores one end-to-end encrypted vault per sync user.
The server never sees plaintext data or passwords: clients authenticate with a
token derived from the password (PBKDF2, 600k rounds), and the server keeps only
a SHA-256 of that token.

Vault file states (/config/build_ledger/data/vault_<user>.json):
  {"rev", "authh", "vault"}                  normal
  {"rev", "authh", "state": "deleted", "at"} data deleted by the user (tombstone,
                                             tells other devices to stop syncing)
  {"rev", "authh", "state": "moved", "url"}  data moved to another server (tells
                                             other devices where to sync now)
  {"rev", "auth", "vault"}                   legacy (v1.0.3) file, upgraded on the
                                             first authenticated request
"""
import hashlib
import hmac
import http.server
import json
import os
import re
import socketserver
import tempfile
import threading
import time
from urllib.parse import urlparse

PORT = int(os.environ.get("PORT", 8099))
WEB_DIR = os.environ.get("WEB_DIR", "/app/www")
DATA_DIR = os.environ.get("DATA_DIR", "/config/build_ledger/data")
OPTIONS_FILE = os.environ.get("OPTIONS_FILE", "/data/options.json")
MAX_BODY = int(os.environ.get("MAX_BODY", 25 * 1024 * 1024))  # 25 MB per vault upload
TOKEN_RE = re.compile(r"^[0-9a-f]{64}$")

os.makedirs(DATA_DIR, exist_ok=True)


def load_options():
    """Home Assistant add-on options (Settings > Add-ons > Build Ledger > Configuration)."""
    opts = {"server_url": "", "app_name": "Build Ledger", "apk_enabled": True,
            "apk_path": "/app/www/apk/build-ledger.apk"}
    try:
        with open(OPTIONS_FILE, "r", encoding="utf-8") as f:
            opts.update({k: v for k, v in json.load(f).items() if v is not None})
    except (OSError, ValueError):
        pass
    for env, key in (("SERVER_URL", "server_url"), ("APP_NAME", "app_name"), ("APK_PATH", "apk_path")):
        if os.environ.get(env):
            opts[key] = os.environ[env]
    if os.environ.get("APK_ENABLED"):
        opts["apk_enabled"] = os.environ["APK_ENABLED"].lower() in ("1", "true", "yes")
    return opts


OPTIONS = load_options()

_locks = {}
_locks_guard = threading.Lock()


def user_lock(user):
    with _locks_guard:
        return _locks.setdefault(user, threading.Lock())


def safe_user(u):
    cleaned = "".join(c for c in (u or "") if c.isalnum() or c in ("-", "_", ".", "@"))
    return cleaned[:64]


def vault_path(user):
    return os.path.join(DATA_DIR, f"vault_{user}.json")


def read_rec(user):
    try:
        with open(vault_path(user), "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def write_rec(user, rec):
    """Atomic write: a crash mid-write can never leave a half-written vault."""
    fd, tmp = tempfile.mkstemp(dir=DATA_DIR, prefix=".tmp_", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(rec, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, vault_path(user))
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def token_hash(tok):
    return hashlib.sha256(tok.encode("ascii")).hexdigest()


class ApiError(Exception):
    def __init__(self, status, payload):
        super().__init__(status)
        self.status, self.payload = status, payload


def authorize(rec, tok, legacy):
    """Return True if the record must be upgraded/written after a successful check.
    Raises ApiError(403) when the token does not match."""
    if rec is None:
        return False
    if "authh" in rec:
        if not hmac.compare_digest(rec["authh"], token_hash(tok)):
            raise ApiError(403, {"error": "unauthorized"})
        return False
    # Legacy v1.0.3 file: stored an unsalted SHA-256 of the password in "auth".
    old = rec.get("auth") or ""
    if old and not (legacy and hmac.compare_digest(old, legacy)):
        raise ApiError(403, {"error": "unauthorized"})
    rec.pop("auth", None)
    rec["authh"] = token_hash(tok)
    return True


class Handler(http.server.SimpleHTTPRequestHandler):
    server_version = "BuildLedger/1.0"
    sys_version = ""
    timeout = 60  # drop clients that stall mid-request

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    # ---------- plumbing ----------
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        self.send_header("X-Content-Type-Options", "nosniff")
        # Any origin may call the API: it uses no cookies, only an explicit token
        # header, so a third-party page cannot act as the user. This is needed so a
        # device can sync with a server at a different address than the page.
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, PUT, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-User, X-Auth, X-Legacy-Auth, X-New-Auth")
        super().end_headers()

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ApiError(400, {"error": "bad length"})
        if length <= 0:
            return {}
        if length > MAX_BODY:
            raise ApiError(413, {"error": "too large"})
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, {"error": "invalid json"})
        if not isinstance(data, dict):
            raise ApiError(400, {"error": "invalid json"})
        return data

    def creds(self):
        user = safe_user(self.headers.get("X-User", ""))
        tok = (self.headers.get("X-Auth") or "").strip().lower()
        if not user or not TOKEN_RE.match(tok):
            raise ApiError(401, {"error": "missing credentials"})
        legacy = (self.headers.get("X-Legacy-Auth") or "").strip().lower() or None
        return user, tok, legacy

    def handle_api(self, method):
        try:
            return self.route(method, urlparse(self.path).path)
        except ApiError as e:
            return self.send_json(e.status, e.payload)
        except Exception as e:  # never leak a stack trace to the client
            self.log_error("internal error: %r", e)
            return self.send_json(500, {"error": "internal"})

    def log_message(self, fmt, *args):
        # Keep logs short; never log headers (they carry tokens).
        if "/api/ping" not in (self.path or ""):
            super().log_message(fmt, *args)

    # ---------- HTTP verbs ----------
    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            return self.handle_api("GET")
        if path == "/apk/build-ledger.apk":
            return self.send_apk()
        if path.endswith(".py") or "/." in path:
            return self.send_error(404)
        return super().do_GET()

    def do_PUT(self):
        return self.handle_api("PUT")

    def do_POST(self):
        return self.handle_api("POST")

    def do_DELETE(self):
        return self.handle_api("DELETE")

    def list_directory(self, path):
        self.send_error(404)
        return None

    def send_apk(self):
        p = OPTIONS.get("apk_path") or ""
        if not OPTIONS.get("apk_enabled") or not p or not os.path.isfile(p):
            return self.send_error(404)
        with open(p, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "application/vnd.android.package-archive")
        self.send_header("Content-Disposition", 'attachment; filename="build-ledger.apk"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # ---------- API ----------
    def route(self, method, path):
        if method == "GET" and path == "/api/ping":
            return self.send_json(200, {"ok": True})
        if method == "GET" and path == "/api/config":
            p = OPTIONS.get("apk_path") or ""
            return self.send_json(200, {
                "appName": OPTIONS.get("app_name") or "Build Ledger",
                "serverUrl": (OPTIONS.get("server_url") or "").rstrip("/"),
                "apk": bool(OPTIONS.get("apk_enabled") and p and os.path.isfile(p)),
            })
        if path == "/api/vault" and method in ("GET", "PUT", "DELETE"):
            return getattr(self, "vault_" + method.lower())()
        if method == "POST" and path == "/api/vault/move":
            return self.vault_move()
        if method == "POST" and path == "/api/auth/rotate":
            return self.auth_rotate()
        raise ApiError(404, {"error": "not found"})

    def vault_get(self):
        user, tok, legacy = self.creds()
        with user_lock(user):
            rec = read_rec(user)
            if rec is None:
                raise ApiError(404, {"error": "not found"})
            if authorize(rec, tok, legacy):
                write_rec(user, rec)
        rev = rec.get("rev", 0)
        if rec.get("state") == "deleted":
            return self.send_json(410, {"state": "deleted", "at": rec.get("at"), "rev": rev})
        if rec.get("state") == "moved":
            return self.send_json(200, {"state": "moved", "url": rec.get("url"), "rev": rev})
        out = dict(rec.get("vault") or {})
        out["rev"] = rev
        return self.send_json(200, out)

    def vault_put(self):
        user, tok, legacy = self.creds()
        payload = self.read_json()
        vault = payload.get("vault")
        if not isinstance(vault, dict) or not vault.get("ct"):
            raise ApiError(400, {"error": "missing vault"})
        base_rev = payload.get("baseRev", 0)
        reset = bool(payload.get("reset"))
        with user_lock(user):
            rec = read_rec(user)
            current = 0
            if rec is not None:
                authorize(rec, tok, legacy)
                current = rec.get("rev", 0)
                state = rec.get("state")
                if state and not reset:
                    if state == "moved":
                        raise ApiError(409, {"state": "moved", "url": rec.get("url"), "serverRev": current})
                    raise ApiError(410, {"state": state, "serverRev": current})
                if not state and base_rev != current:
                    raise ApiError(409, {"error": "conflict", "serverRev": current})
            new_rev = current + 1
            write_rec(user, {"rev": new_rev, "authh": token_hash(tok), "vault": vault, "updated": int(time.time())})
        return self.send_json(200, {"ok": True, "rev": new_rev})

    def vault_delete(self):
        user, tok, legacy = self.creds()
        with user_lock(user):
            rec = read_rec(user)
            if rec is None:
                return self.send_json(200, {"ok": True, "rev": 0})
            authorize(rec, tok, legacy)
            rev = rec.get("rev", 0) + 1
            write_rec(user, {"rev": rev, "authh": rec["authh"], "state": "deleted", "at": int(time.time())})
        return self.send_json(200, {"ok": True, "rev": rev})

    def vault_move(self):
        user, tok, legacy = self.creds()
        url = str(self.read_json().get("url") or "").strip().rstrip("/")
        if not re.match(r"^https?://[^\s/]+", url) or len(url) > 300:
            raise ApiError(400, {"error": "invalid url"})
        with user_lock(user):
            rec = read_rec(user)
            if rec is None:
                raise ApiError(404, {"error": "not found"})
            authorize(rec, tok, legacy)
            rev = rec.get("rev", 0) + 1
            write_rec(user, {"rev": rev, "authh": rec["authh"], "state": "moved", "url": url, "at": int(time.time())})
        return self.send_json(200, {"ok": True, "rev": rev})

    def auth_rotate(self):
        user, tok, legacy = self.creds()
        new = (self.headers.get("X-New-Auth") or "").strip().lower()
        if not TOKEN_RE.match(new):
            raise ApiError(400, {"error": "invalid new token"})
        with user_lock(user):
            rec = read_rec(user)
            if rec is None:
                return self.send_json(200, {"ok": True, "missing": True})
            authorize(rec, tok, legacy)
            rec["authh"] = token_hash(new)
            write_rec(user, rec)
        return self.send_json(200, {"ok": True})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 64


if __name__ == "__main__":
    for name in os.listdir(DATA_DIR):  # leftovers from an interrupted write
        if name.startswith(".tmp_"):
            try:
                os.unlink(os.path.join(DATA_DIR, name))
            except OSError:
                pass
    httpd = Server(("0.0.0.0", PORT), Handler)
    httpd.timeout = 30
    print(f"Serving {OPTIONS.get('app_name') or 'Build Ledger'} on port {PORT}")
    httpd.serve_forever()
