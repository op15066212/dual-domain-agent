import AWMProtocol

open Lean
namespace AWM.Lifecycle

/-- IDs and scope are externally attested. Equality does not authenticate an
    identity, establish independence, or authorize a real action. -/
structure View where
  commission : Nat
  authority : Nat
  revision : Nat
  focus : String
  remaining : Nat
  reserve : Nat
  evidence : List (Nat × Nat)
  deriving DecidableEq, Repr, ToJson, FromJson

structure Checkpoint where
  ticket : Nat
  view : View
  deriving DecidableEq, Repr, ToJson, FromJson

inductive Phase where
  | working
  | saved (snapshot : Checkpoint)
  | recovered (snapshot : Checkpoint)
  deriving DecidableEq

/-- External IDs for the question, trial conditions and expected distinction. -/
structure TrialKey where
  question : Nat
  conditions : Nat
  expectedDifference : Nat
  deriving DecidableEq

structure State where
  core : AWM.Protocol.State
  authority : Nat
  claims : List Nat
  phase : Phase := .working
  usedTickets : List Nat := []
  extraSubjects : List (Nat × TrialKey) := []
  growthTrials : List Nat := []

def State.view (s : State) : View :=
  ⟨s.core.work.promise, s.authority, s.core.work.revision, s.core.focus.id,
    s.core.remaining, s.core.reserve, s.claims.map fun id ↦ (id, (s.core.ledger id).generation)⟩

def State.live (s : State) : Bool :=
  s.claims.all fun id ↦ (s.core.ledger id).usable

def recoverCheck (offered : Checkpoint) (saved : Option Checkpoint) (current : View)
    (live : Bool) (used : List Nat) : Bool :=
  decide (saved = some offered ∧ offered.view = current ∧ offered.ticket ∉ used) && live

theorem recoverCheck_iff {offered saved current live used} :
    recoverCheck offered saved current live used = true ↔
      (saved = some offered ∧ offered.view = current ∧ offered.ticket ∉ used) ∧ live = true := by
  simp [recoverCheck]

/-- Instantiate the existing preservation theorem for the actual resume decision.
    Live evidence and the consumed-ticket ledger are decision inputs, not cached verdicts. -/
theorem checkpoint_decisions_faithful (saved : Option Checkpoint) :
    Handoff.faithful State.view
      (fun s (request : Checkpoint × Bool × List Nat) ↦
        recoverCheck request.1 saved s.view request.2.1 request.2.2) := by
  intro x y same
  funext request
  simpa only using congrArg (fun v ↦ recoverCheck request.1 saved v request.2.1 request.2.2) same

theorem recover_cannot_use_other_scope {offered saved current live used}
    (h : recoverCheck offered saved current live used = true) :
    offered.view.commission = current.commission ∧ offered.view.authority = current.authority ∧
    offered.view.revision = current.revision ∧ offered.view.remaining = current.remaining := by
  rw [(recoverCheck_iff.mp h).1.2.1]
  exact ⟨rfl, rfl, rfl, rfl⟩

structure ComparisonFrame where
  retainedSet : Nat
  transferSet : Nat
  conditions : Nat
  budget : Nat
  deriving DecidableEq, Repr

structure GrowthTrial where
  id : Nat
  baselineRevision : Nat
  candidateRevision : Nat
  beforeFrame : ComparisonFrame
  afterFrame : ComparisonFrame
  before : AWM.Dual.Comparison
  after : AWM.Dual.Comparison
  claim : Nat
  independent : Bool

def growthCheck (g : GrowthTrial) (current : Nat) (live : Bool) : Bool :=
  decide (g.beforeFrame = g.afterFrame ∧ g.candidateRevision = current ∧
    g.baselineRevision < g.candidateRevision ∧ g.beforeFrame.retainedSet ≠ g.beforeFrame.transferSet ∧
    g.after.heldOutFailures < g.before.heldOutFailures) && (live && g.independent)

