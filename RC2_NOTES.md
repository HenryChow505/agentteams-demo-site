> 历史记录：本文描述更名前的基线或候选版。原路径、测试输出和摘要仅适用于当时的版本。当前标识、接口样例与复验结果见 [V2.0.0 归档说明](docs/release-2.0.0.md)。

# RC2 修正说明

版本 2.0.0-rc.2 / 202612151747-1.8.7-R2。修正基线 demo-185-rc1.zip SHA256：c294a017cf1c7e032df7c09576d3dcd5995d96813933ff348953f77f13223e0b。

- tests/test_frontend.py 文件读取与 Node 输出显式 UTF-8；原断言与覆盖不变。
- 首页与详情初始空闲且隐藏状态区，仅 JavaScript 请求期间显示加载与忙碌；成功、失败及重试保持原交互。
- 人物角色标签保持单行并缩小内边距；320/375 与断点静态预算回归通过，视觉间距尚待浏览器补验。
- 新增接口按请求分区验证；损坏文件和非法根结构仍全局500。项目缺字段仅影响项目区。
- 协作与流程按实际成员集合验证，移除QA后相关区500且无悬空成功响应；三个列表全空合法。

## 运行与回归

在本目录执行 python3 -B server.py --port 8001，浏览器通过 http://127.0.0.1:8001/ 访问。Windows 用 py -3 -B server.py --port 8001。Ctrl+C 停止。
执行 python3 -B -m unittest discover -s tests -v；Windows 用 py -3 -B -m unittest discover -s tests -v。网站仅需 Python 3.9+ 标准库；完整前端测试需已有 Node，缺失会跳过，不等于通过。本次 Linux / Python 3.11.2 / Node v22.22.3：49项通过、零跳过。

## 原件与清单

完整继承RC1全部27个文件路径。样例 data/site.json、contract-examples.json、legacy-team.json、原八项 tests/test_server.py 及产品原件均逐字节保留。baseline-manifest.json 仍描述历史V1基线，未重写为RC2清单。修改7个原文件（server.py、4个static文件、tests/test_frontend.py、README.md）及 VERSION.json、SOURCE_SHA256SUMS.txt；新增两份回归测试和本文。
SOURCE_SHA256SUMS.txt 覆盖包内除自身以外的全部文件（相对project根路径）；不含ZIP或包外证据。Linux在项目根执行 sha256sum -c SOURCE_SHA256SUMS.txt。其自身与全包路径/哈希见包外 FILE_LIST.json；ZIP SHA见包外 SHA256SUMS.txt，避免自引用循环。

## 必须补验

Windows 默认 GBK 真机、浏览器禁用JS、实际窄屏/桌面布局与标签到星形的间距、溢出、键盘及读屏均未测。GBK mock、DOM隔离及CSS静态检查不能替代真实验收。请按 ACCEPTANCE.md 与包外报告复验。用户授权缺 Windows/浏览器不阻塞；没有安装、联网、部署、推送或读取凭据。
