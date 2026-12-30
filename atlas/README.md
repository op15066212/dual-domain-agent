# 双域协同 · 版本图谱

[2.0 · AWM（当前）](https://op15066212.github.io/dual-domain-agent/v2-0.html) · [1.9（历史）](https://op15066212.github.io/dual-domain-agent/v1-9.html)

- `v2-0.html`：2.0 源页；发布时用同一版本列表生成导航，1.9 后是 2.0。
- `v1-0.html` 到 `v1-9.html`：冻结的历史图谱；发布只增加通往 2.0 的入口。
- `prompt-1-9.txt`：冻结的历史提示词。2.0 的下载版由仓根 `PROMPT.md` 生成。
- `v2-0.svg` 是当前架构图，`../creator.svg` 是兼容入口。

根目录运行 `python -B examples/audit.py` 核对发布材料；`python -B examples/build_site.py` 生成 Pages 文件。只有明确更新投影时才运行 `python -B examples/audit.py --write-atlas`。
