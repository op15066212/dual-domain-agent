import AWMBridge
import Lean.Data.Json

/-! The 2.0 loop. Domain readings, applicability and independent checking are
inputs with provenance, not facts established by the harness. -/
namespace AWM.Loop
open Lean (toJson)

structure Frame where
  subject : Nat
  situation : Nat
  trial : Nat
  deriving DecidableEq, Repr

structure Prediction where
  frame : Frame
  revision : Nat
  answer : Bool
  deriving Repr

structure Observation where
  frame : Frame
  answer : Bool
  independentlyChecked : Bool
  deriving Repr

inductive Verdict where
  | untested | agrees | refuted
  deriving DecidableEq, Repr

def compare (p : Prediction) (o : Observation) : Verdict :=
  if p.frame = o.frame ∧ o.independentlyChecked = true then
    if p.answer = o.answer then .agrees else .refuted
  else .untested

theorem refuted_iff (p : Prediction) (o : Observation) :
    compare p o = .refuted ↔
      p.frame = o.frame ∧ o.independentlyChecked = true ∧ p.answer ≠ o.answer := by
  by_cases hf : p.frame = o.frame <;> by_cases hc : o.independentlyChecked = true <;>
    by_cases ha : p.answer = o.answer <;> simp [compare, hf, hc, ha]

theorem unchecked_is_untested (p : Prediction) (o : Observation)
    (h : o.independentlyChecked = false) : compare p o = .untested := by
  simp [compare, h]

theorem wrong_frame_is_untested (p : Prediction) (o : Observation)
    (h : p.frame ≠ o.frame) : compare p o = .untested := by
  simp [compare, h]

theorem trial_distinguishes (p q : Prediction) (o : Observation)
    (same : p.frame = q.frame) (inScope : p.frame = o.frame)
    (checked : o.independentlyChecked = true) (different : p.answer ≠ q.answer) :
    (compare p o = .agrees ∧ compare q o = .refuted) ∨
    (compare p o = .refuted ∧ compare q o = .agrees) := by
  have qScope : q.frame = o.frame := same.symm.trans inScope
  cases hp : p.answer <;> cases hq : q.answer <;> cases ho : o.answer <;>
    simp_all [compare]

/-- One reading suffices exactly when no pair needing different actions
can produce that same reading. No frequency or independence assumption. -/
theorem decisive_iff {World Reading Action : Type}
    (possible : World → Reading → Prop) (act : World → Action) :
    (∀ r a b, possible a r → possible b r → act a = act b) ↔
    (∀ a b, act a ≠ act b → ∀ r, possible a r → ¬ possible b r) := by
  constructor
  · intro uniform a b different r ha hb
    exact different (uniform r a b ha hb)
  · intro disjoint r a b ha hb
    exact Classical.byContradiction fun different => disjoint a b different r ha hb

#print axioms decisive_iff

/-- An extensional solver sees only the answers to permitted queries.
This includes adaptive deterministic programs that terminate on both inputs. -/
theorem same_oracle {World Query Reading Action : Type}
    (read : World → Query → Reading) (a b : World)
    (agree : ∀ q, read a q = read b q)
    (solve : (Query → Reading) → Action) :
    solve (read a) = solve (read b) :=
  congrArg solve (funext agree)

#print axioms same_oracle

structure Workspace where
  promise : Nat
  revision : Nat
  deriving DecidableEq, Repr

/-- A correction changes the model version, not the user's task. This only
records the next version; it is not evidence that the candidate is better. -/
def revise (w : Workspace) (p : Prediction) (o : Observation) : Workspace :=
  if p.revision = w.revision ∧ compare p o = .refuted then
    {w with revision := w.revision + 1}
  else w

theorem revision_preserves_promise (w : Workspace) (p : Prediction) (o : Observation) :
    (revise w p o).promise = w.promise := by
  unfold revise
  split <;> rfl

theorem stale_prediction_cannot_revise (w : Workspace) (p : Prediction) (o : Observation)
    (stale : p.revision ≠ w.revision) : revise w p o = w := by
  simp [revise, stale]

theorem revision_on_refutation (w : Workspace) (p : Prediction) (o : Observation)
    (live : p.revision = w.revision) (counter : compare p o = .refuted) :
    (revise w p o).revision = w.revision + 1 := by
  simp [revise, live, counter]

/-- Observations do not themselves certify arbitrary independent delivery. -/
def mayDeliver (w : Workspace) (r : AWM.Dual.Receipt) : Bool :=
  r.accepts w.revision w.promise

