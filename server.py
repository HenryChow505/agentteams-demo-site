"""本机团队介绍站点：仅使用 Python 标准库。"""

import argparse
import json
import mimetypes
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent
TEAM = {
    "name": "haihai-dev-team",
    "description": "一支从需求定义到独立验证、共同交付的开发团队。",
    "members": [
        {"id": "haihai-lead", "name": "haihai-lead", "role": "技术负责人", "responsibility": "统筹分工、集成决策与最终验收。"},
        {"id": "haihai-product", "name": "haihai-product", "role": "产品", "responsibility": "定义需求、信息结构、页面文案与验收标准。"},
        {"id": "haihai-frontend", "name": "haihai-frontend", "role": "前端", "responsibility": "实现中文页面、响应式布局与接口交互。"},
        {"id": "haihai-backend", "name": "haihai-backend", "role": "后端", "responsibility": "提供本机服务、只读接口与静态资源服务。"},
        {"id": "haihai-qa", "name": "haihai-qa", "role": "独立质量验证", "responsibility": "独立检查功能、适配与失败场景，记录实际结果。"},
    ],
    "workflow": [
        {"id": "define", "title": "产品定义", "description": "明确首版内容、接口契约与可验证的验收标准。"},
        {"id": "develop", "title": "前后端开发", "description": "前端与后端依据同一契约并行实现。"},
        {"id": "integrate", "title": "集成", "description": "合并页面与服务，核对接口并完成本机联调。"},
        {"id": "qa", "title": "独立 QA", "description": "独立验证正常、错误与移动端场景。"},
        {"id": "accept", "title": "Leader 验收", "description": "技术负责人依据交付物与真实测试记录做最终验收。"},
    ],
}
STATIC_ROUTES = {
    "/": "index.html",
    "/static/index.html": "index.html",
    "/static/styles.css": "styles.css",
    "/static/app.js": "app.js",
    "/static/member.html": "member.html",
}


MEMBER_IDS = tuple(member["id"] for member in TEAM["members"])
for member_id in MEMBER_IDS:
    STATIC_ROUTES["/static/avatars/" + member_id + ".svg"] = "avatars/" + member_id + ".svg"
API_LISTS = {"/api/members": "members", "/api/workflow": "workflow", "/api/projects": "projects"}


def require_text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Invalid content text")