structure Extra where
  id : Nat
  scope : Nat
  key : TrialKey
  cost : Nat
  /-- A failed experiment still costs resources but has no success receipt. -/
  receipt : Option AWM.Dual.Receipt

def extraCheck (s : State) (x : Extra) : Prop :=
  x.scope = s.authority ∧ x.id ≠ s.core.work.promise ∧
  (x.id ∉ s.extraSubjects.map Prod.fst ∧ x.key ∉ s.extraSubjects.map Prod.snd) ∧
  0 < x.cost ∧ x.cost + s.core.reserve ≤ s.core.remaining ∧
  match x.receipt with
  | none => True
  | some r => r.accepts s.core.work.revision x.id = true

inductive Event where
  | work (edge : AWM.Protocol.Edge) (inputs : AWM.Protocol.Inputs)
  | save (checkpoint : Checkpoint)
  | restore (checkpoint : Checkpoint)
  | resume (checkpoint : Checkpoint) (edge : AWM.Protocol.Edge) (inputs : AWM.Protocol.Inputs)
  | extra (entry : Extra)
  | withdraw (keys : List AWM.Evidence.Key)
  | growth (trial : GrowthTrial) (inputs : AWM.Protocol.Inputs)

/-- The existing graph supplies real modeled work steps; no second copy of its edges.
    Growth cannot bypass the comparative record via an ordinary work step. -/
inductive Step : State → Event → State → Prop where
  | work (s : State) {e c t} : s.phase = .working → e ≠ .assessGrowth →
      AWM.Protocol.step e s.core c t → Step s (.work e c) {s with core := t}
  | save (s : State) (p : Checkpoint) : s.phase = .working → p.view = s.view →
      p.ticket ∉ s.usedTickets → s.live = true → Step s (.save p) {s with phase := .saved p}
  | restore (s : State) (p : Checkpoint) : s.phase = .saved p →
      recoverCheck p (some p) s.view s.live s.usedTickets = true →
      Step s (.restore p) {s with phase := .recovered p}
  | resume (s : State) (p : Checkpoint) {e c t} : s.phase = .recovered p →
      recoverCheck p (some p) s.view s.live s.usedTickets = true → e ≠ .assessGrowth →
      AWM.Protocol.step e s.core c t →
      Step s (.resume p e c) {s with core := t, phase := .working, usedTickets := p.ticket :: s.usedTickets}
  | extra (s : State) (x : Extra) : s.phase = .working → extraCheck s x →
      Step s (.extra x) {s with core := {s.core with remaining := s.core.remaining - x.cost}, extraSubjects := (x.id, x.key) :: s.extraSubjects}
  | growth (s : State) (g : GrowthTrial) {c t} : s.phase = .working →
      growthCheck g s.core.work.revision (s.core.ledger g.claim).usable = true →
      g.id ∉ s.growthTrials → g.claim = c.claimId → g.before = c.before → g.after = c.after →
      g.beforeFrame.budget = g.before.budget →
      AWM.Protocol.step .assessGrowth s.core c t →
      Step s (.growth g c) {s with core := t, growthTrials := g.id :: s.growthTrials}
  | withdraw (s : State) (keys : List AWM.Evidence.Key) :
      Step s (.withdraw keys) {s with core := {s.core with ledger := s.core.ledger.withdraw keys}}

inductive Run : State → List Event → State → Prop where
  | nil (s : State) : Run s [] s
  | cons {s e m es t} : Step s e m → Run m es t → Run s (e :: es) t

theorem step_accountability {s e t} (h : Step s e t) :
    t.core.work.promise = s.core.work.promise ∧ t.authority = s.authority ∧
    t.core.remaining ≤ s.core.remaining := by
  cases h with
  | work _ _ h | resume _ _ _ _ h | growth _ _ _ _ _ _ _ _ h =>
    refine ⟨AWM.Protocol.step_preserves_commission h, rfl, ?_⟩
    rw [h.2.2]
    dsimp [AWM.Protocol.next]
    split
    · exact Nat.sub_le ..
    · exact Nat.le_refl _
  | save | restore | withdraw => exact ⟨rfl, rfl, Nat.le_refl _⟩
  | extra => exact ⟨rfl, rfl, Nat.sub_le ..⟩

