import AWMLoop
import AWMEvidence

/-! The canonical 2.0 atlas: labelled transitions, not instructions to change the
world. Inputs about authorization, observed artifacts and budgets are supplied
and checked by the caller. A transition moves the current focus; only reframe
can also change the model revision. Trial entry debits the shared budget. -/
namespace AWM.Protocol
open Lean (Json toJson)

inductive Node where
  | commission | understand | observe | model | trial | prove | check | compare | diagnose | deliver | reuse | grow
  deriving DecidableEq, Repr

def Node.id : Node → String
  | .commission => "commission"
  | .understand => "understand"
  | .observe => "observe"
  | .model => "model"
  | .trial => "trial"
  | .prove => "prove"
  | .check => "check"
  | .compare => "compare"
  | .diagnose => "diagnose"
  | .deliver => "deliver"
  | .reuse => "reuse"
  | .grow => "grow"

def Node.label : Node → String
  | .commission => "委托与珍视"
  | .understand => "当前理解"
  | .observe => "显形观察"
  | .model => "候选模型"
  | .trial => "试作与构造"
  | .prove => "条件证明"
  | .check => "独立复验"
  | .compare => "同题对照"
  | .diagnose => "诊断与撤回"
  | .deliver => "交付与创造"
  | .reuse => "追溯与复用"
  | .grow => "跨域成长"

def Node.note : Node → String
  | .commission => "原话、授权、约束与原验收"
  | .understand => "愿望可被发现；先审前提"
  | .observe => "原件、困扰、过程与实际后果"
  | .model => "共享规则；照做与代决反例"
  | .trial => "小样／区分试验；保留交付预算"
  | .prove => "Lean 核对前提与后果"
  | .check => "留出样本；核版本、对象、整体"
  | .compare => "这次观测和预测对的是同一件事吗？"
  | .diagnose => "改做法、改判据或补证据"
  | .deliver => "原题独验；额外成果另验"
  | .reuse => "依赖、适用范围、预算与退役"
  | .grow => "新任务改善，旧任务不退化"

def nodes : List Node := [.commission, .understand, .observe, .model, .trial, .prove, .check, .compare, .diagnose, .deliver, .reuse, .grow]

inductive Edge where
  | readWish | startObservation | hypothesize | prepareProof | tryArtifact | checkArtifact | testPrediction | returnCounter | useProof | useCheck | inspectMismatch | finishViaComparison | documentReuse | assessGrowth | reframe | retestTransfer | directDelivery | reuseDelivered
  deriving DecidableEq, Repr

def edges : List Edge := [.readWish, .startObservation, .hypothesize, .prepareProof, .tryArtifact, .checkArtifact, .testPrediction, .returnCounter, .useProof, .useCheck, .inspectMismatch, .finishViaComparison, .documentReuse, .assessGrowth, .reframe, .retestTransfer, .directDelivery, .reuseDelivered]

structure EdgeView where
  id : String
  source : Node
  target : Node
  requires : String
  purpose : String