def require_text_list(value, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError("Invalid content list")
    for item in value:
        require_text(item)


def site_member_ids(members):
    member_ids = set()
    for member in members:
        if not isinstance(member, dict):
            raise ValueError("Invalid member")
        member_id = member["id"]
        if not isinstance(member_id, str) or member_id not in MEMBER_IDS or member_id in member_ids:
            raise ValueError("Invalid member identity")
        member_ids.add(member_id)
    return member_ids


def validate_members(members, member_ids):
    seen = set()
    for member in members:
        if not isinstance(member, dict):
            raise ValueError("Invalid member")
        for field in ("id", "name", "role", "responsibility", "personality", "avatar", "avatarAlt", "detailUrl"):
            require_text(member[field])
        member_id = member["id"]
        if member_id not in MEMBER_IDS or member_id in seen or member["name"] != member_id:
            raise ValueError("Invalid member identity")
        seen.add(member_id)
        if member["avatar"] != "/static/avatars/" + member_id + ".svg" or member["detailUrl"] != "/members/" + member_id:
            raise ValueError("Invalid member link")
        require_text_list(member["capabilities"], nonempty=True)
        relations = member["collaborations"]
        if not isinstance(relations, list) or not relations:
            raise ValueError("Invalid collaborations")
        related = set()
        for relation in relations:
            if not isinstance(relation, dict):
                raise ValueError("Invalid collaboration")
            target = relation["memberId"]
            if target not in member_ids or target == member_id or target in related:
                raise ValueError("Invalid collaboration target")
            related.add(target)
            require_text(relation["description"])


def validate_workflow(workflow, member_ids):
    seen = set()
    for step in workflow:
        if not isinstance(step, dict):
            raise ValueError("Invalid workflow")
        for field in ("id", "title", "description"):
            require_text(step[field])
        order = step["order"]
        if type(order) is not int or not 1 <= order <= 5 or order in seen:
            raise ValueError("Invalid workflow order")
        seen.add(order)
        require_text_list(step["participants"], nonempty=True)
        if any(member_id not in member_ids for member_id in step["participants"]):
            raise ValueError("Invalid participant")


def validate_projects(projects):
    for project in projects:
        if not isinstance(project, dict):
            raise ValueError("Invalid project")
        for field in ("id", "title", "summary", "baselineCommit", "baselineArchiveSha256"):
            require_text(project[field])
        for field in ("features", "evidence", "limitations"):
            require_text_list(project[field])


def load_site(section=None):
    data = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or any(not isinstance(data.get(key), list) for key in API_LISTS.values()):
        raise ValueError("Invalid content sections")
    if section in (None, "members", "workflow"):
        member_ids = site_member_ids(data["members"])
        if section in (None, "members"):
            validate_members(data["members"], member_ids)
        if section in (None, "workflow"):
            validate_workflow(data["workflow"], member_ids)
    if section in (None, "projects"):
        validate_projects(data["projects"])
    return data


def decode_member_id(raw):
    if re.search(r"%(?![0-9a-fA-F]{2})", raw):
        return None
    try:
        member_id = unquote(raw, encoding="utf-8", errors="strict")
    except UnicodeDecodeError:
        return None
    return member_id if re.fullmatch(r"[a-z0-9-]{1,64}", member_id, flags=re.ASCII) else None


class LocalHTTPServer(ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR can let two listeners bind the same port.
    allow_reuse_address = sys.platform != "win32"


class Handler(BaseHTTPRequestHandler):
    server_version = "TeamDemo/2.0"
    sys_version = ""

    def respond(self, status, body, content_type, allow=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if allow:
            self.send_header("Allow", allow)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def json_response(self, status, value, allow=None):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.respond(status, body, "application/json; charset=utf-8", allow)

    def route_path(self):
        try:
            return urlsplit(self.path).path
        except ValueError:
            return None

    def do_GET(self):
        path = self.route_path()
        if path == "/api/team":
            try:
                body = json.dumps(TEAM, ensure_ascii=False).encode("utf-8")
            except Exception:
                self.json_response(500, {"error": {"code": "internal_error", "message": "团队信息暂时不可用。"}})
                return
            self.respond(200, body, "application/json; charset=utf-8")
            return
        member_route = path is not None and path.startswith("/api/members/") and "/" not in path[len("/api/members/"):]
        if path in API_LISTS or member_route:
            member_id = None
            if member_route:
                member_id = decode_member_id(path[len("/api/members/"):])
                if member_id is None:
                    self.json_response(400, {"error": {"code": "invalid_member_id", "message": "成员标识无效。"}})
                    return
            try:
                section = "members" if member_route else API_LISTS[path]
                data = load_site(section)
                if member_route:
                    member = next((item for item in data["members"] if item["id"] == member_id), None)
                    if member is None:
                        self.json_response(404, {"error": {"code": "member_not_found", "message": "未找到这位成员。"}})
                        return
                    value = {"member": member}
                else:
                    key = API_LISTS[path]
                    value = {key: data[key]}
                body = json.dumps(value, ensure_ascii=False).encode("utf-8")
            except Exception:
                self.json_response(500, {"error": {"code": "internal_error", "message": "信息暂时不可用。"}})
                return
            self.respond(200, body, "application/json; charset=utf-8")
            return
        filename = STATIC_ROUTES.get(path)
        if path is not None and path.startswith("/members/") and "/" not in path[len("/members/"):]:
            filename = "member.html"
        if filename is not None:
            static_root = ROOT / "static"
            target = static_root / filename
            try:
                resolved = target.resolve()
                linked_parent = any(
                    parent.is_symlink()
                    for parent in target.parents
                    if parent != static_root and parent.is_relative_to(static_root)
                )
                if (static_root.is_symlink() or target.is_symlink() or linked_parent
                        or not resolved.is_relative_to(static_root.resolve())):
                    raise OSError("Invalid static target")
                body = resolved.read_bytes()
            except (OSError, RuntimeError):
                self.not_found()
                return
            content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
            self.respond(200, body, content_type + "; charset=utf-8")
            return
        self.not_found()

    def not_found(self):
        self.json_response(404, {"error": {"code": "not_found", "message": "未找到请求的资源。"}})

    def do_HEAD(self):
        self.do_GET()

    def reject_write(self):
        self.close_connection = True
        path = self.route_path()
        if path == "/api/team" or path in API_LISTS or (path is not None and path.startswith("/api/members/") and "/" not in path[len("/api/members/"):]):
            self.json_response(405, {"error": {"code": "method_not_allowed", "message": "该接口仅支持读取。"}}, "GET, HEAD")
        else:
            self.json_response(405, {"error": {"code": "method_not_allowed", "message": "该服务仅支持读取。"}}, "GET, HEAD")

    do_POST = reject_write
    do_PUT = reject_write
    do_PATCH = reject_write
    do_DELETE = reject_write
    do_OPTIONS = reject_write


def port_number(value):
    try:
        port = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("端口必须是 1–65535 的整数。") from error
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("端口必须是 1–65535 的整数。")
    return port


def main():
    parser = argparse.ArgumentParser(description="本机团队介绍网站（固定监听 127.0.0.1）")
    parser.add_argument("--port", type=port_number, default=8000, help="监听端口，默认 8000")
    args = parser.parse_args()
    try:
        server = LocalHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError as error:
        parser.exit(1, "启动失败：无法绑定 127.0.0.1:%s，请检查端口占用或权限（%s）。\n" % (args.port, error.strerror))
    print("访问 http://127.0.0.1:%s/ ，按 Ctrl+C 停止。" % args.port, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
