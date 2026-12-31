# 双域协同 2.0 · 图谱

## 阅读与复验

[形成案例｜音乐是什么？](../双域协同架构演化历史.md#构思阶段) 讲述提出者先后换用的五套指导方法和两次追问。在生成页从“演化史 → 形成案例”或 `#origin` 打开。1.0 至 1.9 的核心是可废止推理，2.0 的唯一核心是 AWM。

[配套案例｜调度助手的两次误读](../misread.md) 从“演化史 → 误读案例”或 `#misread` 进入。可以只给读者看交接摘要，请读者回答四个问题，再回到形成案例核对。

首页与 `v2-0.html` 来自同一生成源。由首屏进入 `#map`，切换三槽案例的 11 步，检查当前节点与图中高亮一致。各屏默认等比显示全图，点图打开大图。用加减按钮调整大小，Esc 返回原位置。沿 `#principles` 和 `#proof` 查原文与适用范围。演化史菜单保留 1.0 到 1.9 直达链接，历史图版可放大，返回 2.0 不丢当前案例。

运行 `python -B examples/build_site.py` 后，在仓根用 `python -m http.server 8000 --bind 127.0.0.1 --directory _site` 提供本地预览。浏览器核对首页、直达页、`#protocol-details`、`#1.9` 及独立演化史的 `#handoff`、`#rsi`。检查 390、768、1440 px 与浏览器缩放 200%。键盘 Tab、Enter 和 Esc、触屏与鼠标应能完成同一路径。默认图内不得横滚或竖滚，放大后可平移，整页不得横滚。

## 文件与生成

- `v2-0.html` 是当前页，`graph.mjs` 是浏览器节点图、案例与静态 SVG 的共同模型。
- `v2-0.svg` 是无脚本的可下载图；仓根 `creator.svg` 供 README 和旧兼容链接。
- `evolution.html`、`history.mjs` 是唯一的演化史查看器与导航。顶部 1.0–1.9 在原页切换图和案例；没有 1.x 独立发布页。`history-prompt-1-9.txt` 仅作历史证物。[继承账](../HISTORY.md) 对照历史原件与 2.0。
- `node examples/atlas.mjs` 检查渲染与静态图一致。改图后先用 `node examples/atlas.mjs --print` 生成新 SVG，核对差异，再用 `python -B examples/audit.py --write-atlas` 更新兼容图。
