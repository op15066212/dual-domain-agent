import AWM
import DualDomain

/-! AWM 双域：可说的假设和显形的轨迹，借可反驳预测往返。
外部成果、授权和测量必须由调用方核验；本模块只证明给定接口内的关系。 -/
namespace AWM.Dual
universe u v w

/-- 同一动作接口：模型预测与独立取得的显形结果。 -/
structure Bridge (Action : Type u) (Observation : Type v) where
  predict : Action → Observation
  manifest : Action → Observation

def Bridge.Agrees (b : Bridge A O) (a : A) : Prop := b.predict a = b.manifest a

def Bridge.Fits (b : Bridge A O) (cases : List A) : Prop := ∀ a ∈ cases, b.Agrees a

/-- 预测须承担被实际结果推翻的风险。 -/
theorem counterexample_refutes_fit (b : Bridge A O) {cases : List A} {a : A}
    (used : a ∈ cases) (mismatch : ¬ b.Agrees a) : ¬ b.Fits cases :=
  fun fit => mismatch (fit a used)

/-- 新世界状态可能与旧状态有相同摘要，但不一定支持同一选择。 -/
theorem insufficient_view (view : W → O) (decide : W → Bool) (x y : W)
    (same : view x = view y) (different : decide x ≠ decide y) :
    ¬ ∃ recover : O → Bool, ∀ w, recover (view w) = decide w := by
  intro witness
  obtain ⟨recover, h⟩ := witness
  exact different ((h x).symm.trans ((congrArg recover same).trans (h y)))

/-- 共同拟合历史不应裁决未来。新试验至多证实两项互斥预测中的一项。 -/
theorem distinguishing_trial {p q observed : O} (different : p ≠ q) :
    ¬ (p = observed ∧ q = observed) :=
  fun ⟨hp, hq⟩ => different (hp.trans hq.symm)

/-- 旧案例、合成正例和真正的反例必须保留不同用途。 -/
theorem finite_replay_not_global :
    let b : Bridge Bool Bool := ⟨fun _ => false, id⟩
    b.Fits [false] ∧ ¬ b.Agrees true := by
  constructor
  · intro a h
    have : a = false := by simpa using h
    subst a
    rfl
  · intro h
    change false = true at h
    contradiction

/-- 同一关系跨模型迁移需要明确的状态映射和逐步交换律。 -/
theorem map_trace (step₁ : S → A → S) (step₂ : T → A → T) (map : S → T)
    (commutes : ∀ s a, map (step₁ s a) = step₂ (map s) a)
    (s : S) (trace : List A) :
    map (AWM.run step₁ s trace) = AWM.run step₂ (map s) trace := by
  induction trace generalizing s with
  | nil => rfl
  | cons a rest ih =>
    change map (AWM.run step₁ (step₁ s a) rest) = AWM.run step₂ (step₂ (map s) a) rest
    rw [ih, commutes]

theorem transfer_invariant (step₁ : S → A → S) (step₂ : T → A → T)
    (map : S → T) (view : T → O)
    (commutes : ∀ s a, map (step₁ s a) = step₂ (map s) a)
    (inv : ∀ s a, view (step₂ s a) = view s) (s : S) (trace : List A) :
    view (map (AWM.run step₁ s trace)) = view (map s) := by
  rw [map_trace step₁ step₂ map commutes]
  exact AWM.preserved_along_trace step₂ view inv (map s) trace

inductive Input (P : Type u) where
  | history (p : P)
  | suggestion (p : P)
  | correction (p : P)

def revisePromise (current : P) (authorized : Bool) : Input P → P
  | .history _ | .suggestion _ => current
  | .correction p => if authorized then p else current

theorem history_and_suggestion_not_authority (current proposed : P) (a : Bool) :
    revisePromise current a (.history proposed) = current ∧
    revisePromise current a (.suggestion proposed) = current := ⟨rfl, rfl⟩

