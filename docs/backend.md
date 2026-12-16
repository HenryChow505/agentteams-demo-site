> 历史记录：本文描述更名前的基线或候选版。原路径、测试输出和摘要仅适用于当时的版本。当前标识、接口样例与复验结果见 [V2.0.0 归档说明](release-2.0.0.md)。

# V2.0 后端实现与集成交接

本节点交付后端片段，由指定集成者与前端文件按相对路径合并。未交付或替换前端页面与头像。所有测试均使用 Python 标准库，执行日期为 2026-12-16 UTC，无联网、依赖安装、真实后台调用或部署操作。

## 文件与合并方法

只覆盖/新增以下项目根相对路径：

- `server.py`：保留原导出接口，增加内容读取、格式检查、四种新增 API 及详情壳/头像白名单。
- `data/site.json`：完整本地公开内容，与已验收 `contract-examples.json` 三个列表深比较一致。
- `tests/test_server.py`：首版原八项测试逐字节保留，SHA256 为 `960dd4fb967a01b2d17ddf8bc53de0a15e9a1ce32a095b5e8b81f5f817047ecf`。
- `tests/test_api_v2.py`：十三项新增测试，真实 HTTP 与隔离夹具，不依赖其他任务路径。
- `docs/backend.md` 及根目录后端测试证据文件。

前端负责 `static/index.html`、`static/member.html`、`static/styles.css`、`static/app.js`、五幅 `static/avatars/{id}.svg`。服务已明确开放这些路由；不需要再修改后端以接入它们。原四个静态路由继续可用。`/members/{单段}` 与 `/static/member.html` 都映射成员壳；非法或未知单段也返回壳，由前端呈现地址无效/未找到状态，多段 404。没有通用 SPA 回退。

静态文件采用固定映射；不开放源码、数据、测试、目录列表或任意文件路径。静态根、文件本身和中间目录的符号链接均检查，越界或缺失统一 404。不要把本节点从基线解压的旧前端文件合入候选；本节点提交列表已排除它们。

## 启动与复验

在集成项目根目录执行：

```sh
python3 -B server.py --port 8000
python3 -B -m unittest discover -s tests -v
```

服务固定绑定 `127.0.0.1`，默认端口 8000，端口参数仅允许 1–65535；端口占用中文报错退出 1，非法端口退出 2。Ctrl+C 停止。Windows 使用 `py -3 -B` 替换 `python3 -B`。使用 Python 3.9 或以上，无第三方依赖。

可在另一终端用标准库读取示例：

```sh
python3 -B -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/api/members/tudou-backend', timeout=5).read().decode('utf-8'))"
```

仅验证本次新增测试：

```sh
python3 -B -m unittest discover -s tests -p test_api_v2.py -v
```

测试自动在项目 `.scratch` 中创建随机隔离目录，监听本机随机端口，并在结束时释放端口及清理自己创建的目录。详情壳和 SVG 在后端测试中是最小夹具，因此测试通过仅证明路由行为，不能证明前端页面、原创头像或视觉已验收。

## 接口承诺

`GET /api/team` 的完整对象与产品提供的 `legacy-team.json` 深比较一致。保留 `ROOT`、`TEAM`、`Handler`、`LocalHTTPServer`、`port_number` 接缝；旧 `TEAM` 序列化失败仍返回原 500 文案。新增数据文件损坏不会影响旧接口。

| 请求 | 正常结果 |
| --- | --- |
| GET /api/members | 200，`{"members":[Member,...]}` |
| GET /api/members/tudou-backend | 200，`{"member":Member}`，与列表同对象字段值 |
| GET /api/workflow | 200，`{"workflow":[Step,...]}`，原五步顺序与中文不变 |
| GET /api/projects | 200，`{"projects":[Project]}`，仅含首版案例 |

成员字段包含 id、name、role、responsibility、personality、capabilities、collaborations、avatar、avatarAlt、detailUrl。五个 ID 固定为 tudou-lead、tudou-product、tudou-frontend、tudou-backend、tudou-qa；其公开特点依次为重证据复验、重可观察验收、重无障碍、重接口兼容、重独立复现。专业能力与协作关系仅为角色公开描述；无内部指令、后台状态或绩效断言。完整成功样例即 `data/site.json` 各数组中的记录，响应按上表封装，不返回整份数据文件。

