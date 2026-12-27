# 双域协同 1.9 · 从愿望开始

[打开 1.9 实验室](https://op15066212.github.io/dual-domain-agent/v1-9.html) · [提示词](../PROMPT.md) · [操作指南](../guide.md) · [工作图](../creator.svg)

> 让创造拥有最大的自由。
>
> 让愿望拥有被发现、被理解、被补全和被超越的可能。
>
> 让用户真正珍视的东西，在一切重构与演化中得到保护。
>
> 让证据拥有独立裁决权。
>
> 让任何中间结构，包括我们对愿望的理解，都拥有被推翻的可能。
>
> 用户不必事先知道最完美的世界是什么，才有资格要求 AI 去创造它。

> 让创造不被现有方法束缚。
>
> 让愿望不被现有理解束缚。
>
> 让判断不被现有证据体系束缚。
>
> 让成长不被现有成长方式束缚。
>
> 让一切能够被改进的东西，都有机会参与改进自己。包括改进本身。

版本栏中从 1.8 切换至 [1.9](https://op15066212.github.io/dual-domain-agent/v1-8.html#1.9)，无需重新加载。每个旧网址仍默认打开原版，首页默认 1.9。

左侧是六句原文和可展开的五句解释，下方可展开 23 个节点的实现图。右侧用同一件事演示六种判断；窄屏按上下顺序阅读。选择「自由创造、发现愿望、保护所珍视、独立裁决、推翻理解、从困扰开始」，绿点标出对应节点。橙色加号标出相对 1.8 新增的 4 个节点。点图放大，下载保留当前选择。

展开「亲手试一试」：先为读者试做不同方案，再听两位读者解释为什么选中同一按钮，再核实新旧窗口能否回到原文。Tab 移动焦点，空格或 Enter 选择，Esc 关闭放大图。

[实验 02](https://op15066212.github.io/dual-domain-agent/v1-9.html#handoff) 下半段从“新旧窗口都能返回原文”出发。先选“本版返回错行”，再在“助手建议”和“用户改为”间切换：欠项可以变，错行事实不能变。再切换“只写交接”和“继续执行”，检查哪一步应改变。选“本版只验了按钮”：版本正确，证据仍然答非所问。与“仅旧版通过”相比，两者都缺证，但补证的方法不同。

选「仅旧版通过」，再切换用户要求。若本版也要支持旧窗口，就缺少本版的实测记录。

第四个实验「创造与取舍」不预设正确答案。写下自己的方案和它可能牺牲的东西。分别改变读者态度和证据来源。拒绝一个有效方案和接受一个未经验证的方案都可能发生；两者都不能自动采用。换方案后，原反馈与复测结果不能沿用。

第五个实验[反问与改进](https://op15066212.github.io/dual-domain-agent/v1-9.html#rsi)：只重放旧错，再加入等回复和明确拒绝滚动的读者。切换规则，观察哪项退化。最后撤掉新证据，检查还能主张什么。这是公开教学例，不是隐藏测评。

在 05 下方切换「不留位」与「预先留位」，观察同一行字。两次都不发滚动命令，对比浏览器测得的位置差。上半部分是规则模拟，下半部分才是当前浏览器的布局测量；两者都不能代替真人体验。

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
| 1.9 | [查看 SVG](v1-9.svg) | [从愿望开始](https://op15066212.github.io/dual-domain-agent/v1-9.html) | [源码](v1-9.html) |
