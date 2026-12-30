import Std
/- 双域协同 2.0 · AWM 的模型内证明；环境是否符合模型须另验。 -/
namespace AWM

/-- 任意长度的轨迹。动作来自给定的模型，不是观测全集。 -/
def run (step : α → β → α) : α → List β → α
  | s, [] => s
  | s, a :: rest => run step (step s a) rest

/-- 一步保持关系，任意轨迹保持同一关系。 -/
theorem preserved_along_trace (step : α → β → α) (view : α → γ)
    (preserves : ∀ s a, view (step s a) = view s) (s : α) (trace : List β) :
    view (run step s trace) = view s := by
  induction trace generalizing s with
  | nil => rfl
  | cons a rest ih =>
    change view (run step (step s a) rest) = view s
    exact (ih (step s a)).trans (preserves s a)

/-- 只要一个必要的观测关系不同，就能排除全体模型内轨迹。 -/
theorem unreachable_if_observation_differs (step : α → β → α) (view : α → γ)
    (preserves : ∀ s a, view (step s a) = view s) (start goal : α)
    (different : view goal ≠ view start) : ∀ trace, run step start trace ≠ goal := by
  intro trace reaches
  apply different
  rw [← reaches]
  exact preserved_along_trace step view preserves start trace

structure Tray where
  left : Nat
  middle : Nat
  right : Nat
  deriving DecidableEq

inductive Action where
  | swap

def Tray.total (s : Tray) : Nat := s.left + s.middle + s.right

def trayStep (s : Tray) (_ : Action) : Tray := ⟨s.middle, s.left, s.right⟩

theorem tray_preserves_total (s : Tray) (a : Action) : (trayStep s a).total = s.total := by
  simp only [trayStep, Tray.total, Nat.add_comm s.middle s.left]

theorem tray_preserves_right (s : Tray) (a : Action) : (trayStep s a).right = s.right := rfl

def start : Tray := ⟨1, 0, 0⟩
def movable : Tray := ⟨0, 1, 0⟩
def frozen : Tray := ⟨0, 0, 1⟩

theorem equal_total_does_not_decide_reachability :
    frozen.total = start.total ∧ run trayStep start [.swap] = movable ∧
    (∀ trace, run trayStep start trace ≠ frozen) :=
  ⟨by decide, rfl,
    unreachable_if_observation_differs trayStep Tray.right tray_preserves_right
      start frozen (by decide)⟩

/-- 新增一种动作会增加总数；这是对旧前提的反例，不是对旧证明的反例。 -/
def revisedStep (s : Tray) (add : Bool) : Tray :=
  if add then ⟨s.left + 1, s.middle, s.right⟩ else trayStep s .swap

theorem counterexample_to_total_after_revision :
    (revisedStep start true).total ≠ start.total ∧
    (∀ s a, (revisedStep s a).right = s.right) := by
  refine ⟨by decide, ?_⟩
  intro s a
  cases a <;> rfl


/-- 第二个模型：在两个整数余额间划转，转账受限于付款方余额。 -/
def ledgerStep (s : Nat × Nat) (amount : Nat) : Nat × Nat :=
  if amount ≤ s.1 then (s.1 - amount, s.2 + amount) else s

theorem ledger_conserves_total (s : Nat × Nat) (amount : Nat) :
    (ledgerStep s amount).1 + (ledgerStep s amount).2 = s.1 + s.2 := by
  by_cases h : amount ≤ s.1
  · simp [ledgerStep, h] <;> omega
  · simp [ledgerStep, h]

theorem ledger_cannot_change_total (start goal : Nat × Nat)
    (different : goal.1 + goal.2 ≠ start.1 + start.2) :
    ∀ trace, run ledgerStep start trace ≠ goal :=
  unreachable_if_observation_differs ledgerStep (fun s => s.1 + s.2)
    ledger_conserves_total start goal different

#print axioms ledger_cannot_change_total

#print axioms unreachable_if_observation_differs
#print axioms equal_total_does_not_decide_reachability
#print axioms counterexample_to_total_after_revision
end AWM