theorem correction_needs_authority (current proposed : P) :
    revisePromise current false (.correction proposed) = current ∧
    revisePromise current true (.correction proposed) = proposed := ⟨rfl, rfl⟩

/-- 配置中的发布版本、验收对象、在用证据与整体验收分别检查。 -/
structure Receipt where
  version : Nat
  subject : Nat
  independent : Bool
  wholeArtifact : Bool
  evidenceLive : Bool

def Receipt.accepts (release subject : Nat) (r : Receipt) : Bool :=
  decide (r.version = release) && decide (r.subject = subject) &&
    r.independent && r.wholeArtifact && r.evidenceLive

theorem receipt_sound {r : Receipt} {release subject : Nat}
    (ok : r.accepts release subject = true) :
    r.version = release ∧ r.subject = subject ∧ r.independent = true ∧
    r.wholeArtifact = true ∧ r.evidenceLive = true := by
  simpa [Receipt.accepts, and_assoc] using ok

/-- 原题检查是独立义务；可选创造不能替代实物验收。 -/
def delivered (r : Receipt) (release subject : Nat) (_extras : Nat) : Bool :=
  r.accepts release subject

theorem extras_do_not_change_delivery (r : Receipt) (v s extra : Nat) :
    delivered r v s extra = delivered r v s 0 := rfl

theorem stale_or_wrong_artifact_rejected :
    delivered ⟨1, 7, true, true, true⟩ 2 7 9 = false ∧
    delivered ⟨2, 8, true, true, true⟩ 2 7 9 = false ∧
    delivered ⟨2, 7, true, false, true⟩ 2 7 9 = false := by decide

/-- 明确记录的依赖图只有覆盖实际依赖时，才能保证局部撤回不漏项。 -/
theorem revision_coverage {N : Type} {actual recorded : N → N → Prop}
    (complete : ∀ x y, actual x y → recorded x y) {x y : N}
    (affected : DualDomain.Reach actual x y) : DualDomain.Reach recorded x y :=
  DualDomain.impact_covered complete affected

theorem repair_preserves_independent_support (failed kept : DualDomain.Route)
    (remaining : List DualDomain.Route) (live : DualDomain.live kept = true) :
    DualDomain.judge ({failed with applicable := false} :: kept :: remaining) false = .supported := by
  apply (DualDomain.supported_iff _ _).mpr
  simp [live]

def TraceWithin (budget reserve : Nat) (costs : List Nat) : Prop :=
  (∀ cost ∈ costs, 0 < cost) ∧ costs.sum + reserve ≤ budget

theorem bounded_trials {budget reserve : Nat} {costs : List Nat}
    (h : TraceWithin budget reserve costs) : costs.length + reserve ≤ budget :=
  DualDomain.finite_trials costs budget reserve h.1 h.2

/-- 复用不是复活过期证据。scope 描述现在的适用性而非过去曾通过。 -/
def reusable (versionMatch scope dependencies retired : Bool) : Bool :=
  versionMatch && scope && dependencies && !retired

theorem retired_not_reusable (v s d : Bool) : reusable v s d true = false := by
  simp [reusable]

theorem growth_requires_live_evidence (before after : Growth.Scores) :
    ¬ Growth.accepted before after False :=
  Growth.stale_evidence before after

theorem growth_rejects_regression (before after : Growth.Scores) (evidence : Prop)
    (ok : Growth.accepted before after evidence) : after.retained ≤ before.retained := ok.2.1

/-- A candidate is compared only on one declared scope and budget. The scores describe
observations, not a universal metric; lower structural and regression losses are better. -/
structure Comparison where
  scope : Nat
  budget : Nat
  specialCases : Nat
  rules : Nat
  heldOutFailures : Nat
  oldFailures : Nat