所有 API 使用 UTF-8 JSON、no-store、nosniff 和编码后字节长度。HEAD 同 GET 状态/长度但无正文；查询字符串忽略。合法空列表分别返回 `{"members":[]}`、`{"workflow":[]}`、`{"projects":[]}`，已不存在的详情返回 404，不返回空成功。

| 情况 | 状态与响应 |
| --- | --- |
| 单段成员 id 不符合 ASCII `[a-z0-9-]{1,64}` | 400，`{"error":{"code":"invalid_member_id","message":"成员标识无效。"}}` |
| 合法但未知的成员 id | 404，`{"error":{"code":"member_not_found","message":"未找到这位成员。"}}` |
| 未知路由 | 404，`{"error":{"code":"not_found","message":"未找到请求的资源。"}}` |
| 新 API 数据读取/解析/格式检查/序列化失败 | 500，`{"error":{"code":"internal_error","message":"信息暂时不可用。"}}` |
| 旧 /api/team 序列化失败 | 500，原 `internal_error` 与“团队信息暂时不可用。” |
| 已知 API 的 POST/PUT/PATCH/DELETE/OPTIONS | 405，`Allow: GET, HEAD`，`method_not_allowed` 与“该接口仅支持读取。” |

id 严格检查百分号格式、UTF-8，并只解码一次；编码斜线、反斜线、点、空格、Unicode、NUL、非法百分号、双重编码、超长及空值均 400。原始多段成员 API 路径是未知路由 404。非 API 写请求保留“该服务仅支持读取。”。

数据按请求读取，不在导入时绑定 ROOT。任何必需段/字段缺失、字段类型错误、非法成员引用、重复成员、无效流程顺序等都视为失败；失败信息不包含原始异常或本机路径。数据文件是部署者控制的公开内容源，服务不提供编辑入口、在线故障开关或后台调用。

## 真实测试证据

- `BASELINE_TEST_OUTPUT.txt`：指定只读 ZIP 核验后、改动前运行原八项测试，八项通过，无跳过。
- `V2_RED_TEST_OUTPUT.txt`：实现前运行新增十三项测试，退出码 1，59 个失败断言，0 个 ERROR；失败来自新增接口 404、写请求文案不同、缺少数据/成员路由等功能差异，没有语法或导入失败冒充红灯。
- `V2_GREEN_TEST_OUTPUT.txt`：实现后运行原八项和新增十三项，共 21 项通过，退出码 0，无跳过。
- `CLEAN_BACKEND_TEST_OUTPUT.txt`：将本节点交付的服务、数据和两个测试文件复制到新隔离目录，仅用这些文件运行，共 21 项通过，无跳过。该检查验证后端交接完整性，不是最终完整网站候选的 QA 解压验收。
- `BACKEND_COMPATIBILITY.json`：源 ZIP SHA256、原测试字节校验、旧 TEAM 完整对象深比较、原前端未改动、新内容与契约深比较及交付源文件哈希。

验收关联：V2-01 的本机绑定和 CLI；V2-03/05/06/07 的数据契约；V2-04/13 的 HTTP 路由；V2-17 的八项兼容；V2-18/19/20/21 的新增接口、错误、只读和静态安全；V2-22 的先失败后通过均有后端证据。浏览器呈现及完整候选独立 QA 由后续节点执行。

## 限制与恢复

未运行浏览器、Windows 真机、视觉/键盘/辅助技术或并发负载测试。本节点没有前端候选，不能声称加载、空态、超时重试、焦点或响应式视觉通过；后端已提供相应状态语义，后续前端及 QA 负责验证。HTTP 测试中客户端超时为 5 秒；服务没有外部依赖，无外部调用重试需求。

全部业务请求只读，同一有效内容下重复读取没有写入副作用；HEAD 同样无写入。无需数据库迁移或写事务恢复。数据失效时修复本地 JSON 后下一请求即可恢复；若整体回退，应由集成者同时回退匹配的服务、数据和前端文件，避免新前端调用旧服务。原始只读 ZIP 保持不变。