def Edge.view : Edge → EdgeView
  | .readWish => ⟨"readWish", .commission, .understand, "已记录原委托", "提出可撤回的理解"⟩
  | .startObservation => ⟨"startObservation", .commission, .observe, "已记录委托；试探获准", "从显形域起步"⟩
  | .hypothesize => ⟨"hypothesize", .understand, .model, "用解释区分原话与推断", "提出候选，不确认为事实"⟩
  | .prepareProof => ⟨"prepareProof", .model, .prove, "前提写明；推导已有核验", "得到条件结论，不认定现实符合"⟩
  | .tryArtifact => ⟨"tryArtifact", .observe, .trial, "试探获准且保留原题预算", "动手试作并记录结果"⟩
  | .checkArtifact => ⟨"checkArtifact", .trial, .check, "观测来源可追溯，已有独立核验", "保留复验；符合当前证据代次方可恢复支持"⟩
  | .testPrediction => ⟨"testPrediction", .model, .trial, "当版预测；试探获准且有预算", "把事先预测交给试作"⟩
  | .returnCounter => ⟨"returnCounter", .trial, .model, "当版同题的独验反例", "提出替代模型，不冒充已验证"⟩
  | .useProof => ⟨"useProof", .prove, .compare, "当版推导已核，且预测与观察同题", "并列条件推导和实测结果"⟩
  | .useCheck => ⟨"useCheck", .check, .compare, "独验记录与当版预测同题", "分开该次符合和该次否定"⟩
  | .inspectMismatch => ⟨"inspectMismatch", .compare, .diagnose, "预测被反驳，或证据还不足", "查测量、规则、适用范围；仅撤回失据结论"⟩
  | .finishViaComparison => ⟨"finishViaComparison", .compare, .deliver, "当版同题符合，另有原题验收回执", "兑现原题；额外成果另验"⟩
  | .documentReuse => ⟨"documentReuse", .diagnose, .reuse, "版本、范围、依赖匹配；证据账支持，且未退役", "记录可复用的内容和边界"⟩
  | .assessGrowth => ⟨"assessGrowth", .deliver, .grow, "留出任务与旧任务在同口径、同预算复验", "只在实测范围报告成长"⟩
  | .reframe => ⟨"reframe", .diagnose, .understand, "诊断有记录，升版需当前委托的独验反例", "撤回失效依赖再返回理解；模型修订不改委托"⟩
  | .retestTransfer => ⟨"retestTransfer", .grow, .observe, "迁移条件已记录，试探获准且有预算", "换条件复验，不外推原结论"⟩
  | .directDelivery => ⟨"directDelivery", .observe, .deliver, "已有正确对象、当前版本的独立整体验收", "简单任务直接兑现，不强制建模"⟩

  | .reuseDelivered => ⟨"reuseDelivered", .deliver, .reuse, "版本、范围、依赖匹配；证据账支持，且未退役", "交付后只沉淀经核验且仍适用的方法"⟩

structure State where
  focus : Node
  work : AWM.Loop.Workspace
  remaining : Nat
  reserve : Nat
  ledger : AWM.Evidence.Ledger

structure Inputs where
  commissionRecorded : Bool
  trialAuthorized : Bool
  interpretationRecorded : Bool
  premisesExplicit : Bool
  derivationChecked : Bool
  observationRecorded : Bool
  diagnosisRecorded : Bool
  transferRecorded : Bool
  trialCost : Nat
  prediction : AWM.Loop.Prediction
  observation : AWM.Loop.Observation
  receipt : AWM.Dual.Receipt
  reuseVersion : Bool
  reuseScope : Bool
  reuseDependencies : Bool
  claimId : Nat
  changedDependencies : List AWM.Evidence.Key
  recheck : Option AWM.Evidence.Recheck
  retired : Bool
  before : AWM.Dual.Comparison
  after : AWM.Dual.Comparison
  independentComparison : Bool
  revisionTested : Bool

/-- Preserve exactly the distinctions observable by the specified interventions.
No stochastic or open-world minimality is assumed. -/
def Preserves {X I Y V : Type} (answer : X → I → Y) (view : X → V) : Prop :=
  ∀ x y, view x = view y → ∀ i, answer x i = answer y i

/-- The response profile is sufficient, and every sufficient view refines it. -/
theorem profile_coarsest {X I Y V : Type} (answer : X → I → Y) (view : X → V) :
    Preserves answer answer ∧
    (Preserves answer view ↔ ∀ x y, view x = view y → answer x = answer y) := by
  unfold Preserves
  simp [funext_iff]

/-- An observation certifies a label only against fixed external references. -/
def Identifies {K R : Type} (reference : K → R) (observed : R) (key : K) : Prop :=
  reference key = observed ∧ ∀ other, reference other = observed → other = key

theorem unique_version {K R : Type} {refs : K → R} {record : R} {a b : K}
    (first : Identifies refs record a) (second : Identifies refs record b) : a = b := by
  exact second.2 a first.1

def CanTry (s : State) (c : Inputs) : Prop :=
  c.trialAuthorized = true ∧ 0 < c.trialCost ∧ c.trialCost + s.reserve ≤ s.remaining

def SameTrial (s : State) (c : Inputs) : Prop :=
  c.prediction.revision = s.work.revision ∧ c.prediction.frame = c.observation.frame ∧
    c.observation.independentlyChecked = true ∧ c.prediction.frame.subject = s.work.promise

def CurrentCounter (s : State) (c : Inputs) : Prop :=
  c.prediction.revision = s.work.revision ∧
    AWM.Loop.compare c.prediction c.observation = .refuted