theorem run_accountability {s es t} (h : Run s es t) :
    t.core.work.promise = s.core.work.promise ∧ t.authority = s.authority ∧
    t.core.remaining ≤ s.core.remaining := by
  induction h with
  | nil => exact ⟨rfl, rfl, Nat.le_refl _⟩
  | cons h _ tail =>
    obtain ⟨a, b, c⟩ := step_accountability h
    exact ⟨tail.1.trans a, tail.2.1.trans b, Nat.le_trans tail.2.2 c⟩

theorem resume_consumes_ticket {s p e c t} (h : Step s (.resume p e c) t) :
    p.ticket ∈ t.usedTickets ∧ t.phase = .working ∧ p.view = s.view ∧ s.live = true := by
  cases h with
  | resume _ _ check _ _ => exact ⟨List.mem_cons_self, rfl, (recoverCheck_iff.mp check).1.2.1,
    (recoverCheck_iff.mp check).2⟩

theorem used_ticket_rejected (p : Checkpoint) (s : State) (used : p.ticket ∈ s.usedTickets) :
    recoverCheck p (some p) s.view s.live s.usedTickets = false := by
  simp [recoverCheck, used]

theorem step_preserves_used_ticket {s e t ticket} (step : Step s e t)
    (used : ticket ∈ s.usedTickets) : ticket ∈ t.usedTickets := by
  cases step
  case resume => exact List.mem_cons_of_mem _ used
  all_goals exact used

theorem run_preserves_used_ticket {s es t ticket} (run : Run s es t)
    (used : ticket ∈ s.usedTickets) : ticket ∈ t.usedTickets := by
  induction run with
  | nil => exact used
  | cons h _ tail => exact tail (step_preserves_used_ticket h used)

theorem replay_rejected_after_run {s es t} (run : Run s es t) (p : Checkpoint)
    (used : p.ticket ∈ s.usedTickets) : recoverCheck p (some p) t.view t.live t.usedTickets = false :=
  used_ticket_rejected p t (run_preserves_used_ticket run used)

theorem extra_keeps_main_work {s x t} (h : Step s (.extra x) t) :
    t.core.work = s.core.work ∧ t.core.focus = s.core.focus ∧
      t.core.remaining = s.core.remaining - x.cost ∧ x.id ≠ s.core.work.promise := by
  cases h with
  | extra _ _ check => exact ⟨rfl, rfl, rfl, check.2.1⟩

theorem extra_trial_deduplicated {s x t} (h : Step s (.extra x) t) :
    x.key ∈ t.extraSubjects.map Prod.snd ∧
      ∀ next, next.key = x.key → ¬ extraCheck t next := by
  cases h with
  | extra =>
    constructor
    · exact List.mem_cons_self
    · intro next same allowed
      exact allowed.2.2.1.2 (same ▸ List.mem_cons_self)

theorem growth_needs_comparable_live_data {s g c t} (h : Step s (.growth g c) t) :
    g.beforeFrame = g.afterFrame ∧ g.candidateRevision = s.core.work.revision ∧
      g.beforeFrame.retainedSet ≠ g.beforeFrame.transferSet ∧
      g.after.heldOutFailures < g.before.heldOutFailures ∧
      (s.core.ledger g.claim).usable = true ∧
      AWM.Dual.warranted g.before g.after (c.independentComparison = true) (c.revisionTested = true) := by
  cases h with
  | growth _ _ check _ _ hb ha _ step =>
    simp [growthCheck] at check
    rcases check with ⟨⟨frames, revision, _, distinct, improves⟩, live, _⟩
    exact ⟨frames, revision, distinct, improves, live, hb ▸ ha ▸ step.2.1⟩