theorem delivery_requires_current_independent_whole {w : Workspace} {r : AWM.Dual.Receipt}
    (ok : mayDeliver w r = true) :
    r.version = w.revision ∧ r.subject = w.promise ∧ r.independent = true ∧
      r.wholeArtifact = true ∧ r.evidenceLive = true :=
  AWM.Dual.receipt_sound ok

/-- If a checked counterexample advances the model, an old receipt cannot
be recycled as proof of delivery at the new version. -/
theorem revision_rejects_old_receipt (w : Workspace) (p : Prediction) (o : Observation)
    (r : AWM.Dual.Receipt) (old : r.version = w.revision)
    (live : p.revision = w.revision) (counter : compare p o = .refuted) :
    mayDeliver (revise w p o) r ≠ true := by
  intro certified
  have version := (delivery_requires_current_independent_whole certified).1
  rw [revision_on_refutation w p o live counter, old] at version
  omega

/-- A replay of the discovery trial is not independent held-out evidence.
The caller still has to justify how its trial IDs were assigned. -/
def heldOut (discovery : Frame) (o : Observation) : Bool :=
  decide (discovery.subject = o.frame.subject ∧ discovery.trial ≠ o.frame.trial) &&
    o.independentlyChecked

theorem discovery_replay_not_held_out (o : Observation) :
    heldOut o.frame o = false := by
  simp [heldOut]

theorem held_out_requires_distinct_trial (discovery : Frame) (o : Observation)
    (ok : heldOut discovery o = true) :
    discovery.subject = o.frame.subject ∧ discovery.trial ≠ o.frame.trial ∧
      o.independentlyChecked = true := by
  simpa [heldOut, and_assoc] using ok

/-- Synthetic example: a one-action budget. In the old model every action
advances at most one unit; in the revised model the observed shortcut costs
one action and advances two units. No claim about a real system is encoded. -/
def travel (shortcut : Bool) (position : Nat) (action : Bool) : Nat :=
  position + (if shortcut && action then 2 else 1)

theorem old_route_bounded (s : Nat) (trace : List Bool) :
    AWM.run (travel false) s trace = s + trace.length := by
  induction trace generalizing s with
  | nil => simp [AWM.run]
  | cons a rest ih =>
    simp only [AWM.run, List.length_cons]
    rw [ih]
    simp [travel]; omega

theorem old_no_route (trace : List Bool) (budget : trace.length ≤ 1) :
    AWM.run (travel false) 0 trace ≠ 2 := by
  rw [old_route_bounded]
  omega

theorem shortcut_within_budget :
    ∃ trace : List Bool, trace.length ≤ 1 ∧ AWM.run (travel true) 0 trace = 2 :=
  ⟨[true], by decide, rfl⟩

def trialFrame : Frame := ⟨7, 1, 1⟩
def predictShortcut (revision : Nat) (available : Bool) : Prediction :=
  ⟨trialFrame, revision, decide (AWM.run (travel available) 0 [true] = 2)⟩
def sample : Observation := ⟨trialFrame, true, true⟩

theorem shortcut_refutes_then_agrees :
    compare (predictShortcut 1 false) sample = .refuted ∧
    (revise ⟨7, 1⟩ (predictShortcut 1 false) sample).revision = 2 ∧
    compare (predictShortcut 2 true) sample = .agrees := by decide

def name : Verdict → String
  | .untested => "未检验" | .agrees => "该次符合" | .refuted => "该次否定"

def certificate : Lean.Json := Lean.Json.mkObj [
  ("case", toJson "synthetic-budget-shortcut"),
  ("budget", toJson (1 : Nat)),
  ("old", toJson (name (compare (predictShortcut 1 false) sample))),
  ("replayHeldOut", toJson (heldOut trialFrame sample)),
  ("revision", toJson (revise ⟨7, 1⟩ (predictShortcut 1 false) sample).revision),
  ("updated", toJson (name (compare (predictShortcut 2 true) sample))),
  ("unchecked", toJson (name (compare (predictShortcut 1 false) { sample with independentlyChecked := false })))
]

#print axioms trial_distinguishes
#print axioms revision_preserves_promise
#print axioms delivery_requires_current_independent_whole
#print axioms old_no_route
#print axioms shortcut_within_budget
#print axioms shortcut_refutes_then_agrees

end AWM.Loop
