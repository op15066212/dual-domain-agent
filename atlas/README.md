# 双域协同 · 版本图谱

[2.0 · AWM（当前）](https://op15066212.github.io/dual-domain-agent/v2-0.html) · [1.9（历史）](https://op15066212.github.io/dual-domain-agent/v1-9.html)

- `v2-0.html` 是唯一维护的图谱源，首页和所有版本入口共用它。
- `v1-0.html` 到 `v1-9.html` 仅指定默认版本；顶部版本按钮和上一版／下一版在当前页切换，保留 `#1.8`、`#1.9`、`#2.0` 等定位。
- 1.9 保留原有 23 节点、案例和实验；2.0 使用独立绘制的 AWM 节点图，沿用同一布局、图例、放大和下载。
- `prompt-1-9.txt` 保留历史提示词；2.0 的下载版由仓根 `PROMPT.md` 生成。 `v2-0.svg` 和 `../creator.svg` 是未选中案例步骤的 2.0 节点图。

根目录运行 `python -B examples/audit.py` 核对发布材料；`python -B examples/build_site.py` 生成 Pages 文件。只有明确更新投影时才运行 `python -B examples/audit.py --write-atlas`。
