> 历史记录：本文描述更名前的基线或候选版。原路径、测试输出和摘要仅适用于当时的版本。当前标识、接口样例与复验结果见 [V2.0.0 归档说明](release-2.0.0.md)。

# V2.0 前端实现与复验交接

本节点负责前端项目片段，按产品契约 1 交付。它需要与后端节点的 server.py、data/site.json 和 API 测试按相同项目根合并，才能成为可运行完整项目。没有修改后端、业务数据、原 tests/test_server.py、仓库、部署或平台配置；没有联网、安装依赖、调用真实后台或引用远程素材。

## 来源、路径与运行

只读基线 /tmp/v1-b501fc4-185.zip 实际 SHA256 为 `7991faefe355fb2cea69eaf6244c1af752938f60e6d65bf8b679710c88cb46a6`，与指定值一致。校验 ZIP 条目无绝对路径和越界后，解压至本节点 .scratch/baseline。只复制并迭代原 static/index.html、static/styles.css、static/app.js，原服务和测试仍留在隔离基线目录。未读取凭据。

合并时准确覆盖/新增以下项目根相对路径：

- static/index.html
- static/member.html
- static/styles.css
- static/app.js
- static/avatars/tudou-lead.svg
- static/avatars/tudou-product.svg
- static/avatars/tudou-frontend.svg
- static/avatars/tudou-backend.svg
- static/avatars/tudou-qa.svg
- tests/test_frontend.py
- docs/frontend.md

不要复制本节点 .scratch 或输入目录进入最终项目。不要用旧 ZIP 中的 server.py 覆盖后端节点的新实现。集成 README 和最终完整 ZIP 由后续指定节点负责。

集成后的启动命令：`python3 -B server.py --port 8001`；Windows：`py -3 -B server.py --port 8001`。访问 http://127.0.0.1:8001/，不要直接打开 HTML。后端必须按契约提供五个 /members/{id} 详情壳、三个新列表接口和成员详情接口，并白名单开放 member.html 及五幅 SVG；本节点未修改路由。

前端测试：`python3 -B -m unittest discover -s tests -p test_frontend.py -v`；集成全部测试：`python3 -B -m unittest discover -s tests -v`。浏览器页面不依赖 Node；行为测试若系统有 Node，使用其内置 vm 和 assert，不需任何 npm 包。没有 Node 时会明确 skip 行为用例，不能把 skip 记录为行为 PASS。本容器 Node v22.22.3、Python 3.11.2，最终 13 项全部通过，无跳过。

## 页面与数据消费

采用暖白底、深墨绿文字、陶土色重点、细线和留白组成原创视觉；首页包含中文首屏、五角色协作示意、成员卡片、编号五步流程、带核验依据和局限的首版案例。首屏与栏目文案按 PRD；成员卡详情链接含成员姓名，可被读屏用户区分。五幅 SVG 是本节点用几何路径绘制的抽象人物，分别使用不同发型、配色和角色符号（复核、需求、界面、接口、验证），没有真人照片、外部图片或生成图片服务。

正式成员、流程、案例内容只来自同源 /api/members、/api/workflow、/api/projects；详情从 /api/members/{id} 读取。没有把样例写成正式内容，测试替身只在测试与 scratch 中。旧 /api/team 保留给兼容消费者，当前页面不依赖它。脚本中的成员 ID、角色和五步 ID 是契约白名单，用于校验与生成安全站内关系链接，不是另一份职责/能力/案例数据。

五个直接访问地址：/members/tudou-lead、/members/tudou-product、/members/tudou-frontend、/members/tudou-backend、/members/tudou-qa。每页显示公开特点、职责、专业能力、协作对象和描述；对象可导航至其详情；顶部和底部保留 /#members 返回链接。非法单段标识不发 API 请求；合法未知成员请求 API 后显示“未找到这位成员。”；返回身份不匹配视作格式错误，避免显示另一成员。

各区独立加载、校验、渲染与重试，单区失败不隐藏其他区。8000ms AbortController 超时；同区请求进行中拒绝重复操作，按钮禁用并显示“正在重试…”。有效空数组显示对应中文空态和重试；网络、HTTP、JSON、必填字段失败展示统一中文错误。每次替换子节点，防止追加重复条目。请求序号及中止状态阻止过期渲染。外部文本只以 textContent 设置；头像和详情 URL 必须严格等于契约固定站内路径。