theorem step_preserves_reserve {s e t} (h : Step s e t) (bound : s.core.reserve ≤ s.core.remaining) :
    t.core.reserve = s.core.reserve ∧ t.core.reserve ≤ t.core.remaining := by
  cases h with
  | work _ _ h | resume _ _ _ _ h | growth _ _ _ _ _ _ _ _ h =>
    have b := AWM.Protocol.step_cannot_replenish_budget h bound
    exact ⟨b.1, b.2.1⟩
  | save | restore | withdraw => exact ⟨rfl, bound⟩
  | extra _ _ check =>
    exact ⟨rfl, Nat.le_sub_of_add_le (Nat.add_comm .. ▸ check.2.2.2.2.1)⟩

theorem run_preserves_reserve {s es t} (h : Run s es t) (bound : s.core.reserve ≤ s.core.remaining) :
    t.core.reserve = s.core.reserve ∧ t.core.reserve ≤ t.core.remaining := by
  induction h with
  | nil => exact ⟨rfl, bound⟩
  | cons h _ tail =>
    obtain ⟨a, b⟩ := step_preserves_reserve h bound
    obtain ⟨c, d⟩ := tail b
    exact ⟨c.trans a, d⟩

theorem extra_receipt_is_separate {s x t r} (h : Step s (.extra x) t) (receipt : x.receipt = some r) :
    r.accepts s.core.work.revision x.id = true ∧ x.id ≠ s.core.work.promise := by
  cases h with
  | extra _ _ check => exact ⟨by simpa [receipt] using check.2.2.2.2.2, check.2.1⟩

#print axioms checkpoint_decisions_faithful
#print axioms recover_cannot_use_other_scope
#print axioms run_accountability
#print axioms resume_consumes_ticket
#print axioms used_ticket_rejected
#print axioms growth_needs_comparable_live_data
#print axioms run_preserves_reserve
#print axioms extra_receipt_is_separate
#print axioms extra_trial_deduplicated
#print axioms replay_rejected_after_run

namespace Demo
open AWM.Protocol
private def base : AWM.Dual.Comparison := ⟨4, 4, 2, 3, 2, 0⟩
private def candidate : AWM.Dual.Comparison := ⟨4, 4, 1, 3, 1, 0⟩
private def inputs : Inputs where
  commissionRecorded := true
  trialAuthorized := true
  interpretationRecorded := true
  premisesExplicit := false
  derivationChecked := false
  observationRecorded := false
  diagnosisRecorded := false
  transferRecorded := false
  trialCost := 1
  prediction := AWM.Loop.predictShortcut 2 false
  observation := AWM.Loop.sample
  receipt := ⟨2, 7, true, true, true⟩
  reuseVersion := true
  reuseScope := true
  reuseDependencies := true
  claimId := 9
  changedDependencies := []
  recheck := none
  retired := false
  before := base
  after := candidate
  independentComparison := true
  revisionTested := true

private def claim : AWM.Evidence.Claim :=
  {supports := [⟨.trial 24, DualDomain.good, [.assumption 3]⟩]}

private def start : State :=
  ⟨⟨.commission, ⟨7, 2⟩, 5, 2, fun id ↦ if id = 9 then claim else {}⟩, 4, [9], .working, [], [], []⟩

private def diagnosed : AWM.Protocol.State := {start.core with focus := .diagnose}

private def counterFor (subject : Nat) : Inputs :=
  {inputs with
    diagnosisRecorded := true
    prediction := ⟨⟨subject, 0, 1⟩, 2, false⟩
    observation := ⟨⟨subject, 0, 1⟩, true, true⟩}

/-- Even independent observations can be about the wrong commission. -/
theorem subject_swap :
    CurrentCounter diagnosed (counterFor 9) ∧
    ¬ guard .reframe diagnosed (counterFor 9) ∧
    guard .reframe diagnosed (counterFor 7) ∧
    (AWM.Protocol.next .reframe diagnosed (counterFor 7)).work.revision = 3 := by
  unfold AWM.Protocol.guard CurrentCounter
  decide

