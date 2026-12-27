import Std

/- 双域协同 1.9 · 愿望、交接保真、核验与成长。外界输入由调用者提供。 -/
namespace DualDomain

-- 一条证据可以仍为真，但它与当前主张的联系已经失效。
structure Route where
  observed : Bool
  applicable : Bool
  undercut : Bool

def live (r : Route) := r.observed && r.applicable && !r.undercut
inductive Verdict where
  | unknown | supported | refuted | disputed
  deriving DecidableEq, Repr

def judge (routes : List Route) (counter : Bool) : Verdict :=
  match routes.any live, counter with
  | true, false => .supported
  | true, true => .disputed
  | false, true => .refuted
  | false, false => .unknown

theorem supported_iff (rs : List Route) (c : Bool) :
    judge rs c = .supported ↔ rs.any live = true ∧ c = false := by
  unfold judge
  cases rs.any live <;> cases c <;> simp

theorem blocked_by_counter (rs : List Route) :
    judge rs true ≠ .supported := by
  intro h
  exact Bool.noConfusion ((supported_iff rs true).mp h).2

-- 砍断一条推断与删除整组证据效果不同。
theorem undercut_skips (r : Route) (rs : List Route) (c : Bool) :
    judge ({r with undercut := true} :: rs) c = judge rs c := by
  simp [judge, live]

theorem independent_survives (r s : Route) (rs : List Route) (h : live s = true) :
    judge ({r with undercut := true} :: s :: rs) false = .supported := by
  rw [undercut_skips, supported_iff]
  simp [h]

theorem recompute (rs : List Route) :
    judge rs false = .supported ↔ ∃ r ∈ rs, live r = true := by
  rw [supported_iff]
  simp

def good : Route := ⟨true, true, false⟩
theorem no_automatic_restore :
    judge [good] false = .supported ∧ judge [good] true = .disputed ∧
    judge [{good with applicable := false}] false = .unknown := by decide

-- 无法区分两个世界的观察，无法单独判定两者不同的性质。
theorem blind {W O : Type} (obs : W → O) (goal : W → Bool)
    (x y : W) (same : obs x = obs y) (diff : goal x ≠ goal y) :
    ¬ ∃ f : O → Bool, ∀ w, f (obs w) = goal w := by
  rintro ⟨f, hf⟩
  exact diff ((hf x).symm.trans ((congrArg f same).trans (hf y)))

-- 依赖方向为依据 → 依赖它的判断。允许任意长度的有限路径。
inductive Reach {N : Type} (edge : N → N → Prop) (a : N) : N → Prop where
  | start : Reach edge a a
  | step {b c} : Reach edge a b → edge b c → Reach edge a c

theorem impact_covered {N : Type} {actual logged : N → N → Prop}
    (cover : ∀ x y, actual x y → logged x y) {x y : N}
    (hit : Reach actual x y) : Reach logged x y := by
  induction hit with
  | start => exact .start
  | step _ e ih => exact .step ih (cover _ _ e)

theorem hidden_edge :
    Reach (fun a b : Bool => a ≠ b) false true ∧
    ¬ Reach (fun _ _ : Bool => False) false true := by
  constructor
  · exact .step .start (by decide)
  · intro h
    cases h with
    | step _ e => exact e.elim

-- 必要项均需在同一版本成立，体验以约定的评价结果作输入。
structure Item where
  version : Nat
  result : Verdict

def fits (v : Nat) (i : Item) : Bool :=
  decide (i.version = v ∧ i.result = .supported)

def ready (v : Nat) (xs : List Item) (whole : Bool) :=
  !xs.isEmpty && xs.all (fits v) && whole

def release (checked sent : Nat) (xs : List Item) (whole authorized : Bool) :=
  ready checked xs whole && authorized && decide (checked = sent)

theorem release_sound {v w : Nat} {xs : List Item} {g a : Bool}
    (h : release v w xs g a = true) :
    v = w ∧ a = true ∧ g = true ∧ xs ≠ [] ∧
      ∀ i ∈ xs, i.version = w ∧ i.result = .supported := by
  simp [release, ready, fits, List.all_eq_true] at h
  obtain ⟨⟨⟨⟨hne, hall⟩, hg⟩, ha⟩, heq⟩ := h
  subst w
  exact ⟨rfl, ha, hg, hne, hall⟩

def sample : List Item := [⟨7, judge [good] false⟩]
theorem consistent_witness :
    release 7 7 sample true true = true ∧
    release 7 7 sample true false = false ∧
    release 7 8 sample true true = false ∧
    release 7 7 [] true true = false := by decide

theorem splice_fails :
    ¬ ∃ v, ready v [⟨1, .supported⟩, ⟨2, .supported⟩] true = true := by
  rintro ⟨v, h⟩
  simp [ready, fits] at h
  omega

-- 两个局部检查通过，接口不相容，删掉整体验收就会误放行。
theorem parts_insufficient :
    let xs := sample ++ sample
    xs.all (fits 7) = true ∧ ready 7 xs false = false := by decide

