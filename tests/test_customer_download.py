"""Local PHP-CGI download-route checks; never contact GitHub or a live host.

Use OSDSS_PHP_BINARY and, optionally, OSDSS_PHP_CGI_BINARY for portable PHP.
Apache rewriting is checked as configuration, not claimed as a live server test.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest

from drone_service.application_updates import CUSTOMER_DOWNLOAD_URL
from drone_service.diagnostics import APP_VERSION

ROOT = Path(__file__).resolve().parents[1]
ROUTE = ROOT / "server/download"
TARGET = f"https://github.com/aytacengin/OSDSS/releases/download/v{APP_VERSION}/customer.exe"


class DownloadRewriteTests(unittest.TestCase):
    def test_rewrite_is_limited_to_the_named_download_without_path_suffixes(self):
        rules = [line.split() for line in (ROUTE / ".htaccess").read_text().splitlines()
                 if line.startswith("RewriteRule ")]
        self.assertEqual(len(rules), 1)
        _, expression, destination, flags = rules[0]
        self.assertEqual(destination, "customer.php")
        self.assertIn("L", flags)
        self.assertEqual(CUSTOMER_DOWNLOAD_URL, "https://djiservicetool.com/api/download/customer.exe")
        for path, matches in (("customer.exe", True), ("customerXexe", False), ("other.exe", False),
                              ("customer.php", False), ("customer.exe/more", False),
                              ("nested/customer.exe", False)):
            with self.subTest(path=path):
                self.assertEqual(bool(re.search(expression, path)), matches)


class CustomerDownloadPhpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        binary = os.environ.get("OSDSS_PHP_BINARY") or shutil.which("php")
        cgi = os.environ.get("OSDSS_PHP_CGI_BINARY") or shutil.which("php-cgi")
        if not cgi and binary:
            sibling = Path(binary).with_name("php-cgi.exe" if os.name == "nt" else "php-cgi")
            if sibling.is_file():
                cgi = str(sibling)
        if not binary or not cgi:
            raise unittest.SkipTest("PHP CLI and PHP-CGI are required for the local download-route tests")
        cls.php, cls.cgi = binary, cgi
        lint = subprocess.run([binary, "-n", "-l", str(ROUTE / "customer.php")],
                              capture_output=True, timeout=15)
        if lint.returncode:
            raise RuntimeError("Download PHP syntax validation failed: " + lint.stderr.decode(errors="replace"))

    def request(self, method, query="", host="djiservicetool.com"):
        environment = {key: value for key, value in os.environ.items()
                       if key not in {"PHP_VALUE", "PHP_ADMIN_VALUE", "CONTENT_LENGTH", "CONTENT_TYPE"}}
        environment.update({
            "GATEWAY_INTERFACE": "CGI/1.1", "REDIRECT_STATUS": "200",
            "SERVER_PROTOCOL": "HTTP/1.1", "SERVER_NAME": host, "HTTP_HOST": host,
            "SCRIPT_FILENAME": str(ROUTE / "customer.php"), "SCRIPT_NAME": "/api/download/customer.php",
            "REQUEST_URI": "/api/download/customer.exe" + ("?" + query if query else ""),
            "REQUEST_METHOD": method, "QUERY_STRING": query, "CONTENT_LENGTH": "0",
        })
        response = subprocess.run([self.cgi, "-n", "-d", "cgi.force_redirect=0"],
                                  input=b"", capture_output=True, env=environment, timeout=15,
                                  creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.assertEqual(response.returncode, 0, response.stderr.decode(errors="replace"))
        header, separator, body = response.stdout.partition(b"\r\n\r\n")
        if not separator:
            header, separator, body = response.stdout.partition(b"\n\n")
        self.assertTrue(separator, response.stdout.decode(errors="replace"))
        headers = {}
        for line in header.decode("utf-8").splitlines():
            key, value = line.split(":", 1)
            headers[key.lower()] = value.strip()
        return headers, body

    def test_get_and_head_redirect_to_the_pinned_customer_executable(self):
        for method in ("GET", "HEAD"):
            with self.subTest(method=method):
                headers, body = self.request(method)
                self.assertTrue(headers["status"].startswith("302"))
                self.assertEqual(headers["location"], TARGET)
                self.assertEqual(headers["cache-control"], "no-store")
                self.assertEqual(body, b"")

    def test_query_and_host_cannot_select_another_destination_or_version(self):
        headers, _ = self.request("GET", "url=https%3A%2F%2Fother.invalid%2Ffile.exe&version=99.9.9&v=99.9.9",
                                  host="other.invalid")
        self.assertEqual(headers["location"], TARGET)

    def test_write_and_other_methods_are_rejected_without_a_redirect(self):
        for method in ("POST", "PUT", "DELETE", "PATCH", "OPTIONS", "TRACE"):
            with self.subTest(method=method):
                headers, _ = self.request(method)
                self.assertTrue(headers["status"].startswith("405"))
                self.assertEqual(headers["allow"], "GET, HEAD")
                self.assertNotIn("location", headers)


if __name__ == "__main__":
    unittest.main()
