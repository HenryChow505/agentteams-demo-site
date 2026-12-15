# agentteams-demo-site

中文团队介绍网站首版，介绍实际的 tudou-dev-team 五名成员及五步协作流程。原生 HTML/CSS/JavaScript 配合 Python 标准库服务，无需安装依赖、构建工具或联网。团队信息来自 `server.py` 内的静态数据，不需要连接 AgentTeams 实例或配置 API Key。

## 环境与启动

需要 Python **3.9 或更新版本**。克隆本仓库，或将源码包解压后，在项目的上级目录打开终端：

```sh
cd agentteams-demo-site
python3 -B server.py
```

Windows 可将 `python3` 换为 `python` 或 `py -3`。浏览器访问 **http://127.0.0.1:8000/**。请通过服务地址访问，页面需从同源接口加载数据。终端保持运行，按 **Ctrl+C** 停止服务。

若端口已占用，手动改为：

```sh
python3 -B server.py --port 8001
```

此时访问 http://127.0.0.1:8001/ 。端口仅支持 1–65535；占用或非法参数会报错退出。服务固定监听 `127.0.0.1`，不提供外网绑定选项。服务按自身文件位置定位静态文件，也支持从其他当前目录执行 server.py 的路径。

## 页面与接口

- 页面按桌面、平板和手机宽度调整布局；成员、角色、职责与流程从接口动态生成。
- 请求中显示加载提示；HTTP、网络、JSON、结构错误或八秒超时显示中文错误，可点击“重试”恢复。
- JavaScript 被禁用时显示启用提示。键盘焦点可见，状态提示使用 live region，接口文本通过 textContent 安全渲染。
- `GET /api/team` 返回 UTF-8 JSON：`name`、`description`、`members`、`workflow`。成员有 `id/name/role/responsibility`；流程有 `id/title/description`。
- `HEAD /api/team` 返回对应响应头，无响应体；`POST/PUT/PATCH/DELETE/OPTIONS` 返回 405，`Allow: GET, HEAD`；接口是只读的。
- 未知路径返回 404；内部序列化失败返回 500 及中文错误；静态资源只按白名单提供，不开放目录或源码。

## 目录与复验

```text
agentteams-demo-site/
  server.py
  static/index.html
  static/styles.css
  static/app.js
  tests/test_server.py
  README.md
  TEST_RESULTS.md
  INTEGRATION_TEST_OUTPUT.txt
```

在项目目录执行以下命令，可用标准库复跑八组后端 HTTP 测试。临时夹具在 `.scratch/` 内隔离生成；Windows 无权创建符号链接时仅跳过该项，其他路径检查仍运行：

```sh
python3 -B -m unittest discover -s tests -v
```

首版源码包的原始集成输出见 [INTEGRATION_TEST_OUTPUT.txt](INTEGRATION_TEST_OUTPUT.txt)。原包验证范围、仓库版的 Windows 兼容修正与浏览器复测见 [TEST_RESULTS.md](TEST_RESULTS.md)。运行项目和后端测试均无需 Node。
