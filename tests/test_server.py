"""真实 HTTP 后端检查；静态夹具仅用于验证资源路由。"""

import contextlib
import http.client
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch


PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("demo_server", PROJECT / "server.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        scratch = PROJECT / ".scratch"
        scratch.mkdir(exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(dir=scratch)
        cls.fixture = Path(cls.temp.name)
        (cls.fixture / "static").mkdir()
        for filename, text in [("index.html", "<!doctype html><title>测试</title>"), ("styles.css", "body {}"), ("app.js", "'use strict';")]:
            (cls.fixture / "static" / filename).write_text(text, encoding="utf-8")
        (cls.fixture / "private.txt").write_text("fixture-private", encoding="utf-8")
        cls.original_root = demo.ROOT
        demo.ROOT = cls.fixture
        cls.httpd = demo.LocalHTTPServer(("127.0.0.1", 0), demo.Handler)
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()
        demo.ROOT = cls.original_root
        cls.temp.cleanup()

    def request(self, method="GET", path="/api/team", body=None):
        connection = http.client.HTTPConnection(*self.httpd.server_address, timeout=5)
        try:
            connection.request(method, path, body)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_contract(self):
        status, headers, body = self.request()
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(int(headers["Content-Length"]), len(body))
        team = json.loads(body)
        self.assertEqual(team["name"], "haihai-dev-team")
        expected = ["haihai-lead", "haihai-product", "haihai-frontend", "haihai-backend", "haihai-qa"]
        self.assertEqual([member["id"] for member in team["members"]], expected)
        self.assertEqual([member["name"] for member in team["members"]], expected)
        self.assertEqual([member["role"] for member in team["members"]], ["技术负责人", "产品", "前端", "后端", "独立质量验证"])
        self.assertEqual(len(set(expected)), len(team["members"]))
        self.assertEqual([step["id"] for step in team["workflow"]], ["define", "develop", "integrate", "qa", "accept"])
        self.assertEqual([step["title"] for step in team["workflow"]], ["产品定义", "前后端开发", "集成", "独立 QA", "Leader 验收"])
        for member in team["members"]:
            for field in ("id", "name", "role", "responsibility"):
                self.assertIsInstance(member[field], str)
                self.assertTrue(member[field])
        for step in team["workflow"]:
            for field in ("id", "title", "description"):
                self.assertIsInstance(step[field], str)
                self.assertTrue(step[field])
        self.assertTrue(team["description"])

    def test_read_only(self):
        before = self.request()[2]
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                status, headers, body = self.request(method, body='{"name":"changed"}')
                self.assertEqual(status, 405)
                self.assertEqual(headers["Allow"], "GET, HEAD")
                self.assertEqual(json.loads(body), {"error": {"code": "method_not_allowed", "message": "该接口仅支持读取。"}})
        self.assertEqual(self.request()[2], before)

    def test_head_and_query(self):
        for path in ("/api/team", "/", "/static/styles.css", "/static/app.js", "/missing"):
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path)
                head_status, head_headers, head_body = self.request("HEAD", path)
                self.assertEqual(head_status, status)
                self.assertEqual(head_headers["Content-Length"], headers["Content-Length"])
                self.assertEqual(head_body, b"")
        self.assertEqual(self.request(path="/api/team?refresh=1")[0], 200)

    def test_static_and_missing(self):
        for path, mime in [("/", "text/html"), ("/static/styles.css", "text/css"), ("/static/app.js", "javascript")]:
            with self.subTest(path=path):
                status, headers, body = self.request(path=path)
                self.assertEqual(status, 200)
                self.assertIn(mime, headers["Content-Type"])
                self.assertTrue(body)
        for path in ("/missing", "/static/", "/api/unknown", "/server.py"):
            self.assertEqual(self.request(path=path)[0], 404)
        index = self.fixture / "static" / "index.html"
        index.rename(index.with_suffix(".saved"))
        try:
            self.assertEqual(self.request(path="/")[0], 404)
        finally:
            index.with_suffix(".saved").rename(index)

    def test_traversal(self):
        for path in ("/../private.txt", "/static/../private.txt", "/static/%2e%2e/private.txt", "/static/%252e%252e/private.txt", "/static/..%2fprivate.txt", "/static/..%5cprivate.txt", "/static/%00index.html"):
            with self.subTest(path=path):
                status, headers, body = self.request(path=path)
                self.assertEqual(status, 404)
                self.assertNotIn(b"fixture-private", body)

    def test_static_symlink(self):
        script = self.fixture / "static" / "app.js"
        original = script.read_bytes()
        script.unlink()
        try:
            try:
                script.symlink_to(self.fixture / "private.txt")
            except OSError as error:
                if getattr(error, "winerror", None) == 1314:
                    self.skipTest("当前 Windows 用户没有创建符号链接的权限")
                raise
            self.assertEqual(self.request(path="/static/app.js")[0], 404)
        finally:
            script.unlink(missing_ok=True)
            script.write_bytes(original)

    def test_internal_error(self):
        with patch.object(demo, "TEAM", object()):
            status, headers, body = self.request()
        self.assertEqual(status, 500)
        self.assertEqual(json.loads(body), {"error": {"code": "internal_error", "message": "团队信息暂时不可用。"}})
        self.assertNotIn(str(PROJECT).encode(), body)

    def test_cli_and_binding(self):
        self.assertEqual(self.httpd.server_address[0], "127.0.0.1")
        for value in ("0", "65536", "oops", "-1"):
            result = subprocess.run([sys.executable, "-B", str(PROJECT / "server.py"), "--port", value], capture_output=True, text=True, timeout=5, cwd=self.fixture)
            self.assertEqual(result.returncode, 2)
            self.assertIn("1–65535", result.stderr)
        result = subprocess.run([sys.executable, "-B", str(PROJECT / "server.py"), "--port", str(self.httpd.server_address[1])], capture_output=True, text=True, timeout=5, cwd=self.fixture)
        self.assertEqual(result.returncode, 1)
        self.assertIn("启动失败", result.stderr)
        for port in ("1", "8000", "65535"):
            self.assertEqual(demo.port_number(port), int(port))


if __name__ == "__main__":
    unittest.main(verbosity=2)
