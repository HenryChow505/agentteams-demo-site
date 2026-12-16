> 历史记录：本文描述更名前的基线或候选版。原路径、测试输出和摘要仅适用于当时的版本。当前标识、接口样例与复验结果见 [V2.0.0 归档说明](docs/release-2.0.0.md)。

# 首版基线核对与实施提示

核对日期：2026-12-16 UTC。来源是请求者授权的只读 `/tmp/v1-b501fc4-185.zip`，不是首版聊天或旧报告。标识 Git b501fc4 来自请求者，包内无 .git，不能独立通过 git log 验证提交历史。

实际 SHA256：`7991faefe355fb2cea69eaf6244c1af752938f60e6d65bf8b679710c88cb46a6`，与授权值完全一致。压缩包解压到本节点 `.scratch/baseline/`，不改源 ZIP。包内路径先校验无越界。系统无 rg、unzip、python 命令，已改用 Python 3 的 pathlib/zipfile 与 python3，无安装或联网。apply_patch 工具及常见可执行路径不可用，文档使用 shell 写入本任务授权输出目录。

## 实际文件目录

```text
.gitignore
INTEGRATION_TEST_OUTPUT.txt
README.md
TEST_RESULTS.md
server.py
static/
  index.html
  styles.css
  app.js
tests/
  test_server.py
```

ZIP 无外层 agentteams-demo-site 文件夹。共九个文件，两个目录条目。无既有独立数据文件或头像；TEAM 在 server.py 中，静态路由是 `/`、`/static/index.html`、`/static/styles.css`、`/static/app.js`。现有 HTML/CSS/JS 为可沿用基础，不代表已具备 V2 详情页、原创头像或案例 API。

## 原 API 事实

GET /api/team 顶层为 name、description、members、workflow，完整原值见 legacy-team.json（从源码 AST 的 TEAM 字面量提取）。五名成员顺序固定：tudou-lead、tudou-product、tudou-frontend、tudou-backend、tudou-qa；角色依次为技术负责人、产品、前端、后端、独立质量验证。成员字段仅 id/name/role/responsibility。流程五步依次 define/develop/integrate/qa/accept，每步 id/title/description。该响应不是 {"team":...} 封装。

读取有 Content-Length、no-store、nosniff；HEAD 无响应体；写入及 OPTIONS 为 405；未知资源 404；TEAM 序列化失败 500，错误文案见契约。原 app.js 已有 8000ms AbortController 超时、重试、纯文本渲染、替换列表与重试焦点恢复；但校验严格固定五人成员和五步，不支持新列表的独立空态，不能不改脚本就宣称 V2 完成。

## 实际八项测试及本节点运行结果

运行入口：在项目根执行 `python3 -B -m unittest discover -s tests -v`；Windows 可替换为 `py -3 -B -m unittest discover -s tests -v`。原文件 tests/test_server.py 只用标准库，临时夹具在项目 .scratch 下；临时端口为本机随机端口。

| 测试名称（类 ServerTests） | 实际检查 |
|---|---|
| test_contract | 状态、JSON/缓存/字节长度头、团队名、五名成员姓名/角色/顺序、五步 ID/标题及必填非空文本 |
| test_read_only | POST/PUT/PATCH/DELETE 405、Allow、原错误 JSON、读取内容不变 |
| test_head_and_query | 原接口/首页/CSS/JS/未知路径 GET 与 HEAD 状态及长度对应，HEAD 空体；query 可读 |
| test_static_and_missing | 首页/CSS/JS 内容类型及非空、未知 API/目录/源码 404、首页文件缺失 404 |
| test_traversal | 原始与多种编码穿越、NUL 路径 404，私有夹具内容不泄露 |
| test_static_symlink | app.js 指向根外私有文件的符号链接时返回 404；Windows 1314 可显式 skip |
| test_internal_error | patch demo.TEAM 为不可序列化对象时返回原 500 JSON，不泄露项目路径 |
| test_cli_and_binding | 127.0.0.1 绑定、非法端口退出 2、端口占用退出 1 且中文失败、合法端口边界解析 |

本节点于 2026-12-16 06:23:49 UTC 在 `.scratch/baseline/` 真实执行上述命令，进程退出码 0；输出结尾：

```text
Ran 8 tests in 1.210s

OK
```

八个测试均 ok，未出现 skip；实际数量为八，与本次要求一致。本文仅报告首版 HTTP 基线结果，不代表 V2、浏览器、Windows 或视觉通过。旧 TEST_RESULTS.md 与 INTEGRATION_TEST_OUTPUT.txt 保留为历史材料，不用它们取代此次实际运行。

## 不重叠实施与风险提示

- 保留 tests/test_server.py 原字节，哈希在 baseline-manifest.json；新增用例分开文件，见 PRD。
- 保留 server 的 ROOT/TEAM/Handler/LocalHTTPServer/port_number 兼容接口。旧测试把 ROOT 改为仅含三个静态文件的隔离目录，不能要求该夹具具有新增头像或数据才能通过旧接口测试。
- 新增 JSON 内容数据与服务逻辑分离；旧 TEAM 维持兼容快照与 patch 行为。前端只读取同源 API，不内嵌另一份正式成员数据。
- 新静态资源通过明确白名单服务；详情壳和固定头像加入白名单，继续阻止源码、数据、目录和符号链接泄露。
- 脚本与 CSS 共用即可，无需框架、构建、安装、后台或平台改动。技术建议由 Leader 和实现者按本契约细化，不能擅自扩大范围。
- 完整性取证建议：候选 ZIP 和各文件哈希、原测试字节校验、先失败再通过输出、独立解压运行输出、浏览器环境与未测项；不生成无关补丁包。
