# 仓库版复测（2026-12-15）

以下复测针对首次提交的代码。原始交付包 `agentteams-demo-site.zip` 的 SHA-256 为 `ce156651e2f69d2dcd62e6866db8b89bd1a4001eb4544e4eaebf85ce36ce9d87`。下方原始集成记录与 `INTEGRATION_TEST_OUTPUT.txt` 保留原包测试结果，不代表修正后的测试数量。

- Windows / Python 3.13.0：原包端口占用检查超时，测试账户也无法创建符号链接。服务在 Windows 上禁用地址复用，符号链接检查拆为独立用例后，`python -B -m unittest discover -s tests -v` 共 8 项，7 项通过、1 项因 WinError 1314 跳过。Coverage.py 统计 `server.py` 语句覆盖率 90%（88/98，含子进程）。
- Linux 隔离容器：同一套后端测试 8 项全部通过，包括真实符号链接检查。`node --check static/app.js` 通过。
- Windows 本机服务：`/`、`/static/styles.css`、`/static/app.js`、`/api/team` 均返回 200。Chromium 实际渲染 5 位成员和 5 个步骤；320、375、768、1440 px 宽度下页面均无横向溢出。
- Chromium 断开接口请求后出现错误提示，Tab 可达“重试”。修正禁用按钮导致的焦点丢失后，恢复接口并用 Enter 重试，内容恢复且焦点位于 `#members-heading`。未验证真实读屏播报。

---

# 集成测试记录

测试日期：2026-12-15 UTC。执行环境：Python 3.11.2、Node v22.22.3。运行源码无需第三方依赖。原始命令输出见 `INTEGRATION_TEST_OUTPUT.txt`。

## 集成内容与交付快照

将已交付的 `server.py`、`tests/test_server.py` 和前端 `static/` 三个文件按原目录结构合并，全部保留原始字节，无需修改实现。新增本项目 README 与本记录；没有绝对任务路径依赖或外部资源。

先创建仅包含交付文件的候选 ZIP，再解压到本节点隔离测试目录。测试运行的 server.py、HTML、CSS、JS、后端测试均来自解压快照，未引用上游目录。完成测试后仅添加报告与原始记录，生成最终 `agentteams-demo-site.zip`；最终包内运行文件与已测快照逐字节比较相同。最终 ZIP 另行解压验证启动及接口，结果记入独立 `PACKAGE_CHECK.txt`。

## 实际执行与结果

1. 以前台会话从项目目录以外启动解压后的 `server.py --port 18765`，实际打印 `http://127.0.0.1:18765/`，真实 loopback HTTP 可达。测试后停止本节点服务。
2. GET `/`、HTML 实际引用的 `/static/styles.css` 与 `/static/app.js` 均为 200；检查中文声明、viewport 与 CSS 媒体查询存在。
3. Node VM 执行 HTTP 返回的原始 `app.js`，fetch 适配为真实 loopback 同源请求；DOM 由测试模拟器提供。接口返回的五名成员、角色、职责、五步流程均被脚本正确渲染，加载成功状态、内容可见性正确，无重复卡片。
4. 分别模拟 HTTP 失败和网络失败：进入中文错误状态并显示重试；重试使用真实接口成功恢复，状态与 aria-busy 正确，调用成员标题焦点恢复逻辑。失败由验证器注入，未改动服务或交付代码。
5. 真实服务 POST/PUT/PATCH/DELETE `/api/team` 均为 405 且 Allow 正确，操作前后数据相同；GET `/server.py` 为 404。
6. `node --check` 检查已解压 app.js，退出成功。
7. `python3 -B -m unittest discover -s <解压项目>/tests -v`：7 组全部通过。覆盖契约、HEAD、查询、只读保护、静态资源与缺失、路径越界及符号链接、500、非法端口与占用。该后端测试会自行生成静态夹具；上述第 2–5 项才是实际前端资源集成测试。

## 范围与待独立 QA 验证

当前环境没有可用浏览器、Playwright 或 Puppeteer，未下载依赖。以上页面脚本集成验证使用 DOM 模拟器，不能证明实际浏览器布局、真实焦点移动、可访问性树或读屏效果。尚需独立 QA 用最终 ZIP 检查手机/桌面视口、横向溢出、键盘操作、八秒超时与真实浏览器错误恢复，以及页面美观和中文内容。

Node DOM 验证器保留在本节点测试工作区，不是项目运行依赖；ZIP 内提供可复跑的 Python 标准库后端测试。没有访问远端仓库、读取凭据、推送、发布或部署。集成核验未发现需修复的实现缺陷；本记录不代替独立 QA 或 Leader 最终验收。
