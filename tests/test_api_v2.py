"""V2 真实 HTTP 检查；全部变更仅发生于隔离夹具。"""
import copy
import http.client
import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("v2_server", PROJECT / "server.py")
demo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(demo)
IDS = ["haihai-lead", "haihai-product", "haihai-frontend", "haihai-backend", "haihai-qa"]


class ApiV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        (PROJECT / ".scratch").mkdir(exist_ok=True)
        cls.temp = tempfile.TemporaryDirectory(dir=PROJECT / ".scratch")
        cls.fixture = Path(cls.temp.name)
        (cls.fixture / "data").mkdir()
        (cls.fixture / "static" / "avatars").mkdir(parents=True)
        (cls.fixture / "static" / "member.html").write_text("<!doctype html><title>成员夹具</title>", encoding="utf-8")
        for member_id in IDS:
            (cls.fixture / "static" / "avatars" / (member_id + ".svg")).write_text('<svg xmlns="http://www.w3.org/2000/svg"></svg>', encoding="utf-8")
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

    def setUp(self):
        source = PROJECT / "data" / "site.json"
        self.data = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {}
        self.save(self.data)

    def save(self, data):
        (self.fixture / "data" / "site.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def request(self, path, method="GET"):
        connection = http.client.HTTPConnection(*self.httpd.server_address, timeout=5)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def payload(self, path, status=200):
        actual, headers, body = self.request(path)
        self.assertEqual(actual, status)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(int(headers["Content-Length"]), len(body))
        return json.loads(body)

    def test_published_examples(self):
        legacy = json.loads((PROJECT / "legacy-team.json").read_text(encoding="utf-8"))
        self.assertEqual(self.payload("/api/team"), legacy)
        examples = json.loads((PROJECT / "contract-examples.json").read_text(encoding="utf-8"))
        for endpoint in ("members", "workflow", "projects"):
            path = "/api/" + endpoint
            self.assertEqual(self.payload(path), examples["GET " + path])
        detail = examples["GET /api/members/{id}"]
        self.assertEqual(self.payload("/api/members/" + detail["member"]["id"]), detail)

    def test_members_contract_and_detail(self):
        members = self.payload("/api/members")["members"]
        self.assertEqual([member["id"] for member in members], IDS)
        self.assertEqual([member["personality"] for member in members], ["重证据复验", "重可观察验收", "重无障碍", "重接口兼容", "重独立复现"])
        for member, legacy in zip(members, demo.TEAM["members"]):
            for field in ("id", "name", "role", "responsibility"):
                self.assertEqual(member[field], legacy[field])
            self.assertEqual(member["avatar"], "/static/avatars/" + member["id"] + ".svg")
            self.assertEqual(member["detailUrl"], "/members/" + member["id"])
            self.assertTrue(member["avatarAlt"])
            self.assertTrue(member["capabilities"])
            self.assertTrue(member["collaborations"])
            self.assertEqual(self.payload("/api/members/" + member["id"]), {"member": member})

    def test_workflow_contract(self):
        steps = self.payload("/api/workflow")["workflow"]
        self.assertEqual([step["order"] for step in steps], list(range(1, 6)))
        for step, legacy in zip(steps, demo.TEAM["workflow"]):
            for field in ("id", "title", "description"):
                self.assertEqual(step[field], legacy[field])
            self.assertTrue(step["participants"])
            self.assertTrue(set(step["participants"]) <= set(IDS))

    def test_projects_contract(self):
        projects = self.payload("/api/projects")["projects"]
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0]["id"], "agentteams-demo-site-v1")
        self.assertEqual(projects[0]["baselineCommit"], "b501fc4")
        self.assertEqual(projects[0]["baselineArchiveSha256"], "7991faefe355fb2cea69eaf6244c1af752938f60e6d65bf8b679710c88cb46a6")
        for field in ("title", "summary", "features", "evidence", "limitations"):
            self.assertTrue(projects[0][field])

    def test_head_query_and_encoded_id(self):
        paths = ["/api/members", "/api/workflow", "/api/projects", "/api/members/haihai-backend", "/api/members/nobody", "/api/members/bad_id"]
        for path in paths:
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(self.request(path + "?refresh=1")[::2], (status, body))
                head_status, head_headers, head_body = self.request(path, "HEAD")
                self.assertEqual(head_status, status)
                self.assertEqual(head_headers["Content-Length"], headers["Content-Length"])
                self.assertEqual(head_body, b"")
        self.assertEqual(self.payload("/api/members/%68aihai-backend"), self.payload("/api/members/haihai-backend"))

    def test_invalid_and_unknown_ids(self):
        for member_id in ("", "bad_id", "a" * 65, "%2e%2e", "%2F", "%5c", "%00", "%20", "%E4%B8%AD", "%", "%GG", "%FF", "%252e"):
            with self.subTest(member_id=member_id):
                self.assertEqual(self.payload("/api/members/" + member_id, 400), {"error": {"code": "invalid_member_id", "message": "成员标识无效。"}})
        for member_id in ("nobody", "a" * 64):
            self.assertEqual(self.payload("/api/members/" + member_id, 404)["error"]["code"], "member_not_found")
        for path in ("/api/members/a/b", "/api/workflow/", "/unknown"):
            self.assertEqual(self.payload(path, 404)["error"]["code"], "not_found")

    def test_empty_lists(self):
        self.save({"members": [], "workflow": [], "projects": []})
        for key in ("members", "workflow", "projects"):
            self.assertEqual(self.payload("/api/" + key), {key: []})
        self.assertEqual(self.payload("/api/members/haihai-lead", 404)["error"]["code"], "member_not_found")

    def test_data_failures_are_500(self):
        target = self.fixture / "data" / "site.json"
        for content in ("{broken", "null", "{}", '{"members": {}, "workflow": [], "projects": []}'):
            target.write_text(content, encoding="utf-8")
            for path in ("/api/members", "/api/members/haihai-lead", "/api/workflow", "/api/projects"):
                with self.subTest(content=content, path=path):
                    self.assertEqual(self.payload(path, 500), {"error": {"code": "internal_error", "message": "信息暂时不可用。"}})
        target.unlink()
        self.assertEqual(self.payload("/api/members", 500)["error"]["code"], "internal_error")
        self.assertEqual(self.request("/api/team")[0], 200)

    def test_missing_required_fields_are_500(self):
        self.assertIn("members", self.data)
        for section, field in (("members", "avatarAlt"), ("workflow", "participants"), ("projects", "summary")):
            invalid = copy.deepcopy(self.data)
            del invalid[section][0][field]
            self.save(invalid)
            self.assertEqual(self.request("/api/" + section)[0], 500)

    def test_serialization_failure(self):
        self.assertEqual(self.request("/api/members")[0], 200)
        with patch.object(demo.json, "dumps", side_effect=[TypeError("private-path"), '{"error":{"code":"internal_error","message":"信息暂时不可用。"}}']):
            status, headers, body = self.request("/api/members")
        self.assertEqual(status, 500)
        self.assertNotIn(b"private-path", body)

    def test_read_only(self):
        before = (self.fixture / "data" / "site.json").read_bytes()
        for path in ("/api/team", "/api/members", "/api/members/haihai-lead", "/api/workflow", "/api/projects"):
            for method in ("POST", "PUT", "PATCH", "DELETE", "OPTIONS"):
                with self.subTest(path=path, method=method):
                    status, headers, body = self.request(path, method)
                    self.assertEqual(status, 405)
                    self.assertEqual(headers["Allow"], "GET, HEAD")
                    self.assertEqual(json.loads(body), {"error": {"code": "method_not_allowed", "message": "该接口仅支持读取。"}})
        self.assertEqual((self.fixture / "data" / "site.json").read_bytes(), before)

    def test_detail_shell_and_avatars(self):
        for member_id in IDS + ["nobody", "bad_id", "%2e%2e", ""]:
            path = "/members/" + member_id
            status, headers, body = self.request(path)
            self.assertEqual(status, 200)
            self.assertIn("text/html", headers["Content-Type"])
            self.assertEqual(self.request(path, "HEAD")[2], b"")
        for member_id in IDS:
            status, headers, body = self.request("/static/avatars/" + member_id + ".svg")
            self.assertEqual(status, 200)
            self.assertIn("image/svg+xml", headers["Content-Type"])
        self.assertEqual(self.request("/static/member.html")[0], 200)

    def test_private_and_multisegment_paths(self):
        for path in ("/members/a/b", "/data/site.json", "/tests/test_api_v2.py", "/static/avatars/nobody.svg", "/static/avatars/../app.js", "/static/avatars/%2e%2e/app.js", "/static/avatars/%00.svg", "/static/avatars/%252e%252e.svg"):
            with self.subTest(path=path):
                self.assertEqual(self.request(path)[0], 404)

    def test_new_static_symlink_and_missing(self):
        target = self.fixture / "static" / "member.html"
        original = target.read_bytes()
        target.unlink()
        try:
            self.assertEqual(self.request("/members/haihai-lead")[0], 404)
            try:
                target.symlink_to(self.fixture / "data" / "site.json")
            except OSError as error:
                if getattr(error, "winerror", None) == 1314:
                    self.skipTest("当前 Windows 用户没有创建符号链接的权限")
                raise
            self.assertEqual(self.request("/members/haihai-lead")[0], 404)
        finally:
            target.unlink(missing_ok=True)
            target.write_bytes(original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
