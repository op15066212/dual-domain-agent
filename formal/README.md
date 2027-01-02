# 双域协同 2.0 · AWM 的 Lean 4 形式化 [原论文 ↗](https://arxiv.org/abs/2610.40503v2 "Pan 等，2026 · AWM 原论文")

在 `formal/` 运行 `lake build`。[`AWMLoop.lean`](AWMLoop.lean) 把不同版本、同题试探、独立观测、修订和实物交付接成一条可检查的链；`AWM.lean`、`AWMBridge.lean`、`DualDomain.lean` 提供局部定理和历史接口。旧模块的复用不构成第二核心理论；逐版见[继承账](../HISTORY.md)。

[AWMProtocol.lean](AWMProtocol.lean) 定义 12 个节点、18 条转移及 1.0–1.9 的继承落点。模型内的动作包括移动当前节点、扣试作预算、维护证据账，以及在有当版同题反例时推进模型版本；不会自动执行现实动作或签发回执。`ExportAWM.lean` 生成网页协议和合成案例数据。根目录 `node examples/atlas.mjs --lean` 对照实际 Lean 输出、网页数据与 SVG 箭头。

[新旧规则与假设](../references/decision-boundaries.md)列出 profile_coarsest 的试探范围、unique_version 的参照前提和 corrected_delivery 的整条路径。subject_swap 是两份材料同时换题的正反例。单独调用 Loop.revise 或 Protocol.next 不含完整守卫。

[AWMLifecycle.lean](AWMLifecycle.lean) 包装原图谱，不复制 18 条业务边。保存和恢复不推进业务节点；续跑重新核对检查点及原业务守卫，成功才登记已用票据。额外结果单列对象和回执；失败扣账；成长保留可比对照编号，只走原有的成长边。根目录运行 `node examples/check_handoff.mjs`，把公开检查点交给独立进程；成功时由协议计算下一状态并给出该步的 Lean 证明，再用此次实际回执中的票据账拒绝重复。它演示单写者、固定公共任务，不声称宿主已有事务级恢复。官网、流程和提示词的转移条款由同一 Lean 导出数据交叉核对；各项覆盖及现实前提见 [COVERAGE.md](../COVERAGE.md)。

[AWMEvidence.lean](AWMEvidence.lean) 是按主张记录的证据账。修正按失效来源和依赖撤回，仍可用的独立支持不受影响；活反例或待复核标记会挡住复用。恢复须交新试验的独验记录，核委托、主张、模型版本、证据代次和来源。证据代次记录账本改动，和模型版本分开；旧反例撤回、复用版本相符、交付已经通过，都不能单独恢复可用状态。依赖清单须覆盖实际可达的传递依赖，是否填全不由 Lean 代证。

多步协议 `Run` 要求上一步的终态就是下一步的起态。已证明：整条路径保持原委托和预留，不补回已经花掉的共享预算，版本不会倒退；路径上若已升版，最后一次交付不能使用起始版本的回执。网页构建将同一份 SVG 和 Lean 导出的转移表直接写入 HTML，图和表不依赖浏览器脚本加载。

| 范围 | 形式化入口 | 不在证明之内 |
|---|---|---|
| 2.0 双域往返 | `AWM.Loop.trial_distinguishes`、`wrong_frame_is_untested`、`stale_prediction_cannot_revise`、`revision_preserves_promise`、`delivery_requires_current_independent_whole`、`revision_rejects_old_receipt` | 试验框是否标对、独立性和实物验收是否属实 |
| 预算内捷径与网页 | `AWM.Loop.old_no_route`、`shortcut_within_budget`、`shortcut_refutes_then_agrees`、`discovery_replay_not_held_out`；根目录运行 `node examples/atlas.mjs --lean` 核对网页 JSON 与 Lean 输出 | 同一合成样本用于修正规则，不是留出验证；无跨域实测 |
| 可说↔显形 | `Bridge.Fits`、`counterexample_refutes_fit`、`finite_replay_not_global`、`distinguishing_trial` | 外部观测真实性、好试验的自动生成 |
| 压缩与跨域 | `insufficient_view`、`map_trace`、`transfer_invariant` | 状态映射和交换律在现实中是否成立 |
| 原话、授权与交接 | `revisePromise`、`correction_needs_authority`、`Handoff.recover_iff` | 谁确实有权、更正文字是否真实 |
| 实物交付与额外创造 | `receipt_sound`、`extras_do_not_change_delivery`、`stale_or_wrong_artifact_rejected` | DOM、文件和人的体验是否真通过；证据字段由调用者核验 |
| 有范围的撤回、复用、成长 | `revision_coverage`、`repair_preserves_independent_support`、`bounded_trials`、`retired_not_reusable`、`Growth.accepted` | 依赖图完备、时间计费、未见任务的实际收益 |
| 候选比较 | `warranted`、`simpler_does_not_excuse_regression`、`incomparable_scopes_no_growth` | 评分是否可信、是否足够代表目标领域 |
| 历史机制的回归 | `evolution_retained`：十项保留义务均有模型内见证 | 历史取舍是否完整、宿主是否执行这些机制 |
| 任意有限轨迹 | `AWM.unreachable_if_observation_differs`，以及三槽和合成账本两例 | 未建模动作、费用或隐蔽状态 |

核心定理有公理输出。少特设，保区别，跨域稳定，高压缩。可重复检验，可形式验证，可持续修正。让探索的方法，也成为探索的对象。形式验证核对明确前提下可陈述的结论；现实是否满足这些前提、试作是否有用、结果能否迁移，仍须独立复验。

**验收边界。** 这里形式化的是明确的规则与可核验的证据关系，不是把整站叙述当作定理。网页的条件短句解释 Lean 的前提，不另外定义条件。口头意图如何发现、证据是否可信、授权是否真实、作品是否合意，以及跨域效果，仍要在任务现场独立检验。

## AWM 来源

Guancheng Pan、Qixin Tan、Yang Yuan、Andrew Chi-Chih Yao（2026）。[Algebraic World Model: From Exploration to Proofs](https://arxiv.org/abs/2610.40503v2)，arXiv:2610.40503v2。

AWM（代数世界模型）由上述作者提出。本文的双域协同方法与案例属于本项目的应用与延伸。
