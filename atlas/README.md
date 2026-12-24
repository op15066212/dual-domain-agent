# 双域协同 · 交互图谱

[在线打开图谱](https://op15066212.github.io/dual-domain-agent/) · [复制配套提示词](../PROMPT.md) · [查看设计规范](../README.md)

[返回当前设计](../README.md) · [按版本查看静态图与原始出处](../双域协同架构演化历史.md)

[查看当前流程图](../creator.svg)

从“成长检验”案例开始，点击“下一步”查看证据如何改变判断。图中绿点跟随当前步骤，橙色加号标明该版重点。案例是情境演示，不是性能测试。

离线使用时，在仓库首页选择 **Code → Download ZIP**，解压后打开 `atlas/v1-8.html`。

每个 HTML 都能单独离线使用；要在版本间切换，请将九个文件保留在同一目录。GitHub 的文件页展示源码，点击 **Download raw file** 也可单独下载。默认打开 1.8 正式版。

维护只改 [v1-8.html](v1-8.html)。从仓库根目录运行 `python examples/audit.py --write-atlas` 更新其他版本的独立 HTML，再运行 `python examples/audit.py` 核对。发布门禁拒绝过时副本；同一文件改名后仍会使用其内置的默认版本。

[发布工作流](../.github/workflows/contracts.yml)在 main 推送且离线测试通过后，按 [版本序列](../examples/audit.py) 取出对应 HTML，用最后一版生成首页，不再维护独立的发布分支。拉取请求仅测试，不发布。

## 各版案例索引

| 版本 | 流程图 | 在线案例 | 网页源码 |
|---|---|---|---|
| 1.0 | [查看 SVG](v1-0.svg) | [独立核验](https://op15066212.github.io/dual-domain-agent/v1-0.html) | [源码](v1-0.html) |
| 1.1 | [查看 SVG](v1-1.svg) | [当前理解](https://op15066212.github.io/dual-domain-agent/v1-1.html) | [源码](v1-1.html) |
| 1.2 | [查看 SVG](v1-2.svg) | [前提审查](https://op15066212.github.io/dual-domain-agent/v1-2.html) | [源码](v1-2.html) |
| 1.3 | [查看 SVG](v1-3.svg) | [失败诊断](https://op15066212.github.io/dual-domain-agent/v1-3.html) | [源码](v1-3.html) |
| 1.4 | [查看 SVG](v1-4.svg) | [方法追溯](https://op15066212.github.io/dual-domain-agent/v1-4.html) | [源码](v1-4.html) |
| 1.5 | [查看 SVG](v1-5.svg) | [支持关系](https://op15066212.github.io/dual-domain-agent/v1-5.html) | [源码](v1-5.html) |
| 1.6 | [查看 SVG](v1-6.svg) | [自主创造](https://op15066212.github.io/dual-domain-agent/v1-6.html) | [源码](v1-6.html) |
| 1.7 | [查看 SVG](v1-7.svg) | [共享预算](https://op15066212.github.io/dual-domain-agent/v1-7.html) | [源码](v1-7.html) |
| 1.8 | [查看 SVG](v1-8.svg) | [成长检验](https://op15066212.github.io/dual-domain-agent/v1-8.html) | [源码](v1-8.html) |