private def checkpoint : Checkpoint := ⟨17, start.view⟩
private def saved : State := {start with phase := .saved checkpoint}
private def restored : State := {saved with phase := .recovered checkpoint}
private def continued : State := {restored with
  core := AWM.Protocol.next .startObservation restored.core inputs
  phase := .working
  usedTickets := checkpoint.ticket :: restored.usedTickets}
private def invalidated : State :=
  {saved with core := {saved.core with ledger := saved.core.ledger.withdraw [.assumption 3]}}

theorem handoff_runs : Run start [.save checkpoint, .restore checkpoint,
    .resume checkpoint .startObservation inputs] continued := by
  refine .cons (.save start checkpoint rfl rfl (by decide) (by decide)) ?_
  refine .cons (.restore saved checkpoint rfl (by decide)) ?_
  exact .cons (.resume restored checkpoint rfl (by decide) (by decide) ⟨rfl, ⟨rfl, rfl⟩, rfl⟩) (.nil continued)

private def mayResume (s : State) : Bool :=
  recoverCheck checkpoint (some checkpoint) s.view s.live s.usedTickets

theorem withdrawn_rejected : mayResume invalidated = false := by decide
theorem replay_rejected : recoverCheck checkpoint (some checkpoint) restored.view restored.live
    continued.usedTickets = false := by decide

private def frame : ComparisonFrame := ⟨31, 41, 13, base.budget⟩
private def assessment : GrowthTrial :=
  ⟨51, 1, 2, frame, frame, base, candidate, 9, true⟩
private def comparisonState : State := {start with core := {start.core with focus := .deliver}}
private def growthNext : State :=
  {comparisonState with core := AWM.Protocol.next .assessGrowth comparisonState.core inputs, growthTrials := [51]}

theorem growth_runs : Step comparisonState (.growth assessment inputs) growthNext := by
  refine .growth comparisonState assessment rfl (by decide) (by decide) rfl rfl rfl rfl ?_
  exact ⟨rfl, by unfold AWM.Protocol.guard AWM.Dual.warranted; decide, rfl⟩

private def failedExtra : Extra := ⟨28, 4, ⟨8, 2, 3⟩, 1, none⟩
private def afterExtra : State := {continued with
  core := {continued.core with remaining := continued.core.remaining - failedExtra.cost}
  extraSubjects := [(failedExtra.id, failedExtra.key)]}

theorem failed_extra_runs : Step continued (.extra failedExtra) afterExtra :=
  .extra continued failedExtra rfl (by simp only [extraCheck, failedExtra]; decide)

private def row (id label : String) (accepted : Bool) : Json :=
  Json.mkObj [("id", toJson id), ("label", toJson label), ("accepted", toJson accepted)]

def cases : List Json := [
  row "current" "当前检查点" (mayResume restored),
  row "wrong-subject" "错对象" (mayResume {restored with core := {restored.core with work := ⟨8, 2⟩}}),
  row "wrong-scope" "错授权范围" (mayResume {restored with authority := 5}),
  row "stale-version" "旧版本" (mayResume {restored with core := {restored.core with work := ⟨7, 3⟩}}),
  row "withdrawn" "证据已撤回" (mayResume invalidated),
  row "replay" "重复执行" (recoverCheck checkpoint (some checkpoint) restored.view restored.live continued.usedTickets),
  row "replenished" "填回预算" (mayResume {restored with core := {restored.core with remaining := 6}}),
  row "growth-comparable" "同条件且留出任务改善" (growthCheck assessment 2 start.live),
  row "growth-different-budget" "对照预算不同"
    (growthCheck {assessment with afterFrame := {frame with budget := 5}} 2 start.live),
  row "growth-stale-evidence" "对照证据失效" (growthCheck assessment 2 invalidated.live),
  row "growth-only-compression" "只有规则简化，留出任务没改善"
    (growthCheck {assessment with after := {candidate with heldOutFailures := base.heldOutFailures}} 2 start.live),
  row "growth-reused-training" "拿旧题当留出题"
    (let same := {frame with transferSet := frame.retainedSet}
     growthCheck {assessment with beforeFrame := same, afterFrame := same} 2 start.live)]
