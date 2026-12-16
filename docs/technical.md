> 历史记录：本文描述更名前的基线或候选版。原路径、测试输出和摘要仅适用于当时的版本。当前标识、接口样例与复验结果见 [V2.0.0 归档说明](release-2.0.0.md)。

# V2.0 候选技术说明

版本 2.0.0-rc.1。基线 Git b501fc4，基线 SHA256 7991faefe355fb2cea69eaf6244c1af752938f60e6d65bf8b679710c88cb46a6。
本轮补齐原产品材料及源码 ZIP，更新文档；页面、服务、数据、头像和全部测试保持输入字节。

| 目录或文件 | 职责 |
|---|---|
| server.py | Python 标准库本机只读 HTTP 服务，固定 127.0.0.1 |
| data/site.json | 独立中文内容：成员、五步协作、首版案例 |
| static/index.html、member.html | 语义首页与共享成员详情壳 |
| static/app.js | 同源请求、状态转换和安全文本呈现 |
| static/styles.css | 排版、响应式与可见焦点 |
| static/avatars/*.svg | 五幅原创本地头像 |
| tests/test_server.py | 原八项兼容测试，字节不变 |
| tests/test_api_v2.py、test_frontend.py | 新 API 真实 HTTP 与前端结构/隔离 DOM 测试 |
| PRD.md、ACCEPTANCE.md、API-CONTRACT.md | 原产品要求与验收契约 |
| contract-examples.json、legacy-team.json | 原产品完整接口样例 |
| BASELINE.md、baseline-manifest.json | 原产品基线来源及指纹 |
| docs/frontend.md、docs/backend.md | 两端实现与历史测试记录 |

运行时使用项目相对路径，不依赖任务平台或生产者目录。旧 TEAM 对象独立保持兼容，新数据在请求时从 data/site.json 读取；内容与路由/校验逻辑分离。

| 只读接口 | 成功响应 |
|---|---|
| GET /api/team | 原完整对象，与 legacy-team.json 一致 |
| GET /api/members | members 数组 |
| GET /api/members/{id} | member 对象 |
| GET /api/workflow | workflow 数组 |
| GET /api/projects | projects 数组 |

HEAD 无正文；已知 API 写操作 405，非法成员 ID 400、未知成员 404、数据错误 500。精确字段与中文错误见 API-CONTRACT.md。
五个 /members/{id} URL 返回共享详情壳，由路径选择同源 API；合法未知成员仍返回壳，API 404 由页面呈现中文提示。
静态白名单限制可读资源，不能任意读取数据或产品文档。

前端使用 textContent，分区处理加载、空态、失败、8000ms 超时、重试、防重复、过期请求及重试焦点恢复。
原测试 SHA256：960dd4fb967a01b2d17ddf8bc53de0a15e9a1ce32a095b5e8b81f5f817047ecf。

打包后在新目录仅用 ZIP 解压测试，实际结论见包外 VALIDATION_REPORT.md 和 evidence/。
ZIP 不包含自己、测试生成物或预写 QA 结论。本轮不重复开发期实验；两端历史文档中的先失败后通过证据不当成本轮实验。
无浏览器工具，视觉、实际键盘、读屏、视口和 Windows 未测；README 提供补验步骤。下游 QA 应独立解压同一 SHA256 候选，不从生产者目录补文件。