def guard : Edge → State → Inputs → Prop
  | .readWish, _, c => c.commissionRecorded = true
  | .startObservation, _, c => c.commissionRecorded = true ∧ c.trialAuthorized = true
  | .hypothesize, _, c => c.interpretationRecorded = true
  | .prepareProof, _, c => c.premisesExplicit = true ∧ c.derivationChecked = true
  | .tryArtifact, s, c => CanTry s c
  | .checkArtifact, s, c => c.observationRecorded = true ∧
      c.observation.independentlyChecked = true ∧ c.observation.frame.subject = s.work.promise
  | .testPrediction, s, c =>
      (c.prediction.revision = s.work.revision ∧ c.prediction.frame.subject = s.work.promise) ∧
      CanTry s c
  | .returnCounter, s, c => CurrentCounter s c ∧ c.prediction.frame.subject = s.work.promise
  | .useProof, s, c => c.premisesExplicit = true ∧ c.derivationChecked = true ∧ SameTrial s c
  | .useCheck, s, c => c.observationRecorded = true ∧ SameTrial s c
  | .inspectMismatch, s, c => c.prediction.revision = s.work.revision ∧
      c.prediction.frame.subject = s.work.promise ∧
      AWM.Loop.compare c.prediction c.observation ≠ .agrees
  | .finishViaComparison, s, c => SameTrial s c ∧ AWM.Loop.compare c.prediction c.observation = .agrees ∧ AWM.Loop.mayDeliver s.work c.receipt = true
  | .documentReuse, s, c | .reuseDelivered, s, c =>
      AWM.Dual.reusable c.reuseVersion c.reuseScope c.reuseDependencies c.retired = true ∧
      (s.ledger c.claimId).usable = true
  | .assessGrowth, _, c => AWM.Dual.warranted c.before c.after (c.independentComparison = true) (c.revisionTested = true)
  | .reframe, s, c => c.diagnosisRecorded = true ∧
      (CurrentCounter s c → c.prediction.frame.subject = s.work.promise)
  | .retestTransfer, s, c => c.transferRecorded = true ∧ CanTry s c
  | .directDelivery, s, c => AWM.Loop.mayDeliver s.work c.receipt = true

private def counterRecorded (s : State) (c : Inputs) : AWM.Evidence.Ledger :=
  s.ledger.recordCounter c.claimId ⟨.trial c.prediction.frame.trial, DualDomain.good, []⟩

def updateEvidence (e : Edge) (s : State) (c : Inputs) : AWM.Evidence.Ledger :=
  match e with
  | .returnCounter | .inspectMismatch =>
    if c.prediction.revision = s.work.revision ∧ AWM.Loop.compare c.prediction c.observation = .refuted
    then counterRecorded s c else s.ledger
  | .reframe =>
    if c.prediction.revision = s.work.revision ∧ AWM.Loop.compare c.prediction c.observation = .refuted
    then (counterRecorded s c).withdraw (.trial c.prediction.frame.trial :: c.changedDependencies)
    else s.ledger.withdraw c.changedDependencies
  | .checkArtifact =>
    match c.recheck with
    | some r =>
      if r.claimId = c.claimId ∧ r.support.origin = .trial c.observation.frame.trial
      then s.ledger.recheck s.work.promise s.work.revision r else s.ledger
    | none => s.ledger
  | _ => s.ledger

/-- Formal updates do not execute real operations and do not issue receipts. -/
def next (e : Edge) (s : State) (c : Inputs) : State :=
  ⟨e.view.target,
    if e = .reframe then AWM.Loop.revise s.work c.prediction c.observation else s.work,
    if e.view.target = .trial then s.remaining - c.trialCost else s.remaining, s.reserve, updateEvidence e s c⟩

def step (e : Edge) (s : State) (c : Inputs) (t : State) : Prop :=
  s.focus = e.view.source ∧ guard e s c ∧ t = next e s c

theorem step_respects_endpoints {e s c t} (h : step e s c t) :
    s.focus = e.view.source ∧ t.focus = e.view.target :=
  ⟨h.1, congrArg State.focus h.2.2⟩

theorem step_preserves_commission {e s c t} (h : step e s c t) :
    t.work.promise = s.work.promise := by
  rw [show t = next e s c from h.2.2]
  by_cases er : e = .reframe
  · simp [next, er, AWM.Loop.revision_preserves_promise]
  · simp [next, er]

