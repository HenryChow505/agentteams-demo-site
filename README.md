# 海海开发团队 · agentteams-demo-site

**v2.0.0** · 五名数字员工、协作流程和首版项目案例的本机只读演示。本站使用独立样例数据，不连接 AgentTeams、模型服务或数据库，不展示在线状态。

![海海开发团队首页](docs/preview.png)

## 运行

在仓库根目录或源码包解压目录执行（Python 3.9+，无需安装依赖）：

```sh
python3 -B server.py --port 8001
```

Windows PowerShell：`py -3 -B server.py --port 8001`。打开 [本机首页](http://127.0.0.1:8001/)，不要直接打开 HTML。服务只绑定 `127.0.0.1`，端口占用时可替换，按 Ctrl+C 停止。

团队标识 `haihai-dev-team`。详情页可直接访问或刷新：

| 职责 | 详情路径 |
| --- | --- |
| 技术负责人 | `/members/haihai-lead` |
| 产品 | `/members/haihai-product` |
| 前端 | `/members/haihai-frontend` |
| 后端 | `/members/haihai-backend` |
| 独立质量验证 | `/members/haihai-qa` |

## 开发与验证

- `server.py`：Python 标准库 HTTP 服务。`/api/team` 沿用首版结构，**团队名称与成员标识已变更**。
- `data/site.json`：成员、协作关系、五步流程、项目数据。对应 `/api/members`、`/api/members/{id}`、`/api/workflow` 和 `/api/projects`。
- `static/`：首页、共享详情页、原生 JS、CSS 与五幅本地 SVG。各区独立加载、超时和重试。
- `tests/`：`python3 -B -m unittest discover -s tests -v`；Windows 使用 `py -3 -B -m unittest discover -s tests -v`。隔离 DOM 测试还需 Node.js；缺少 Node 或没有符号链接权限时，相关用例会明确跳过。

[版本说明与验收结果](docs/release-2.0.0.md) · [需求](PRD.md) · [验收清单](ACCEPTANCE.md) · [接口契约](API-CONTRACT.md) · [响应样例](contract-examples.json) · [源码校验清单](SOURCE_SHA256SUMS.txt)