原生链接、按钮、标题和列表语义；各区 aria-busy 和独立 polite live region；跳转主内容链接；可见焦点；重试成功时只在用户仍留在重试按钮或浏览器 body 时将焦点移至对应标题，首次不抢焦点，用户已离开不抢回。头像有替代文本，首屏重复头像为空 alt；无 JS 时显示启用提示并保留静态导航。CSS 使用 minmax(0, 1fr)、文字换行和移动端纵向流程，并尊重减少动画偏好。

## 先失败后通过的真实证据

运行日期：2026-12-16 UTC。命令均在本节点项目根执行，无依赖安装。

先写 tests/test_frontend.py，在尚未替换的首版三个前端文件上执行：

```text
python3 -B -m unittest discover -s tests -p test_frontend.py -v
退出码 1
Ran 12 tests in 0.339s
FAILED (failures=10, errors=2)
```

两个 ERROR 是需求资源缺失：原基线无 static/member.html、无 static/avatars/tudou-lead.svg，均为 FileNotFoundError。FAIL 包括原脚本只调用 /api/team 而非三个独立接口、缺少详情行为/空态/新失败提示等；不是把语法或缺依赖当作先失败证据。代表性功能断言实际输出：

```text
FAIL: test_independent_loading_and_success
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
+ actual - expected
  [
+   '/api/team'
-   '/api/members',
-   '/api/workflow',
-   '/api/projects'
  ]
```

完整先失败输出保留在本节点 .scratch/frontend-before.txt。完成实现、对齐 PRD 文案，并补充全部五个详情和错误身份回归后运行同一命令，退出码 0；最终输出：
test_all_five_details_and_wrong_identity (test_frontend.FrontendTests.test_all_five_details_and_wrong_identity) ... ok
```text
test_all_five_details_and_wrong_identity (test_frontend.FrontendTests.test_all_five_details_and_wrong_identity) ... ok
test_bad_payloads (test_frontend.FrontendTests.test_bad_payloads) ... ok
test_css_and_no_remote_dependencies (test_frontend.FrontendTests.test_css_and_no_remote_dependencies) ... ok
test_detail_and_relationship (test_frontend.FrontendTests.test_detail_and_relationship) ... ok
test_errors_isolated_and_retry_focus (test_frontend.FrontendTests.test_errors_isolated_and_retry_focus) ... ok
test_independent_loading_and_success (test_frontend.FrontendTests.test_independent_loading_and_success) ... ok
test_no_focus_theft_after_user_leaves (test_frontend.FrontendTests.test_no_focus_theft_after_user_leaves) ... ok
test_original_local_avatars (test_frontend.FrontendTests.test_original_local_avatars) ... ok
test_semantic_shells (test_frontend.FrontendTests.test_semantic_shells) ... ok
test_text_and_local_url_boundary (test_frontend.FrontendTests.test_text_and_local_url_boundary) ... ok
test_timeout_abort_and_late_response (test_frontend.FrontendTests.test_timeout_abort_and_late_response) ... ok
test_unknown_and_invalid_detail (test_frontend.FrontendTests.test_unknown_and_invalid_detail) ... ok
test_valid_empty_states (test_frontend.FrontendTests.test_valid_empty_states) ... ok

----------------------------------------------------------------------
Ran 13 tests in 1.060s

OK
```

以上行为测试使用隔离模拟 DOM 和 fetch、可控 8000ms 时钟，运行真实 static/app.js。覆盖独立加载、成功/空态、四类错误、重复点击、超时中止、过期响应、焦点恢复/不抢焦点、纯文本注入、站内 URL 限制、超长流程字段边界、全部五个详情、未知/非法 URL 与身份错配。它不是浏览器布局、真实键盘或辅助技术测试。

另外使用产品上游的完整 contract-examples.json，分别驱动首页及五个详情，全部通过；样例不打包为前端正式数据。隔离脚本和原始输出保留于 .scratch/verify_contract.py、.scratch/contract-check.txt：

