# 双域协同 2.0 · AWM 的 Lean 模型

`AWM.lean` 是 2.0 的模型内证明；`DualDomain.lean` 是 1.9 留存的独立模型，不是 2.0 的第二核心。两者仍可构建。

| 声明 | 证明的内容 |
|---|---|
| `AWM.preserved_along_trace` | 如果每一步保持某个观测量，任意有限轨迹都保持它。 |
| `AWM.unreachable_if_observation_differs` | 目标的观测量不同，就能排除模型中的全部动作序列。 |
| `AWM.equal_total_does_not_decide_reachability` | 总量相同的目标可以一个可达、另一个不可达；右槽关系能区分。 |
| `AWM.counterexample_to_total_after_revision` | 增加一种动作后总量不再守恒，右槽仍不变。 |


同一个轨迹定理也用于第二个合成模型：`AWM.ledger_cannot_change_total` 证明在只有守恒划转的规则下，两个余额的总数不能改变。这不是金融制度结论；费用、外部入账或结算延迟都需要另行建模。

`cd formal && lake build` 同时构建 2.0 和保留的旧模型，并打印三个关键声明的公理依赖。Python 中的观测是合成的，只演示怎样区分模型内证明与模型外反例。Lean 没有证明某个真实环境满足这些前提，也没有证明 AWM 能普遍迁移。
