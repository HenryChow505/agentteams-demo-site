# V2.0 API 契约（契约 2）

1.8.9 / contractVersion 2：团队名改为 `haihai-dev-team`，五名成员的 id、name、协作引用、头像和详情地址统一使用 `haihai-` 前缀。响应字段、角色及顺序不变；旧 ID 不提供别名，查询旧成员 API 返回 404。

此契约供前后端并行实现；具体 JSON 成功样例见 contract-examples.json，更名后兼容响应快照见 legacy-team.json。URL、封装键与字段名按本文固定。数据是本地静态内容，无登录、数据库或真实后台调用。

## 通用行为

- API 返回 UTF-8 JSON，`Content-Type: application/json; charset=utf-8`、`Cache-Control: no-store`、`X-Content-Type-Options: nosniff`，Content-Length 为编码后字节数。
- GET 为只读；HEAD 返回与 GET 相同状态及对应 Content-Length，不返回正文。POST/PUT/PATCH/DELETE/OPTIONS 均 405，`Allow: GET, HEAD`，无文件或数据变更；无新增写接口。未知路径为 404。
- 查询字符串不改变内容，`?refresh=1` 与无查询一致；不支持分页、搜索或排序参数，返回既定顺序。
- 正常列表含完整展示字段，前端不得二次拼接内部任务信息。不得返回状态、令牌、系统提示或私有路径。文本字段按纯文本输出，前端 textContent 渲染，链接及头像仅采用已知站内路由。
- 数据读取/解析/序列化失败必须为 500，不得伪装成成功的空数组。空数组表示有效但当前无记录。可使用测试替身模拟空数组和失败，不能加入线上故障开关。

## 接口及状态

| 方法及路径 | 200 响应 | 有效空数据 | 错误 |
|---|---|---|---|
| GET /api/team | legacy-team.json 完整对象；name/description/members/workflow | 固定兼容内容，不定义空响应；不改变为新封装 | 500 原错误文案；写入 405 原文案 |
| GET /api/members | {"members":[Member,...]} | {"members":[]}，200 | 500；写入 405 |
| GET /api/members/{id} | {"member":Member} | 无此成员时 404；禁止 200 null、{} 或 [] | 非法 id 400；合法未知 id 404；500；写入 405 |
| GET /api/workflow | {"workflow":[Step,...]} | {"workflow":[]}，200 | 500；写入 405 |
| GET /api/projects | {"projects":[Project,...]} | {"projects":[]}，200 | 500；写入 405 |

Member 字段全部必填：

| 字段 | 类型与约束 | 使用位置 |
|---|---|---|
| id | 字符串；五个固定成员 ID | API 查找、详情路径 |
| name | 字符串；等于成员 ID | 卡片与详情姓名 |
| role | 非空字符串；沿用首版角色名 | 标题与关系名称 |
| responsibility | 非空字符串；沿用首版职责 | 卡片、详情 |
| personality | 非空字符串；仅指定公开特点 | 卡片、详情 |
| capabilities | 非空字符串数组 | 详情专业能力 |
| collaborations | 非空对象数组，每项 memberId 与 description，均非空字符串 | 详情关系；memberId 必须是另一已知成员，不重复 |
| avatar | 字符串；/static/avatars/{id}.svg | 本地头像；若前端采用其他格式须同时更改该契约并协调，不可单方改名 |
| avatarAlt | 非空字符串 | 替代文本 |
| detailUrl | /members/{id} | 原生链接导航 |

Step 必填：id、title、description（首版的字符串原值），order（1–5 整数，严格递增，缺步时保留原编号）、participants（已知成员 ID 非空数组）。Project 必填：id、title、summary、baselineCommit、baselineArchiveSha256（非空字符串），features、evidence、limitations（字符串数组）。正常 projects 只包含 `agentteams-demo-site-v1`，不得填 V2 已验收等尚未发生的结果。列表和详情中同一 Member 的字段值必须一致；未知可扩展字段可忽略，缺失必填字段视格式错误，不用空字符串兜底制造成功。

## 路由边界

成员 API 的单段 id 解码一次后按 ASCII `[a-z0-9-]{1,64}` 验证；含空格、Unicode、点、斜线、反斜线、NUL、非法百分号编码、超过 64 字符或为空均 400。示例 `/api/members/bad_id`、`/api/members/`、`/api/members/%2e%2e`、编码斜线作为单段 id 均 400。合法但未收录如 `/api/members/nobody` 为 404。多段路径如 `/api/members/a/b` 是未知路由，404。客户端不要从 URL 直接拼接任意静态文件路径。

详情页面 `/members/{id}` 使用同样校验规则：已知成员 GET/HEAD 返回 member.html 200；合法未知成员返回同一详情壳 200，随后详情 API 404 由页面显示“未找到这位成员。”；单段非法地址返回详情壳 200，脚本显示地址无效并保留返回首页，且不得发起非法 API 请求。多段详情路径 404。无需为任意路径提供 SPA fallback。静态资源和其他未知路径延续原 404 JSON，未授权文件不公开。

## 完整错误样例

新增接口 400：
```json
{"error":{"code":"invalid_member_id","message":"成员标识无效。"}}
```
成员详情 404（合法但未知/无记录）：
```json
{"error":{"code":"member_not_found","message":"未找到这位成员。"}}
```
未知路由 404（与原版一致）：
```json
{"error":{"code":"not_found","message":"未找到请求的资源。"}}
```
新增接口 500（同形状，不泄露异常或文件路径）：
```json
{"error":{"code":"internal_error","message":"信息暂时不可用。"}}
```
所有已知 API 的写方法 405：
```json
{"error":{"code":"method_not_allowed","message":"该接口仅支持读取。"}}
```
`GET /api/team` 500 必须原样保留：
```json
{"error":{"code":"internal_error","message":"团队信息暂时不可用。"}}
```
非 API 路由的写入延续原文案“该服务仅支持读取。”。前端不以服务原始错误字符串作必须展示内容，按 PRD 的状态文案映射；404 与 400 可识别，其余状态统一失败可重试。

## 首版兼容约束与测试接缝

/api/team 的完整现有数据由 legacy-team.json 固定，不增删或改名字段、成员及流程顺序，不复用新增封装改变旧响应。`server.py` 继续导出 ROOT、TEAM、Handler、LocalHTTPServer、port_number；原测试会把 ROOT 指向临时静态夹具、把 TEAM patch 成 object()。必须保留这些接缝的原有语义，TEAM patch 后该接口应返回原 500，不能改成绕过 TEAM 的缓存响应。新增内容放 `data/site.json`，可在服务层投影/复制以提供新增接口，旧 TEAM 对象是兼容边界；不要求前端再调用旧接口。避免为新数据加载在 import 阶段强绑定临时 ROOT，造成原测试无关失败。