theorem revision_change_requires_live_counter {e s c t} (h : step e s c t)
    (changed : t.work.revision ≠ s.work.revision) : e = .reframe ∧ CurrentCounter s c := by
  rw [show t = next e s c from h.2.2] at changed
  by_cases er : e = .reframe
  · by_cases counter : CurrentCounter s c
    · exact ⟨er, counter⟩
    · have fail : ¬ (c.prediction.revision = s.work.revision ∧
          AWM.Loop.compare c.prediction c.observation = .refuted) := counter
      exact False.elim (changed (by simp [next, er, AWM.Loop.revise, fail]))
  · exact False.elim (changed (by simp [next, er]))

/-- Local agreement on a frame alone does not bind it to the user's commission. -/
theorem revision_bound_to_commission {e s c t} (h : step e s c t)
    (changed : t.work.revision ≠ s.work.revision) :
    c.prediction.frame.subject = s.work.promise ∧
    c.observation.frame = c.prediction.frame ∧
    c.observation.independentlyChecked = true ∧ c.prediction.answer ≠ c.observation.answer := by
  obtain ⟨rfl, counter⟩ := revision_change_requires_live_counter h changed
  obtain ⟨same, checked⟩ := (AWM.Loop.refuted_iff _ _).mp counter.2
  exact ⟨h.2.1.2 counter, same.symm, checked⟩

theorem delivery_edges_require_receipt {e s c t} (h : step e s c t)
    (done : t.focus = .deliver) : AWM.Loop.mayDeliver s.work c.receipt = true := by
  have endpoint := (step_respects_endpoints h).2.symm.trans done
  cases e <;> simp [Edge.view] at endpoint
  · exact h.2.1.2.2
  · exact h.2.1

theorem recheck_step_needs_provenance {s c t} (h : step .checkArtifact s c t)
    (wasPending : (s.ledger c.claimId).pending = true)
    (cleared : (t.ledger c.claimId).pending = false) :
    ∃ r, c.recheck = some r ∧ r.claimId = c.claimId ∧
      r.support.origin = .trial c.observation.frame.trial ∧
      r.accepts s.work.promise s.work.revision (s.ledger c.claimId) = true := by
  rw [show t = next .checkArtifact s c from h.2.2] at cleared
  cases receipt : c.recheck with
  | none =>
    simp [next, updateEvidence, receipt, wasPending] at cleared
  | some r =>
    by_cases matched : r.claimId = c.claimId ∧ r.support.origin = .trial c.observation.frame.trial
    · by_cases valid : r.accepts s.work.promise s.work.revision (s.ledger c.claimId) = true
      · exact ⟨r, rfl, matched.1, matched.2, valid⟩
      · have route : (next .checkArtifact s c).ledger c.claimId =
            (s.ledger c.claimId).recheck s.work.promise s.work.revision r := by
          change updateEvidence .checkArtifact s c c.claimId = _
          rw [updateEvidence, receipt]
          dsimp only
          simp only [matched.1, matched.2, eq_self, and_self, ite_true, AWM.Evidence.Ledger.recheck]
        rw [route] at cleared
        simp [AWM.Evidence.Claim.recheck, valid, wasPending] at cleared
    · simp [next, updateEvidence, receipt, matched, wasPending] at cleared
theorem reuse_edges_require_live_support {e s c t} (h : step e s c t)
    (usingClaim : t.focus = .reuse) : (s.ledger c.claimId).usable = true := by
  have endpoint := (step_respects_endpoints h).2.symm.trans usingClaim
  cases e <;> simp [Edge.view] at endpoint
  · exact h.2.1.2
  · exact h.2.1.2

theorem revision_withdrawal_blocks_tested_claim {e s c t} (h : step e s c t)
    (changed : t.work.revision ≠ s.work.revision) : (t.ledger c.claimId).usable = false := by
  obtain ⟨edge, counter⟩ := revision_change_requires_live_counter h changed
  rw [show t = next e s c from h.2.2, edge]
  have hc : c.prediction.revision = s.work.revision ∧
      AWM.Loop.compare c.prediction c.observation = .refuted := counter
  simp only [next, updateEvidence, hc, ite_true, counterRecorded,
    AWM.Evidence.Ledger.withdraw, AWM.Evidence.Ledger.recordCounter]
  simp only [true_and, ite_true, AWM.Evidence.Ledger.withdraw, AWM.Evidence.Ledger.recordCounter]
  apply AWM.Evidence.cutting_recorded_counter_blocks_reuse
  · rfl
  · simp

