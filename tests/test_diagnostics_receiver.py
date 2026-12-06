"""Real local PHP/SQLite HTTP integration; never contacts a remote service.

Set OSDSS_PHP_BINARY and optional JSON-list OSDSS_PHP_ARGS for a portable PHP.
The suite skips explicitly when PHP/PDO SQLite is absent from the test host.
"""
from __future__ import annotations

import base64
import copy
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import subprocess
import tempfile
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import uuid


ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "server" / "diagnostics"


def event(**changes):
    result = {
        "schema_version": 1, "event_id": str(uuid.uuid4()), "session_id": str(uuid.uuid4()),
        "device_session_id": None, "operation_id": None, "timestamp": "2026-12-06T15:00:00.123+03:00",
        "started_at": None, "duration_ms": None, "event": "operation_finished", "status": "unverified",
        "operation": "gimbal-classic", "model_name": "DJI Mini 3 Pro", "model_code": "WM162",
        "profile_id": "mini-3-pro", "firmware_version": None, "firmware_status": "unavailable",
        "firmware_source": None, "firmware_observed_at": None, "app_version": "0.1.0-alpha.2",
        "source_commit": "a" * 40, "os": "Windows", "language": "tr", "error": None,
        "summary": {"ok": False, "status": "unverified", "reason": "reference_observation_complete"},
    }
    result.update(changes)
    return result


def registration(**changes):
    result = {"installation_id": str(uuid.uuid4()), "computer_name": "TEST-WORKSTATION",
              "country": "Türkiye", "city": "İstanbul", "location_source": "user",
              "app_version": "0.1.0-alpha.2", "source_commit": None}
    result.update(changes)
    return result


class DiagnosticsReceiverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        binary = os.environ.get("OSDSS_PHP_BINARY") or shutil.which("php")
        if not binary:
            raise unittest.SkipTest("PHP is not installed; receiver HTTP/SQLite tests require PHP >=8.1 and pdo_sqlite")
        cls.php = [binary] + json.loads(os.environ.get("OSDSS_PHP_ARGS", "[]"))
        probe = subprocess.run(cls.php + ["-r", "echo PHP_VERSION_ID >= 80100 && class_exists('PDO') && in_array('sqlite', PDO::getAvailableDrivers()) ? 'ready' : 'missing';"],
                               capture_output=True, text=True, timeout=15)
        if probe.returncode != 0 or probe.stdout.strip() != "ready":
            if os.environ.get("OSDSS_PHP_BINARY"):
                raise RuntimeError("Configured PHP cannot run PDO SQLite: " + probe.stdout + probe.stderr)
            raise unittest.SkipTest("PHP >=8.1 with PDO SQLite is required for receiver integration tests")

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="osdss-receiver-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.public = self.root / "public"
        self.private = self.root / "private"
        self.public.mkdir()
        self.private.mkdir()
        shutil.copy2(SERVER / "public" / "index.php", self.public / "index.php")
        self.config_file = self.private / "config.php"
        self.db = self.private / "diagnostics.sqlite"
        self.config = {
            "receiver_path": str(SERVER / "src" / "receiver.php"), "database_path": str(self.db),
            "admin_token": "admin-" + "a" * 64, "ip_hash_secret": "ip-hash-" + "b" * 64,
            "rate_requests": 1000, "rate_events": 10000, "rate_window_seconds": 3600,
            "retention_days": 30, "max_stored_events": 50000,
        }
        self.write_config()
        with socket.socket() as listener:
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
        self.url = f"http://127.0.0.1:{port}/api/osdss/diagnostics"
        self.log = (self.root / "php.log").open("w+b")
        self.addCleanup(self.log.close)
        environment = os.environ.copy()
        environment["OSDSS_DIAGNOSTICS_CONFIG"] = str(self.config_file)
        self.process = subprocess.Popen(self.php + ["-S", f"127.0.0.1:{port}", "-t", str(self.public), str(self.public / "index.php")],
                                        stdout=self.log, stderr=self.log, env=environment)
        self.addCleanup(self.stop_server)
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if self.process.poll() is not None:
                self.fail("PHP local server exited: " + (self.root / "php.log").read_text(errors="replace"))
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                    break
            except OSError:
                time.sleep(0.02)
        else:
            self.fail("PHP local server failed to listen: " + (self.root / "php.log").read_text(errors="replace"))

    def stop_server(self):
        if self.process.poll() is None:
            self.process.terminate()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=5)

    def write_config(self):
        encoded = base64.b64encode(json.dumps(self.config).encode()).decode()
        self.config_file.write_text("<?php return json_decode(base64_decode('" + encoded + "'), true, 16, JSON_THROW_ON_ERROR);", encoding="utf-8")

    def request(self, payload=None, *, query="", admin=False, method=None, content_type="application/json", raw=None, headers=None):
        data = raw if raw is not None else json.dumps(payload, ensure_ascii=False).encode() if payload is not None else None
        request_headers = {"Content-Type": content_type, **(headers or {})}
        if admin:
            request_headers["Authorization"] = "Bearer " + self.config["admin_token"]
        request = Request(self.url + query, data=data, headers=request_headers, method=method or ("POST" if data is not None else "GET"))
        try:
            response = urlopen(request, timeout=8)
        except HTTPError as error:
            response = error
        with response:
            body = response.read()
            self.assertIn("no-store", response.headers.get("Cache-Control", ""))
            return response.status, json.loads(body), response.headers

    def post(self, events):
        return self.request({"schema_version": 1, "events": events})

    def rows(self):
        with closing(sqlite3.connect(self.db)) as connection:
            return connection.execute("SELECT event_id,payload FROM events ORDER BY event_id").fetchall()

    def test_php_sources_lint(self):
        for path in SERVER.rglob("*.php"):
            with self.subTest(path=path.name):
                result = subprocess.run(self.php + ["-l", str(path)], capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_durable_ack_duplicate_and_key_order(self):
        item = event()
        status, result, _ = self.post([item])
        self.assertEqual(status, 200)
        self.assertEqual(result["accepted_event_ids"], [item["event_id"]])
        self.assertRegex(result["server_timestamp"], r"Z$")
        self.assertEqual(json.loads(self.rows()[0][1]), item)
        reordered = dict(reversed(list(item.items())))
        status, result, _ = self.post([reordered, reordered])
        self.assertEqual(status, 200)
        self.assertEqual(result["accepted_event_ids"], [item["event_id"]])
        self.assertEqual(len(self.rows()), 1)

    def test_real_client_event_roundtrip_preserves_unknown_firmware(self):
        from drone_service.diagnostics import Journal
        journal = Journal(self.root / "client", language="zh")
        item = journal.record("application_error", error=ValueError("Örnek 错误"))
        status, result, _ = self.post([item])
        self.assertEqual(status, 200, result)
        stored = json.loads(self.rows()[0][1])
        self.assertIn("installation_id", stored)
        self.assertIsNone(stored["installation_id"])
        self.assertIsNone(stored["firmware_version"])
        self.assertEqual(stored["firmware_status"], "unavailable")
        self.assertEqual(stored["error"]["message"], item["error"]["message"])

    def test_identifier_conflict_rolls_back_entire_batch(self):
        original = event()
        self.assertEqual(self.post([original])[0], 200)
        changed = {**original, "status": "success"}
        self.assertEqual(self.post([event(), changed])[0], 409)
        self.assertEqual(self.rows(), [(original["event_id"], self.rows()[0][1])])
        self.assertEqual(json.loads(self.rows()[0][1])["status"], "unverified")

    def test_unknown_sensitive_fields_rejected_recursively_without_partial_insert(self):
        base = event(error={"type": "ValueError", "message": "sample", "stack": [{"file": "example.py", "function": "sample", "line": 3}]})
        variants = []
        for target in ["event", "error", "frame", "summary"]:
            item = copy.deepcopy(base)
            destination = item if target == "event" else item["error"] if target == "error" else item["error"]["stack"][0] if target == "frame" else item["summary"]
            destination["serial_number"] = "SYNTHETIC-NOT-A-DEVICE"
            variants.append(item)
        for item in variants:
            with self.subTest(item=item):
                self.assertEqual(self.post([event(), item])[0], 422)
        self.assertFalse(self.db.exists(), "Validation must precede database writes")

    def test_invalid_types_timestamps_uuid_paths_and_lengths_rejected(self):
        variants = [event(event_id="not-a-uuid"), event(session_id=None), event(duration_ms=-1),
                    event(timestamp="2026-02-31T00:00:00Z"), event(model_code={"serial": "synthetic"}),
                    event(model_name="x" * 641), event(summary={"ok": "true"}), event(summary={"parameter_count": -1}),
                    event(error={"type": "Error", "message": "sample", "stack": [{"file": "C:\\private\\sample.py", "function": "f", "line": 2}]})]
        for item in variants:
            with self.subTest(item=item):
                self.assertEqual(self.post([item])[0], 422)
        self.assertFalse(self.db.exists())

    def test_body_batch_json_and_method_limits(self):
        self.assertEqual(self.request(raw=b"{" + b" " * 131072)[0], 413)
        self.assertEqual(self.post([event() for _ in range(101)])[0], 422)
        self.assertEqual(self.post([])[0], 422)
        self.assertEqual(self.request(raw=b"{")[0], 400)
        self.assertEqual(self.request(raw=b"{}", content_type="text/plain")[0], 415)
        self.assertEqual(self.request(method="DELETE")[0], 405)
        self.assertEqual(self.request({"schema_version": 1, "events": [event()], "token": "secret"})[0], 422)

    def test_admin_authentication_summary_and_evidence_filters(self):
        failure = event(status="failed", firmware_version="01.02.0300", firmware_status="read",
                        error={"type": "TimeoutError", "message": "No response", "stack": []})
        self.assertEqual(self.post([failure, event(model_code="WA140", profile_id="mini-4-pro")])[0], 200)
        self.assertEqual(self.request()[0], 401)
        self.assertEqual(self.request(query="?admin_token=" + self.config["admin_token"])[0], 401)
        self.assertEqual(self.request(headers={"Authorization": "Bearer wrong"})[0], 401)
        status, result, _ = self.request(query="?model_code=WM162&firmware_version=01.02.0300&error_type=TimeoutError", admin=True)
        self.assertEqual(status, 200)
        self.assertEqual(result["report_count"], 1)
        self.assertEqual(result["evidence"], "unverified_client_reports")
        self.assertEqual(result["groups"][0]["error_type"], "TimeoutError")
        status, result, _ = self.request(query="?view=events&model_code=WM162&limit=1", admin=True)
        self.assertEqual(status, 200)
        self.assertEqual(result["events"][0]["event"], failure)
        self.assertIn("received_at", result["events"][0])
        self.assertEqual(self.request(query="?limit=101", admin=True)[0], 400)
        self.assertEqual(self.request(query="?sql=ignored", admin=True)[0], 400)
        self.assertEqual(self.request(query="?model_code=%27%20OR%201%3D1--", admin=True)[1]["report_count"], 0)

    def test_rate_limit_stores_only_hashed_direct_peer(self):
        self.config["rate_requests"] = 2
        self.write_config()
        for _ in range(2):
            self.assertEqual(self.post([event()])[0], 200)
        status, result, headers = self.request({"schema_version": 1, "events": [event()]}, headers={"X-Forwarded-For": "198.51.100.9"})
        self.assertEqual(status, 429)
        self.assertEqual(result["error"], "rate_limited")
        self.assertTrue(headers["Retry-After"])
        with closing(sqlite3.connect(self.db)) as connection:
            hashes = connection.execute("SELECT peer_hash,requests FROM rate_limits").fetchall()
        self.assertEqual(len(hashes), 1)
        self.assertRegex(hashes[0][0], r"^[a-f0-9]{64}$")
        self.assertEqual(hashes[0][1], 2)
        self.assertNotIn(b"127.0.0.1", self.db.read_bytes())
        self.assertNotIn(b"198.51.100.9", self.db.read_bytes())

    def test_event_rate_cap_rejects_whole_batch(self):
        self.config["rate_events"] = 2
        self.write_config()
        self.assertEqual(self.post([event(), event(), event()])[0], 429)
        self.assertEqual(self.rows(), [])

    def test_retention_uses_server_time_and_cleanup_works_without_traffic(self):
        old, current = event(timestamp="2000-01-01T00:00:00Z"), event()
        self.assertEqual(self.post([old, current])[0], 200)
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("UPDATE events SET received_at=? WHERE event_id=?", (int(time.time()) - 31 * 86400, old["event_id"]))
            connection.commit()
        result = subprocess.run(self.php + [str(SERVER / "bin" / "cleanup.php"), str(self.config_file), str(self.public)], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"deleted_events": 1})
        self.assertEqual(self.rows()[0][0], current["event_id"])

    def test_public_database_and_placeholder_secret_fail_closed(self):
        self.config["database_path"] = str(self.public / "leak.sqlite")
        self.write_config()
        status, result, _ = self.post([event()])
        self.assertEqual((status, result), (503, {"error": "receiver_unavailable"}))
        self.assertFalse((self.public / "leak.sqlite").exists())
        self.config["database_path"] = str(self.db)
        self.config["admin_token"] = "REPLACE_WITH_RANDOM_ADMIN_TOKEN_123456"
        self.write_config()
        self.assertEqual(self.post([event()])[0], 503)
        self.assertFalse(self.db.exists())

    def test_storage_capacity_no_ack_or_partial_insert(self):
        self.config["max_stored_events"] = 100
        self.write_config()
        accepted = [event() for _ in range(100)]
        self.assertEqual(self.post(accepted)[0], 200)
        status, result, _ = self.post([event()])
        self.assertEqual((status, result), (503, {"error": "receiver_capacity"}))
        self.assertNotIn("accepted_event_ids", result)
        self.assertEqual(len(self.rows()), 100)
        self.assertEqual(self.post([accepted[0]])[0], 200)

    def test_registration_ack_heartbeat_and_joined_error_evidence(self):
        item = registration(computer_name="电脑-TEST", country="中国", city="北京")
        status, result, _ = self.request({"schema_version": 1, "registration": item})
        self.assertEqual(status, 200, result)
        self.assertEqual(result["installation_id"], item["installation_id"])
        self.assertIs(result["accepted"], True)
        self.assertEqual(result["schema_version"], 1)
        first = int(time.time()) - 3600
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("UPDATE installations SET first_seen=?,last_seen=?", (first, first))
            connection.commit()
        self.assertEqual(self.request({"schema_version": 1, "registration": item})[0], 200)
        with closing(sqlite3.connect(self.db)) as connection:
            row = connection.execute("SELECT first_seen,last_seen FROM installations").fetchone()
        self.assertEqual(row[0], first)
        self.assertGreater(row[1], first)
        failure = event(installation_id=item["installation_id"], status="failed", error={"type": "TimeoutError", "message": "No reply", "stack": []})
        self.assertEqual(self.post([failure, event(installation_id=item["installation_id"])])[0], 200)
        from urllib.parse import urlencode
        query = "?" + urlencode({"country": item["country"], "city": item["city"], "model_code": "WM162"})
        status, report, _ = self.request(query=query, admin=True)
        self.assertEqual(status, 200, report)
        for key, expected in {"report_count": 2, "failed_reports": 1, "unverified_reports": 1,
                              "installation_count": 1, "active_24h": 1, "country_count": 1}.items():
            self.assertEqual(report[key], expected, key)
        status, logs, _ = self.request(query=query + "&view=events&status=failed", admin=True)
        self.assertEqual(status, 200)
        self.assertEqual(logs["events"][0]["event"], failure)
        self.assertEqual(logs["events"][0]["computer_name"], item["computer_name"])
        self.assertEqual(logs["events"][0]["country"], item["country"])
        status, installs, _ = self.request(query=query + "&view=installations", admin=True)
        self.assertEqual(status, 200)
        self.assertTrue(installs["installations"][0]["active_24h"])
        self.assertRegex(installs["installations"][0]["first_seen"], "Z$")
        self.assertEqual(self.request(query=query + "&view=installations")[0], 401)

    def test_registration_validation_unknown_fields_mixed_payload_and_unicode_limits(self):
        for item in [registration(installation_id="invalid"), registration(computer_name="字" * 121),
                     registration(country="a" * 81), registration(city="x" * 121),
                     registration(location_source="ip"), registration(latitude=41), registration(serial="SYNTHETIC")]:
            with self.subTest(item=item):
                self.assertEqual(self.request({"schema_version": 1, "registration": item})[0], 422)
        self.assertEqual(self.request({"schema_version": 1, "registration": registration(), "events": [event()]})[0], 422)
        valid = registration(computer_name="字" * 120)
        self.assertEqual(self.request({"schema_version": 1, "registration": valid})[0], 200)
        self.assertEqual(self.post([event(installation_id="invalid")])[0], 422)

    def test_active_window_separate_from_registration_and_event_retention(self):
        active, inactive, expired = registration(), registration(country="Germany"), registration()
        for item in [active, inactive, expired]:
            self.assertEqual(self.request({"schema_version": 1, "registration": item})[0], 200)
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("UPDATE installations SET last_seen=? WHERE installation_id=?", (int(time.time()) - 2 * 86400, inactive["installation_id"]))
            connection.execute("UPDATE installations SET last_seen=? WHERE installation_id=?", (int(time.time()) - 91 * 86400, expired["installation_id"]))
            connection.commit()
        self.assertEqual(self.post([event(installation_id=expired["installation_id"])])[0], 200)
        status, result, _ = self.request(admin=True)
        self.assertEqual(status, 200)
        self.assertEqual(result["active_24h"], 1)
        self.assertEqual(result["installation_count"], 2)
        self.assertEqual(result["country_count"], 2)
        self.assertEqual(result["report_count"], 1)
        _, logs, _ = self.request(query="?view=events", admin=True)
        self.assertIsNone(logs["events"][0]["computer_name"])
        self.assertIsNone(logs["events"][0]["country"])

    def test_registration_shares_rate_limit_without_raw_ip_or_claimed_seen_time(self):
        self.config["rate_requests"] = 1
        self.write_config()
        self.assertEqual(self.request({"schema_version": 1, "registration": registration(last_seen="2026-01-01T00:00:00Z")})[0], 422)
        self.assertEqual(self.request({"schema_version": 1, "registration": registration()})[0], 200)
        self.assertEqual(self.post([event()])[0], 429)
        self.assertEqual(self.rows(), [])

    def test_admin_script_syntax_and_five_language_key_parity(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node is required for administrator JavaScript syntax/translation validation")
        script = SERVER / "public" / "admin.js"
        result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = subprocess.run([node, "-e", "const fs=require('fs'),vm=require('vm');const source=fs.readFileSync(process.argv[1],'utf8').split('let language =')[0];process.stdout.write(vm.runInNewContext(source+'JSON.stringify(words)'));", str(script)], capture_output=True, text=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        translations = json.loads(result.stdout)
        self.assertEqual(set(translations), {"en", "tr", "zh", "hi", "ar"})
        for language, values in translations.items():
            self.assertEqual(set(values), set(translations["en"]), language)
            self.assertTrue(all(isinstance(value, str) and value for value in values.values()), language)

    def test_admin_language_change_translates_existing_notices_without_requests(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node is required for administrator notice translation regression test")
        harness = r"""
const fs=require('fs'),vm=require('vm');
const elements=new Map(); let requests=0;
function element(id) {
  if(!elements.has(id)) elements.set(id,{textContent:'',value:'',listeners:{},replaceChildren(){},addEventListener(name,fn){this.listeners[name]=fn;}});
  return elements.get(id);
}
const context={document:{documentElement:{},getElementById:element,querySelectorAll:()=>[]},fetch:()=>{requests++;throw Error('unexpected network');}};
const source=fs.readFileSync(process.argv[1],'utf8');
vm.runInNewContext(source+`
notice('loaded','2026-12-06T12:00:00Z');
byId('language').listeners.change({target:{value:'ar'}});
globalThis.loaded=byId('notice').textContent;
notice('unauthorized');
byId('language').listeners.change({target:{value:'en'}});
globalThis.unauthorized=byId('notice').textContent;
notice('disconnected');
byId('language').listeners.change({target:{value:'tr'}});
globalThis.disconnected=byId('notice').textContent;
`,context);
process.stdout.write(JSON.stringify({loaded:context.loaded,unauthorized:context.unauthorized,disconnected:context.disconnected,requests}));
"""
        result = subprocess.run([node, "-e", harness, str(SERVER / "public" / "admin.js")], capture_output=True, text=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        observed = json.loads(result.stdout)
        self.assertEqual(observed["loaded"], "تم التحميل · 2026-12-06T12:00:00Z")
        self.assertEqual(observed["unauthorized"], "The administrator token was rejected.")
        self.assertEqual(observed["disconnected"], "Bağlantı kesildi; görüntülenen kayıtlar temizlendi.")
        self.assertEqual(observed["requests"], 0)


if __name__ == "__main__":
    unittest.main()
