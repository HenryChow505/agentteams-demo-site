"""本机团队介绍站点：仅使用 Python 标准库。"""

import argparse
import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
TEAM = {
    "name": "tudou-dev-team",
    "description": "一支从需求定义到独立验证、共同交付的开发团队。",
    "members": [
        {"id": "tudou-lead", "name": "tudou-lead", "role": "技术负责人", "responsibility": "统筹分工、集成决策与最终验收。"},
        {"id": "tudou-product", "name": "tudou-product", "role": "产品", "responsibility": "定义需求、信息结构、页面文案与验收标准。"},
        {"id": "tudou-frontend", "name": "tudou-frontend", "role": "前端", "responsibility": "实现中文页面、响应式布局与接口交互。"},
        {"id": "tudou-backend", "name": "tudou-backend", "role": "后端", "responsibility": "提供本机服务、只读接口与静态资源服务。"},
        {"id": "tudou-qa", "name": "tudou-qa", "role": "独立质量验证", "responsibility": "独立检查功能、适配与失败场景，记录实际结果。"},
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
}


class LocalHTTPServer(ThreadingHTTPServer):
    # On Windows, SO_REUSEADDR can let two listeners bind the same port.
    allow_reuse_address = sys.platform != "win32"


class Handler(BaseHTTPRequestHandler):
    server_version = "TeamDemo/1.0"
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
        filename = STATIC_ROUTES.get(path)
        if filename is not None:
            static_root = ROOT / "static"
            target = static_root / filename
            try:
                resolved = target.resolve()
                if static_root.is_symlink() or not resolved.is_relative_to(static_root.resolve()):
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
        if self.route_path() == "/api/team":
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