theorem trial_edges_keep_reserve {e s c t} (h : step e s c t)
    (there : t.focus = .trial) :
    t.remaining = s.remaining - c.trialCost ∧ t.reserve = s.reserve ∧
      t.reserve ≤ t.remaining ∧ t.remaining < s.remaining := by
  have endpoint := (step_respects_endpoints h).2.symm.trans there
  have pay : CanTry s c := by
    cases e <;> simp [Edge.view] at endpoint
    · exact h.2.1
    · exact h.2.1.2
  have cost := DualDomain.reserve_step s.remaining s.reserve c.trialCost pay.2.1 pay.2.2
  rw [show t = next e s c from h.2.2]
  simp [next, endpoint, cost.1, cost.2]

theorem step_cannot_replenish_budget {e s c t} (h : step e s c t)
    (enough : s.reserve ≤ s.remaining) :
    t.reserve = s.reserve ∧ t.reserve ≤ t.remaining ∧ t.remaining ≤ s.remaining := by
  by_cases trial : t.focus = .trial
  · have pay := trial_edges_keep_reserve h trial
    exact ⟨pay.2.1, pay.2.2.1, Nat.le_of_lt pay.2.2.2⟩
  · have target : e.view.target ≠ .trial := fun ht => trial ((step_respects_endpoints h).2.trans ht)
    rw [show t = next e s c from h.2.2]
    simp [next, target, enough]
theorem step_revision_nondecreasing {e s c t} (h : step e s c t) :
    s.work.revision ≤ t.work.revision := by
  rw [show t = next e s c from h.2.2]
  by_cases repair : e = .reframe
  · by_cases counter : CurrentCounter s c
    · simp [next, repair, AWM.Loop.revise, CurrentCounter] at counter ⊢
      simp [counter, Nat.le_succ]
    · simp [next, repair, AWM.Loop.revise, CurrentCounter] at counter ⊢
      split <;> simp_all
  · simp [next, repair]

/-- Each record carries the actual edge and its inputs, so the same state
must end one step and start the next. -/
inductive Run : State → List (Edge × Inputs) → State → Prop where
  | nil (s : State) : Run s [] s
  | cons {s m t e c tail} : step e s c m → Run m tail t → Run s ((e, c) :: tail) t

theorem run_preserves_boundaries {s t trace} (h : Run s trace t)
    (reserveFits : s.reserve ≤ s.remaining) :
    t.work.promise = s.work.promise ∧ s.work.revision ≤ t.work.revision ∧
      t.reserve = s.reserve ∧ t.reserve ≤ t.remaining ∧ t.remaining ≤ s.remaining := by
  induction h with
  | nil => exact ⟨rfl, Nat.le_refl _, rfl, reserveFits, Nat.le_refl _⟩
  | cons first _ ih =>
      have budget := step_cannot_replenish_budget first reserveFits
      have later := ih budget.2.1
      exact ⟨later.1.trans (step_preserves_commission first),
        Nat.le_trans (step_revision_nondecreasing first) later.2.1,
        later.2.2.1.trans budget.1, later.2.2.2.1,
        Nat.le_trans later.2.2.2.2 budget.2.2⟩

theorem run_delivery_receipt_age {s m t trace e c}
    (h : Run s trace m) (reserveFits : s.reserve ≤ s.remaining)
    (last : step e m c t) (done : t.focus = .deliver) :
    s.work.revision ≤ c.receipt.version ∧
      (s.work.revision < m.work.revision → s.work.revision < c.receipt.version) := by
  have valid := AWM.Loop.delivery_requires_current_independent_whole
    (delivery_edges_require_receipt last done)
  rw [valid.1]
  exact ⟨(run_preserves_boundaries h reserveFits).2.1, fun changed => changed⟩
