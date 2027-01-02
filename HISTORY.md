# 1.0–1.9 → 2.0：继承账

双域协同 2.0 以 AWM（代数世界模型）为唯一核心理论。参看[两次敲击的案例](双域协同架构演化历史.md#构思阶段)。下表按版本列出方法变化。

逐版依据见[演化历史](双域协同架构演化历史.md)与[冻结图谱和案例](https://github.com/op15066212/dual-domain-agent/tree/d5081280403ae78513e241ec6ea28ca239e8f3c3/atlas)。旧方法怎样继续在两个域中使用，可以按下表逐项核对。

| 版本 | 旧错例揭露的区别 | 2.0 保留的位置 / Lean 可验边界 |
|---|---|---|
| 1.0 独立验收 | 有文件不等于能打开；自报不算完成 | 实物独验；`receipt_sound` 检查版本、对象、独立与整体。 |
| 1.1 理解可撤 | 初次理解不等于委托 | 双向往返；`history_and_suggestion_not_authority` 和 `correction_needs_authority`。 |
| 1.2 前提审查 | 题目表述不一定暴露真正约束 | 竞争模型和区分试验；`insufficient_view`。 |
| 1.3 三类修订 | 改办法、改判据、补证据作用不同 | 偏差诊断与 `counterexample_refutes_fit`；分类本身须审实际事例。 |
| 1.4 追溯方法 | 借用出处不等于验证适用性 | 记录版本、范围和依赖；`reusable` 与迁移的交换律。 |
| 1.5 支持关系 | 旧版反证失效不等于新版通过 | 支持关系撤回；`revision_coverage`、`repair_preserves_independent_support`、`AWM.Evidence.withdrawing_live_counter_requires_recheck`、`AWM.Evidence.independent_support_survives`。 |
| 1.6 造物 | 创造的副成果不能替代原题 | 两条交付记录；`extras_do_not_change_delivery`。 |
| 1.7 预算与退役 | 零成本追问不收敛；旧工具退役后不自动复活 | `bounded_trials`、`DualDomain.reserve_step`、`retired_not_reusable`。 |
| 1.8 成长 | 保存过工具不等于换题能用 | 可比预算下检验旧任务和新任务；`Growth.accepted`、`growth_rejects_regression`。 |
| 1.9 愿望与同题 | 照做可能失意，代决可能越权；交接不是续跑；开关通过不代表读者位置没丢 | 原话与珍视之物、两类反例、独验；`Handoff.recover_iff`、`distinguishing_trial`、`stale_or_wrong_artifact_rejected`。 |

横向接线：[`AWMLoop.lean`](formal/AWMLoop.lean) 把这些接口使用时最容易混淆的四件事接在一起：同题、独验、当前版本与承诺不变。十项变更各有模型内见证，不表示这些历史功能或使用者体验已由内核逐项验证。

## 2.0 对同题判据的修正

**检验方法本身。** 定稿将“理解结构、证明成立条件、认识边界”写进核心问题，并明确“让探索的方法，也成为探索的对象”。原有诊断样本只作回放。新旧量尺都要看基线和候选，先查差异来自观察、方法还是适用条件。详见[交叉对照](references/decision-boundaries.md#同一组记录用两把尺)。

1.0 的验收、1.5 的证据依赖和 1.9 的原始委托共同约束修订。旧协议只比较预测与观测，撤下“二者同题就足以归属原委托”的推断。保留局部比较及原始十版记录。见[换题反例与假设](references/decision-boundaries.md)。

[AWMProtocol.lean](formal/AWMProtocol.lean) 的 `history_connected` 把每项历史义务连到有效的 2.0 节点、原义务清单和模型内见证；网页的十项继承入口使用该映射。原图和案例本身仍是历史记录。

旧版站点已退役；[交互式演化史](https://op15066212.github.io/dual-domain-agent/#1.0) 仍逐版保留原图和案例。同一站点只维护一个历史查看器，历史材料不自动成为现行规则。

`AWM.Dual.evolution_retained` 核验十项已声明历史义务都有 2.0 模型内见证；它不证明历史叙述本身或实际部署已满足全部义务。

旧文原件：[1.0](https://github.com/op15066212/dual-domain-agent/tree/v1.0) · [1.5 长版说明](https://github.com/op15066212/dual-domain-agent/blob/d5081280403ae78513e241ec6ea28ca239e8f3c3/README-1.5.md) · [1.8](https://github.com/op15066212/dual-domain-agent/tree/604f163a51f1e940b804984524fa8ce9174a7f7f) · [1.9 原提示词](https://github.com/op15066212/dual-domain-agent/blob/8f16637e3d76770d25e23f96531ee2cf024492e3/PROMPT.md)。早期各版的原例、后续修订和本仓变更证据不混入现行提示词。

## AWM 来源

Guancheng Pan、Qixin Tan、Yang Yuan、Andrew Chi-Chih Yao（2026）。[Algebraic World Model: From Exploration to Proofs](https://arxiv.org/abs/2610.40503v2)，arXiv:2610.40503v2。

AWM（代数世界模型）由上述作者提出。本文的双域协同方法与案例属于本项目的应用与延伸。