/-- Executable public fixture for the separate-process handoff; no host writes. -/
def savedJson : Json := toJson checkpoint

structure Import where
  checkpoint : Checkpoint
  usedTickets : List Nat
  deriving FromJson

/-- The executable fixture returns a successor only with a proof that the actual
    protocol step holds. The proof is erased when the fixture prints its receipt. -/
private def resumeObservation (s : State) (p : Checkpoint) :
    Option { t : State // Step s (.resume p .startObservation inputs) t } := do
  if phase : s.phase = .recovered p then
    if check : recoverCheck p (some p) s.view s.live s.usedTickets = true then
      if focus : s.core.focus = .commission then
        let next : State := {s with
          core := AWM.Protocol.next .startObservation s.core inputs
          phase := .working
          usedTickets := p.ticket :: s.usedTickets}
        have edge : AWM.Protocol.step .startObservation s.core inputs next.core :=
          ⟨focus, ⟨rfl, rfl⟩, rfl⟩
        some ⟨next, .resume s p phase check (by decide) edge⟩
      else none
    else none
  else none

def importCheckpoint (mode : String) (request : Import) : Json :=
  let base := if mode = "withdrawn" then invalidated else restored
  let current := {base with usedTickets := request.usedTickets}
  match resumeObservation current request.checkpoint with
  | some result => Json.mkObj [
      ("accepted", toJson true), ("focus", toJson result.val.core.focus.id),
      ("remaining", toJson result.val.core.remaining), ("usedTickets", toJson result.val.usedTickets)]
  | none => Json.mkObj [("accepted", toJson false)]

end Demo

private def transition (i a b gate effect check : String) : Json := Json.mkObj [
  ("id", toJson i), ("from", toJson a), ("to", toJson b), ("requires", toJson gate),
  ("update", toJson effect), ("verification", toJson check)]

/-- Presentation reads these labels and results, not a separately implemented decision rule. -/
def certificate : Json := Json.mkObj [
  ("transitions", toJson [
    transition "save" "工作中" "已保存" "同委托、授权、版本、位置、证据代次及预算；证据有效、票据未用"
      "冻结检查点，不推进业务状态" "Step.save",
    transition "restore" "已保存" "已恢复" "检查点确由本次保存；当前状态与凭据一致，证据有效、票据未用"
      "进入已恢复，不推进业务状态" "recoverCheck_iff",
    transition "resume" "已恢复" "工作中" "再核对检查点，下一条业务边本身也须满足守卫"
      "执行一条原图谱转移并消耗票据" "resume_consumes_ticket",
    transition "withdraw" "任一阶段" "原阶段" "记录受影响的依赖键"
      "只更新证据账；旧检查点不能代替复验" "Demo.withdrawn_rejected",
    transition "extra" "工作中" "工作中" "授权范围相同、正成本不侵占保留额、对象与原委托不同，且未重复对象或同问题、条件、预期差异的试探；成功需自己的当前回执"
      "成功或失败都扣共享预算；不改原任务版本或当前节点" "extra_keeps_main_work",
    transition "growth" "交付与创造" "跨域成长" "同条件、同题组、同预算；当前候选版与独立有效对照相连；旧能力不退化，另一个留出题组实测改善"
      "沿原成长边推进并登记对照编号" "growth_needs_comparable_live_data"]),
  ("cases", toJson Demo.cases)]

#print axioms Demo.subject_swap
#print axioms Demo.handoff_runs
#print axioms Demo.withdrawn_rejected
#print axioms Demo.replay_rejected
#print axioms Demo.growth_runs
#print axioms Demo.failed_extra_runs

end AWM.Lifecycle
