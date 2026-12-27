# 双域协同 1.9 · 发现愿望的造物者

[打开 1.9 实验室](https://op15066212.github.io/dual-domain-agent/v1-9.html) · [提示词](../PROMPT.md) · [操作指南](../guide.md) · [工作图](../creator.svg)

从版本栏选 **1.8 成长 → 1.9 愿望**，或使用左右方向键。切换只改变同一份图谱的版本与地址片段，不重新加载页面。可以直接把 [1.8 入口的 1.9 位置](https://op15066212.github.io/dual-domain-agent/v1-8.html#1.9) 发给别人。无片段时，各版原网址仍打开对应版本，首页默认显示 1.9。

1.9 保留 1.8 的 19 个图中节点，另加「照做反例、愿望发现、代决反例、同题检验」。橙色加号表示本版新增；绿色圆点跟随右侧案例的当前步骤。点图放大，下载保留当前选中的步骤。右侧「亲手试一试」可展开三个交互实验。Tab 移动焦点，空格或 Enter 选择，Esc 关闭放大图。

## 离线与维护

任一份 HTML 均包含十版。只维护 [v1-9.html](v1-9.html)，历史地址由同一源页生成，各文件仅初始选择不同。以 Node.js 26.15.1 LTS、Python 3.15.3 在可信仓库根执行：

```sh
node examples/atlas.mjs --write
python -B examples/audit.py --write-atlas
```

先更新当前版 SVG，再同步主图与各版本入口。对照 [文字图](../FLOW.md)，核准后更新其 LF SHA-256。运行 `node examples/atlas.mjs` 和 `python -B -m unittest discover -s tests`。main 检查通过后自动发布，拉取请求只检查。历史榜单不含 1.9。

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
| 1.9 | [查看 SVG](v1-9.svg) | [发现愿望与同题检验](https://op15066212.github.io/dual-domain-agent/v1-9.html) | [源码](v1-9.html) |