```text
产品完整样例：首页五名成员、五步、一个案例渲染 PASS

产品完整样例：/members/tudou-lead PASS
产品完整样例：/members/tudou-product PASS
产品完整样例：/members/tudou-frontend PASS
产品完整样例：/members/tudou-backend PASS
产品完整样例：/members/tudou-qa PASS
```

本机 HTTP 检查通过 Python 标准库测试夹具服务读取本节点真实前端文件和产品样例；核对响应 200、字节长度、静态资源与交付文件逐字节一致。共 22 条 HTTP 请求通过：首页、脚本、样式、详情壳、五个独立详情 URL、五幅 SVG、三个列表及五个详情 API。夹具未交付，未设置故障开关。它证明资源可经 HTTP 读取及样例可消费，不等于后端节点路由实现已联调。正式后端集成必须由下游验证。

```text
PASS / 200 5672
PASS /static/member.html 200 1975
PASS /static/app.js 200 10053
PASS /static/styles.css 200 13945
PASS /members/tudou-lead 200 1975
PASS /static/avatars/tudou-lead.svg 200 1094
PASS /members/tudou-product 200 1975
PASS /static/avatars/tudou-product.svg 200 925
PASS /members/tudou-frontend 200 1975
PASS /static/avatars/tudou-frontend.svg 200 1031
PASS /members/tudou-backend 200 1975
PASS /static/avatars/tudou-backend.svg 200 1124
PASS /members/tudou-qa 200 1975
PASS /static/avatars/tudou-qa.svg 200 956
PASS /api/members 200 3827
PASS /api/workflow 200 884
PASS /api/projects 200 1020
PASS /api/members/tudou-lead 200 795
PASS /api/members/tudou-product 200 816
PASS /api/members/tudou-frontend 200 715
PASS /api/members/tudou-backend 200 722
PASS /api/members/tudou-qa 200 816
以上为本机 HTTP 契约夹具，正式后端五个直达路由仍需集成 QA 验证。
```

原基线八项测试在未修改的隔离基线项目运行：

```text
python3 -B -m unittest discover -s .scratch/baseline/tests -v
退出码 0
test_cli_and_binding (test_server.ServerTests.test_cli_and_binding) ... ok
test_contract (test_server.ServerTests.test_contract) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team HTTP/1.1" 200 -
ok
test_head_and_query (test_server.ServerTests.test_head_and_query) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "HEAD /api/team HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "HEAD / HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/styles.css HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "HEAD /static/styles.css HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/app.js HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "HEAD /static/app.js HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /missing HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "HEAD /missing HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team?refresh=1 HTTP/1.1" 200 -
ok
test_internal_error (test_server.ServerTests.test_internal_error) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team HTTP/1.1" 500 -
ok
test_read_only (test_server.ServerTests.test_read_only) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "POST /api/team HTTP/1.1" 405 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "PUT /api/team HTTP/1.1" 405 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "PATCH /api/team HTTP/1.1" 405 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "DELETE /api/team HTTP/1.1" 405 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/team HTTP/1.1" 200 -
ok
test_static_and_missing (test_server.ServerTests.test_static_and_missing) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET / HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/styles.css HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/app.js HTTP/1.1" 200 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /missing HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/ HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /api/unknown HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /server.py HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET / HTTP/1.1" 404 -
ok
test_static_symlink (test_server.ServerTests.test_static_symlink) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/app.js HTTP/1.1" 404 -
ok
test_traversal (test_server.ServerTests.test_traversal) ... 127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /../private.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/../private.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/%2e%2e/private.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/%252e%252e/private.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/..%2fprivate.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/..%5cprivate.txt HTTP/1.1" 404 -
127.0.0.1 - - [16/Dec/2026 06:37:03] "GET /static/%00index.html HTTP/1.1" 404 -
ok

----------------------------------------------------------------------
Ran 8 tests in 0.984s

OK
```

八项结果只证明源基线真实可运行，不能替代合并后重跑。`node --check static/app.js` 退出码 0。运行中无浏览器工具；检查常见 chromium/firefox/chrome 可执行文件均未发现，没有安装浏览器。

## 按验收编号的覆盖与未测

