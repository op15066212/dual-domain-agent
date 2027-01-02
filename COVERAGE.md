# 双域协同 2.0 · 覆盖与边界

**身处不断变化的世界，我们怎样获得可靠的知识？自己的行动改变了什么，什么证据会让我们改判？**

**哪些规则生成了眼前的现象，又排除了哪些可能？换一种表示、行动顺序或规则，什么仍然成立？**

双域协同 2.0 是工作框架，AWM 是唯一核心理论。「已接入」只指所列的状态和守卫，不等于现实已验证。适用条件、观测、推导与授权各自出证。

## 主流程对照

自我约束的验收分两层。发布时逐段核对[定稿原文](PROMPT.md)，缺句、重复、错序均拒绝。实际行为用[新旧量尺交叉对照](references/decision-boundaries.md#同一组记录用两把尺)，不能从数量或得分变化推出能力提升。

[同题核验与消融试验](references/decision-boundaries.md)把对象归属、证据身份和修订后交付接在一起。对应 AWM.Protocol.profile_coarsest、unique_version、revision_bound_to_commission、corrected_delivery 与 AWM.Lifecycle.Demo.subject_swap。

| 用户原意或规则 | 状态 | 可核验定义或命题 | 接入的状态、转移和数据 | 网页、提示词与正反例 | 外部前提或最小补验 |
| --- | --- | --- | --- | --- | --- |
| 两域都可起步，预测送到实物，反例带回模型 | 已接入 | AWM.Protocol.guard、revision_change_requires_live_counter | readWish 与 startObservation 双入口；testPrediction、returnCounter、reframe | 双域图和提示词「试探」「修正」；当版反例推进，旧版反例不推进 | 模型不执行现实动作；确认观察对应实物 |
| 愿望、原委托与授权不被覆写 | 已接入 | AWM.Lifecycle.run_accountability、AWM.Dual.history_and_suggestion_not_authority | 委托、授权域为跨步不变量；试作另查授权 | 工作状态转移和原话优先条款；错授权范围拒绝 | 编号不能证明身份或授权；用户确权改委托另立任务 |
| 竞争模型和区分试验，无法区分就保留候选 | 已接入 | AWM.Loop.trial_distinguishes、held_out_requires_distinct_trial | SameTrial 核版本、同一试验框架和独验；CurrentCounter 核当前反例 | 捷径合成例与提示词「检验」；两模型预测不同；发现样本不是留出验证 | 候选是否穷尽、条件是否控制住，不由这次试验保证 |
| 明示前提、区分条件证明和现实吻合 | 已接入 | AWM.Protocol.guard 的 prepareProof 和 useProof；AWM.Loop.old_no_route | 推导已查、前提显式；对照仍须同题独验 | 条件证明节点、提示词「证明」；仅有推导不能走对照边 | 真实性与通用现实主张不能以布尔记录代替证明 |
| 同题独验，检查实物、对象、版本和整体 | 已接入 | AWM.Protocol.delivery_edges_require_receipt、AWM.Dual.receipt_sound | finishViaComparison 和 directDelivery 均要当前委托回执 | 两条交付路径；捷径观察不能代替验收；旧版回执拒绝 | 现实独立性、身份、实际入口和作品质量须另验 |
| 原题和额外成果分账，失败计成本 | 已接入 | AWM.Lifecycle.extra_keeps_main_work、extra_receipt_is_separate | Step.extra 单列对象；成功回执对应该对象；失败也扣共享预算 | 分账边、提示词「额外创造独立验收」；Demo.failed_extra_runs | 探索价值、是否成功及成果质量由实际条件决定 |
| 保存、恢复、续跑；交接不是再授权 | 已接入 | AWM.Lifecycle.checkpoint_decisions_faithful、recoverCheck_iff、resume_consumes_ticket | 分阶段并重查委托、授权、位置、版本、证据代次、预算和已用票据 | 交接三条边；node examples/check_handoff.mjs；错对象、旧版、已撤回和重复拒绝 | 样本不是宿主生产恢复；外部负责真实状态来源和事务持久化 |
| 先留主任务预算；按问题、条件和预期差异去重 | 已接入 | AWM.Lifecycle.run_preserves_reserve、extra_trial_deduplicated、AWM.Protocol.trial_edges_keep_reserve | 每次试作正成本；登记额外试验键和已用票据，不能补回预算 | 分账边与预算反例；提示词预算条款 | 试验键要在输入侧归一；不能靠换编号掩盖同一试探 |
| 沿依赖撤回，反例失效不自动恢复 | 已接入 | AWM.Evidence.Claim.withdraw、withdrawal_does_not_clear_pending、AWM.Lifecycle.Demo.withdrawn_rejected | withdraw 可在暂停期间更新证据；checkArtifact 要新独验 | 撤回复验案例；无关支持保留，当前已撤回检查点拒绝 | 依赖键须覆盖实际可达传递依赖，独立支持须能区分来源 |
| 复用核版本、范围、依赖；退役不复活 | 已接入 | AWM.Dual.reusable、retired_not_reusable、AWM.Protocol.guard | documentReuse、reuseDelivered 查版本、范围、依赖、退役和活证据 | 复用边与历史落点；有历史不表示可复用 | 从真实来源校条件；依赖缺件或成环不可提交成功布尔值 |
| 可比条件下换题改善，旧能力不退化 | 已接入 | AWM.Lifecycle.growth_needs_comparable_live_data、AWM.Dual.warranted | Step.growth 绑定基线和当前版、对照记录和主张；同题组、条件、预算 | 成长边与案例；换预算或失据拒绝；Demo.growth_runs | 真正跨域、独立对照与改善效果须另作留出试验 |
| 泛化到任意多个候选，不从有限试验断定唯一模型 | 缺口 | AWM.Loop.trial_distinguishes 已给两候选局部判据 | 状态记录当次预测与观察，不保存候选集淘汰覆盖率 | 捷径例只区分两个模型 | 加第三个与其中一个预测相同的模型，先核实不能宣称唯一胜者 |
| 现实授权、观测真实性、独立性、作品质量 | 外部前提 | AWM.Dual.Receipt.accepts 只核对输入字段 | 证据来源和回执签发者在协议外 | 案例标合成；不冒用实际用户会话 | 独立查来源、许可和产品行为，不能由模型内证明推出 |

## 十版继承

[逐版继承账](HISTORY.md)保留旧图、反例与案例。网页的历史到节点映射由 Lean 的 historyJson 导出；继承不代表旧提示词继续授权。

| 版本 | 继承要点 | 核验落点 |
| --- | --- | --- |
| 1.0 | 实物独验 | 交付守卫查对象、版本、独立与整体 |
| 1.1 | 理解可动，不覆写委托 | 双入口；修订和续跑保持原委托 |
| 1.2 | 多模型和关键前提 | 同题区分、观察不足拒认作否定 |
| 1.3 | 偏差诊断与修订 | 活反例才可推进模型；诊断是否正确由事实复查 |
| 1.4 | 追溯、复用与适用范围 | 查版本、范围、依赖和证据 |
| 1.5 | 按依赖撤回和复核 | 保留无关支持；旧反例消失不解复核 |
| 1.6 | 创造与原委托分账 | 不同对象、各自回执、失败计成本 |
| 1.7 | 预算与退役 | 保留预算、正成本、退役拒绝 |
| 1.8 | 旧能力不退化与留出改善 | 同口径对照和有效证据 |
| 1.9 | 愿望与同题保真 | 同一委托、授权、位置、版本、预算下才可续跑 |

核验入口和模型边界见 [Lean 说明](formal/README.md)。

## AWM 来源

Guancheng Pan、Qixin Tan、Yang Yuan、Andrew Chi-Chih Yao（2026）。[Algebraic World Model: From Exploration to Proofs](https://arxiv.org/abs/2610.40503v2)，arXiv:2610.40503v2。

AWM（代数世界模型）由上述作者提出。本文的双域协同方法与案例属于本项目的应用与延伸。
