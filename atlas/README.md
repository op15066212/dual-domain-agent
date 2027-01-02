# 双域协同 2.0 · 图谱

## 两张图怎样读

[研究集合图](research.svg)标明三个主题的交集。恢复是一个例子。集合包含与证据强度见[研究地图](../AWM-map.md)。

[工作流程图](v2-0.svg)展示允许的转移。箭头不是必经步骤。反例与证据不足都可触发诊断，只有满足修订条件才能升版。直接交付需要独立整体验收，成长另做迁移对照。暂停、恢复和证据撤回在网页的工作状态说明中单列。

## 阅读与复验

[形成案例｜音乐是什么？](../双域协同架构演化历史.md#构思阶段) 用两次敲击说明顺序和间隔的区别。生成页入口为 `#origin`。

[配套案例｜时间和位置的配对](../misread.md) 见生成页 `#misread`。

首页与 `v2-0.html` 来自同一生成源。由首屏进入 `#map`，切换三槽案例的 11 步，检查当前节点与图中高亮一致。各屏默认等比显示全图，点图打开大图。用加减按钮调整大小，Esc 返回原位置。沿 `#principles` 和 `#proof` 查原文与适用范围。演化史菜单保留 1.0 到 1.9 直达链接，历史图版可放大，返回 2.0 不丢当前案例。

运行 `python -B examples/build_site.py` 后，在仓根用 `python -m http.server 8000 --bind 127.0.0.1 --directory _site` 提供本地预览。浏览器核对首页、直达页、`#protocol-details`、`#1.9` 及独立演化史的 `#handoff`、`#rsi`。检查 390、768、1440 px 与浏览器缩放 200%。键盘 Tab、Enter 和 Esc、触屏与鼠标应能完成同一路径。默认图内不得横滚或竖滚，放大后可平移，整页不得横滚。

## 文件与生成

- `v2-0.html` 是当前页，`graph.mjs` 是浏览器节点图、案例与静态 SVG 的共同模型。
- `v2-0.svg` 是无脚本的可下载图；仓根 `creator.svg` 供 README 和旧兼容链接。
- `evolution.html`、`history.mjs` 是唯一的演化史查看器与导航。顶部 1.0–1.9 在原页切换图和案例；没有 1.x 独立发布页。`history-prompt-1-9.txt` 仅作历史证物。[继承账](../HISTORY.md) 对照历史原件与 2.0。
- `node examples/atlas.mjs` 检查渲染与静态图一致。改图后先用 `node examples/atlas.mjs --print` 生成新 SVG，核对差异，再用 `python -B examples/audit.py --write-atlas` 更新兼容图。

## AWM 来源

Guancheng Pan、Qixin Tan、Yang Yuan、Andrew Chi-Chih Yao（2026）。[Algebraic World Model: From Exploration to Proofs](https://arxiv.org/abs/2610.40503v2)，arXiv:2610.40503v2。

AWM（代数世界模型）由上述作者提出。本文的双域协同方法与案例属于本项目的应用与延伸。