| 验收编号 | 本节点实际结论 |
| --- | --- |
| V2-01 | 原基线启动/绑定测试通过；V2 集成启动交下游验证。 |
| V2-02 | 首页栏目、PRD 文案和数据渲染测试通过；中文美观、视觉层级浏览器验收未测。 |
| V2-03 | 五个不同原创 SVG、完整产品五成员样例及安全路径校验通过；浏览器显示/资源失败效果未测。 |
| V2-04 | 五个详情脚本行为和本机 HTTP 夹具通过；真实后端直接访问、刷新、返回导航待集成和浏览器。 |
| V2-05 | 样例详情和关系渲染通过，关系白名单及站内链接实现；浏览器逐条导航未测。 |
| V2-06 | 五步样例、01–05 和参与者渲染、有序列表检查通过；连接线及窄屏视觉未测。 |
| V2-07 | 仅消费产品首版案例样例，含来源/依据/局限，测试通过；真实数据联调待后续。 |
| V2-08、V2-09、V2-10、V2-11、V2-12、V2-13 | 隔离 DOM 行为测试通过；加载、空态、错误、8000ms 超时、重试和非法/未知详情均验证；真实浏览器未测。 |
| V2-14 | 模拟 DOM 焦点恢复与不抢焦点通过，可见焦点 CSS 存在；Tab/Shift+Tab/Enter/Space 人工键盘路径未测。 |
| V2-15 | HTML 语义、live region、替代文本及安全文本渲染源码检查通过；读屏与头像加载失败的浏览器效果未测。 |
| V2-16 | 已实现响应式 CSS；320/375/768/1280/1440 CSS px 实际无溢出、遮挡、截断与对比度测量全部未测，不能据源码宣称 PASS。 |
| V2-17 | 原基线八项测试通过，无修改原测试；合并候选八项和 legacy-team 深比较由集成/QA 验证。 |
| V2-18、V2-19、V2-20、V2-21 | 后端接口/安全验收归后端和 QA；本节点只有数据消费和 HTTP 夹具证据，不能代替正式 API 证据。 |
| V2-22 | 前端有功能缺失导致的先失败和最终 13 项通过记录；后端证据归后端节点。 |
| V2-23 | 完整候选打包、独立解压和全套测试由后续指定集成与 QA 完成。 |
| V2-24 | 据实披露无浏览器；未安装，未虚构视觉或浏览器 PASS。 |
| V2-25 | 两页 noscript 中文提示与静态导航检查通过；实际禁用 JavaScript 浏览器测试未测。 |

## QA / Windows 补验步骤

1. 合并后独立解压完整候选，只用包内文件运行全套测试，保留 ZIP SHA256；确认原 test_server.py 与产品 baseline-manifest.json 中哈希相同。核对五个详情 URL 和五幅头像真实 HTTP 200、HEAD 空体及原 /api/team 兼容；不要用本节点 HTTP 夹具代替后端。
2. Windows 使用 `py -3 -B server.py --port 8001`，在浏览器打开 http://127.0.0.1:8001/。分别以 320、375、768、1280、1440 CSS px 检查首页和每个详情，记录实际视口、滚动条、截图、遮挡及文字完整性；验证流程在窄屏纵排。
3. 从五张卡片逐一打开详情、直接粘贴 URL、刷新、打开协作对象、返回 /#members。确认角色、职责、公开特点、专业能力和关系与实际 API 一致。验证 /members/nobody、非法地址、JavaScript 禁用及头像加载失败。
4. 仅用键盘完成导航、详情和重试，核对焦点环、跳转主内容、无焦点陷阱、首次不抢焦点、重试恢复与用户离开不抢焦点；使用可用读屏工具检查标题层级、状态播报和链接名称。
5. 通过测试拦截/开发者工具模拟三个列表分别空数组、延迟超过 8 秒、网络拒绝、500、非 JSON 和缺字段，核对本区中文反馈、其他区仍可用、重复点击不堆叠、成功后无重复卡片。不要改生产数据或增加公共故障接口。

契约偏差：未更改接口字段、路径、封装或静态资源名称。真实后端联调、浏览器视觉与 Windows 真机结果仍待后续节点和请求者补验。
