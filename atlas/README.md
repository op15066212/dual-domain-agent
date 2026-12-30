# 双域协同 2.0 · 图谱

- `v2-0.html` 是当前页，`graph.mjs` 是浏览器节点图、案例与静态 SVG 的共同模型。
- `v2-0.svg` 是无脚本的可下载图；仓根 `creator.svg` 供 README 和旧兼容链接。
- 历史不是一组在用页面。过去的节点和案例在[继承账](../HISTORY.md)追溯，1.x 独立页面及 SVG 已退出发布。
- `node examples/atlas.mjs` 检查渲染与静态图一致。改图后先用 `node examples/atlas.mjs --print` 生成新 SVG，核对差异，再用 `python -B examples/audit.py --write-atlas` 更新兼容图。