def warranted (base next : Comparison) (externalCheck revisionTest : Prop) : Prop :=
  base.scope = next.scope ∧ base.budget = next.budget ∧ externalCheck ∧ revisionTest ∧
  next.specialCases ≤ base.specialCases ∧ next.rules ≤ base.rules ∧
  next.heldOutFailures ≤ base.heldOutFailures ∧ next.oldFailures ≤ base.oldFailures ∧
  (next.specialCases < base.specialCases ∨ next.rules < base.rules ∨
    next.heldOutFailures < base.heldOutFailures)

theorem simpler_does_not_excuse_regression {base next : Comparison} {h r : Prop}
    (regress : base.oldFailures < next.oldFailures) : ¬ warranted base next h r :=
  fun ok => (Nat.not_le_of_gt regress) ok.2.2.2.2.2.2.2.1

theorem incomparable_scopes_no_growth {base next : Comparison} {h r : Prop}
    (different : base.scope ≠ next.scope) : ¬ warranted base next h r :=
  fun ok => different ok.1

#print axioms transfer_invariant
#print axioms receipt_sound
#print axioms revision_coverage
#print axioms bounded_trials
/-! History is evidence about distinctions to preserve, not authority to execute. -/

inductive Inherited where
  | artifact | interpretation | assumptions | diagnosis | provenance
  | dependency | optionalCreation | budgetAndRetirement | growth | protectedWish
  deriving DecidableEq

def evolution : List Inherited :=
  [.artifact, .interpretation, .assumptions, .diagnosis, .provenance,
   .dependency, .optionalCreation, .budgetAndRetirement, .growth, .protectedWish]

/-- The types name obligations. A witness describes their implementation
in the current AWM interface rather than copying an old workflow. -/
def evolvedWitness : Inherited → Prop
  | .artifact => delivered ⟨2, 8, true, true, true⟩ 2 7 0 = false
  | .interpretation => revisePromise false true (.suggestion true) = false
  | .assumptions => ¬ ∃ f : Unit → Bool, ∀ b : Bool, f () = b
  | .diagnosis => let b : Bridge Bool Bool := ⟨fun _ => false, id⟩
                  b.Fits [false] ∧ ¬ b.Agrees true
  | .provenance => Receipt.accepts 2 7 ⟨1, 7, true, true, true⟩ = false
  | .dependency => ∀ (r s : DualDomain.Route) (rs : List DualDomain.Route),
      DualDomain.live s = true →
      DualDomain.judge ({r with applicable := false} :: s :: rs) false = .supported
  | .optionalCreation => ∀ r v s extra, delivered r v s extra = delivered r v s 0
  | .budgetAndRetirement => (∀ v s d, reusable v s d true = false) ∧
      ∀ b r cs, TraceWithin b r cs → cs.length + r ≤ b
  | .growth => ∀ a b, ¬ Growth.accepted a b False
  | .protectedWish => revisePromise true false (.correction false) = true

theorem evolution_has_witness (p : Inherited) : evolvedWitness p := by
  cases p with
  | artifact => exact stale_or_wrong_artifact_rejected.2.1
  | interpretation => rfl
  | assumptions => exact insufficient_view (fun _ : Bool => ()) id false true rfl (by decide)
  | diagnosis => exact finite_replay_not_global
  | provenance => exact stale_or_wrong_artifact_rejected.1
  | dependency => exact repair_preserves_independent_support
  | optionalCreation => exact extras_do_not_change_delivery
  | budgetAndRetirement => exact ⟨retired_not_reusable, fun _ _ _ => bounded_trials⟩
  | growth => exact growth_requires_live_evidence
  | protectedWish => rfl

theorem evolution_declares_every_obligation (p : Inherited) : p ∈ evolution := by
  cases p <;> decide

theorem evolution_retained (p : Inherited) : p ∈ evolution ∧ evolvedWitness p :=
  ⟨evolution_declares_every_obligation p, evolution_has_witness p⟩

#print axioms evolution_retained
end AWM.Dual