/-- A checked revision on either route forces a new whole-artifact receipt.
The caller still has to establish the real identity and independence of inputs. -/
theorem corrected_delivery {s a b m t initial suffix e c last finalInput}
    (budget : s.reserve ≤ s.remaining)
    (before : Run s initial a) (repair : step e a c b)
    (changed : b.work.revision ≠ a.work.revision)
    (after : Run b suffix m) (finish : step last m finalInput t) (done : t.focus = .deliver) :
    c.observation.frame.subject = s.work.promise ∧
    c.observation.independentlyChecked = true ∧
    (b.ledger c.claimId).usable = false ∧
    finalInput.receipt.subject = s.work.promise ∧ a.work.revision < finalInput.receipt.version ∧
    finalInput.receipt.independent = true ∧ finalInput.receipt.wholeArtifact = true ∧
    finalInput.receipt.evidenceLive = true := by
  have pre := run_preserves_boundaries before budget
  have post := run_preserves_boundaries after (step_cannot_replenish_budget repair pre.2.2.2.1).2.1
  obtain ⟨subject, frame, checked, _⟩ := revision_bound_to_commission repair changed
  have reject := revision_withdrawal_blocks_tested_claim repair changed
  have valid := AWM.Loop.delivery_requires_current_independent_whole (delivery_edges_require_receipt finish done)
  have strict := Nat.lt_of_le_of_ne (step_revision_nondecreasing repair) (Ne.symm changed)
  rw [frame, subject, pre.1, valid.2.1, post.1, step_preserves_commission repair, pre.1, valid.1]
  exact ⟨rfl, checked, reject, rfl, Nat.lt_of_lt_of_le strict post.2.1, valid.2.2⟩

theorem diagram_closed (e : Edge) :
    e ∈ edges ∧ e.view.source ∈ nodes ∧ e.view.target ∈ nodes := by
  cases e <;> decide

theorem nodes_complete (n : Node) : n ∈ nodes := by cases n <;> decide
theorem diagram_labels_unique :
    (nodes.map Node.id).Nodup ∧ (edges.map (fun e => e.view.id)).Nodup := by decide

def location : AWM.Dual.Inherited → Node
  | .artifact => .deliver
  | .interpretation => .understand
  | .assumptions => .model
  | .diagnosis => .diagnose
  | .provenance => .reuse
  | .dependency => .diagnose
  | .optionalCreation => .deliver
  | .budgetAndRetirement => .reuse
  | .growth => .grow
  | .protectedWish => .compare

def historyTitles : List String :=
  ["独立验收", "理解可撤", "前提审查", "三类修订", "追溯方法", "支持关系", "额外创造", "预算与退役", "成长检验", "愿望与同题"]

theorem history_connected (h : AWM.Dual.Inherited) :
    h ∈ AWM.Dual.evolution ∧ location h ∈ nodes ∧ AWM.Dual.evolvedWitness h := by
  have p := AWM.Dual.evolution_retained h
  exact ⟨p.1, nodes_complete _, p.2⟩

theorem history_has_ten_entries :
    historyTitles.length = AWM.Dual.evolution.length ∧ historyTitles.length = 10 := by decide

def nodeJson (n : Node) : Json :=
  Json.mkObj [("id", toJson n.id), ("label", toJson n.label), ("note", toJson n.note)]

def edgeJson (e : Edge) : Json :=
  let v := e.view
  Json.mkObj [("id", toJson v.id), ("from", toJson v.source.id), ("to", toJson v.target.id),
    ("requires", toJson v.requires), ("purpose", toJson v.purpose)]

def historyJson : List Json :=
  (historyTitles.zip AWM.Dual.evolution).zipIdx.map fun ((title, h), i) =>
    Json.mkObj [("version", toJson s!"1.{i}"), ("label", toJson title),
      ("node", toJson (location h).id)]

def certificate : Json :=
  Json.mkObj [("version", toJson "2.0"), ("nodes", toJson (nodes.map nodeJson)),
    ("edges", toJson (edges.map edgeJson)), ("history", toJson historyJson),
    ("evidenceDemo", toJson AWM.Evidence.demoJson)]

#print axioms step_preserves_commission
#print axioms revision_change_requires_live_counter
#print axioms revision_bound_to_commission
#print axioms corrected_delivery
#print axioms profile_coarsest
#print axioms unique_version
#print axioms delivery_edges_require_receipt
#print axioms trial_edges_keep_reserve
#print axioms step_cannot_replenish_budget
#print axioms run_preserves_boundaries
#print axioms run_delivery_receipt_age
#print axioms diagram_closed
#print axioms history_connected
#print axioms reuse_edges_require_live_support
#print axioms revision_withdrawal_blocks_tested_claim

end AWM.Protocol
