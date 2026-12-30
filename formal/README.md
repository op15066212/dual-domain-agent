# 双域协同 2.0 · AWM 的 Lean 4 形式化

`cd formal && lake build` 构建 `AWM.lean`、`AWMBridge.lean` 和复用的 `DualDomain.lean`。后者的定理作为 AWM 工程接口的可检验约束，不是并列核心理论。逐版追溯见[继承账](../HISTORY.md)。

| 范围 | 形式化入口 | 不在证明之内 |
|---|---|---|
| 可说↔显形 | `Bridge.Fits`、`counterexample_refutes_fit`、`finite_replay_not_global`、`distinguishing_trial` | 外部观测真实性、好试验的自动生成 |
| 压缩与跨域 | `insufficient_view`、`map_trace`、`transfer_invariant` | 状态映射和交换律在现实中是否成立 |
| 原话、授权与交接 | `revisePromise`、`correction_needs_authority`、`Handoff.recover_iff` | 谁确实有权、更正文字是否真实 |
| 实物交付与额外创造 | `receipt_sound`、`extras_do_not_change_delivery`、`stale_or_wrong_artifact_rejected` | DOM、文件和人的体验是否真通过；证据字段由调用者核验 |
| 有范围的撤回、复用、成长 | `revision_coverage`、`repair_preserves_independent_support`、`bounded_trials`、`retired_not_reusable`、`Growth.accepted` | 依赖图完备、时间计费、未见任务的实际收益 |
| 候选比较 | `warranted`、`simpler_does_not_excuse_regression`、`incomparable_scopes_no_growth` | 评分是否可信、是否足够代表目标领域 |
| 历史机制的回归 | `evolution_retained`：十项保留义务均有模型内见证 | 历史取舍是否完整、宿主是否执行这些机制 |
| 任意有限轨迹 | `AWM.unreachable_if_observation_differs`，以及三槽和合成账本两例 | 未建模动作、费用或隐蔽状态 |

核心定理有公理输出。少特设、跨域稳定、高压缩；可重复检验、可形式验证、可修正，是比较模型的判据。形式验证核对明确前提下可陈述的结论；现实是否满足这些前提、试作是否有用、结果能否迁移，仍须独立复验。