theorem local_not_global :
    let score (x : Bool) := if x then 2 else 1
    (∀ x ∈ [false], score x ≤ score false) ∧ score false < score true := by
  simp

-- 原题的必交项由调用者确定，可选发现不能替代它们。
def mayReport (original : Bool) (_optional : Nat) : Bool := original

theorem extras_cannot_rescue (n : Nat) : mayReport false n = false := rfl

-- 共享预算：一次合法探索付正整数成本，并保留必要开销。
theorem reserve_step (b r c : Nat) (hc : 0 < c) (fit : c + r ≤ b) :
    r ≤ b - c ∧ b - c < b := by omega

theorem finite_trials (costs : List Nat) (b r : Nat)
    (pos : ∀ c ∈ costs, 0 < c) (fit : costs.sum + r ≤ b) :
    costs.length + r ≤ b := by
  have bound : costs.length ≤ costs.sum := by
    clear fit
    induction costs with
    | nil => simp
    | cons a xs ih =>
      have ha : 0 < a := pos a (by simp)
      have ht := ih (fun c h => pos c (by simp [h]))
      simp only [List.length_cons, List.sum_cons]
      omega
  omega

theorem free_steps_break_limit :
    [0, 0, 0].sum + 2 ≤ (2 : Nat) ∧ [0, 0, 0].length + 2 > 2 := by decide

end DualDomain


-- 直接运行本文件即可复核所有定理依赖。
#print axioms DualDomain.supported_iff
#print axioms DualDomain.blocked_by_counter
#print axioms DualDomain.undercut_skips
#print axioms DualDomain.independent_survives
#print axioms DualDomain.recompute
#print axioms DualDomain.no_automatic_restore
#print axioms DualDomain.blind
#print axioms DualDomain.impact_covered
#print axioms DualDomain.hidden_edge
#print axioms DualDomain.release_sound
#print axioms DualDomain.consistent_witness
#print axioms DualDomain.splice_fails
#print axioms DualDomain.parts_insufficient
#print axioms DualDomain.local_not_global
#print axioms DualDomain.extras_cannot_rescue
#print axioms DualDomain.reserve_step
#print axioms DualDomain.finite_trials
#print axioms DualDomain.free_steps_break_limit

namespace Growth

structure Scores where
  retained : Nat
  transfer : Nat

def accepted (before after : Scores) (live : Prop) : Prop :=
  live ∧ after.retained ≤ before.retained ∧ after.transfer < before.transfer

theorem storage_only (s : Scores) (live : Prop) : ¬ accepted s s live := by
  intro h
  exact Nat.lt_irrefl _ h.2.2

theorem stale_evidence (a b : Scores) : ¬ accepted a b False := by
  intro h
  exact h.1

theorem regression_blocks (a b : Scores) (live : Prop)
    (worse : a.retained < b.retained) : ¬ accepted a b live := by
  intro h
  exact Nat.not_lt_of_ge h.2.1 worse

theorem scoped_witness : accepted ⟨0, 1⟩ ⟨0, 0⟩ True := by
  exact ⟨True.intro, Nat.le_refl _, Nat.zero_lt_succ 0⟩

#print axioms storage_only
#print axioms stale_evidence
#print axioms regression_blocks
#print axioms scoped_witness
end Growth

namespace Handoff

variable {H S D A : Type}

/-- 相同的交接表示对指定的一组决定，必须产生相同判断。 -/
def faithful (note : H → S) (judge : H → D → A) : Prop :=
  ∀ x y, note x = note y → judge x = judge y

/-- 只要一对同摘要、不同决定的历史，就能推翻保真声明。 -/
theorem collision {note : H → S} {judge : H → D → A} {x y : H} {d : D}
    (same : note x = note y) (diff : judge x d ≠ judge y d) : ¬ faithful note judge :=
  fun h ↦ diff (congrFun (h x y same) d)

/-- 可在摘要的像上恢复判断；不要求为空间中从未出现的摘要给出答案。 -/
theorem recover_iff (note : H → S) (judge : H → D → A) :
    faithful note judge ↔
    ∃ read : {s : S // ∃ x, note x = s} → D → A,
      ∀ x, read ⟨note x, x, rfl⟩ = judge x := by
  constructor
  · intro h
    exact ⟨fun s ↦ judge (Classical.choose s.property),
      fun x ↦ h _ x (Classical.choose_spec (show ∃ y, note y = note x from ⟨x, rfl⟩))⟩
  · rintro ⟨read, eq⟩ x y same
    exact (eq x).symm.trans ((congrArg read (Subtype.ext same)).trans (eq y))

/-- 同样的「已通过」不能回答证据撤回后是否仍然通过。 -/
theorem verdict_only_fails :
    ¬ faithful (fun _ : Bool ↦ true) (fun backup withdrawn ↦ !withdrawn || backup) :=
  collision (x := true) (y := false) (d := true) rfl (by decide)

#print axioms collision
#print axioms recover_iff
#print axioms verdict_only_fails
end Handoff
