import DualDomain
import Lean.Data.Json

/-! A dependency ledger for 2.0. Dependencies carried by a route include any
transitive assumptions on which it relies. Completeness and independence of supplied
evidence are external obligations; the ledger does not infer them. -/
namespace AWM.Evidence
open Lean (Json toJson)

inductive Key where
  | assumption (id : Nat)
  | trial (id : Nat)
  deriving DecidableEq, Repr

structure Entry where
  origin : Key
  route : DualDomain.Route
  dependsOn : List Key

def Entry.live (e : Entry) : Bool := DualDomain.live e.route

def Entry.touched (keys : List Key) (e : Entry) : Bool :=
  keys.contains e.origin || e.dependsOn.any (fun k => keys.contains k)

def Entry.withdraw (keys : List Key) (e : Entry) : Entry :=
  if e.touched keys then {e with route := {e.route with applicable := false}} else e

theorem touched_route_is_withdrawn {keys : List Key} {e : Entry} (h : e.touched keys = true) :
    (e.withdraw keys).live = false := by
  simp [Entry.withdraw, h, Entry.live, DualDomain.live]

theorem untouched_route_is_preserved {keys : List Key} {e : Entry} (h : e.touched keys = false) :
    e.withdraw keys = e := by simp [Entry.withdraw, h]

structure Claim where
  supports : List Entry := []
  counters : List Entry := []
  pending : Bool := false
  generation : Nat := 0

def Claim.usable (c : Claim) : Bool :=
  !c.pending && decide
    (DualDomain.judge (c.supports.map Entry.route) (c.counters.any Entry.live) = .supported)

def Claim.recordCounter (c : Claim) (e : Entry) : Claim :=
  if e.live && !c.counters.any (fun existing => existing.live && decide (existing.origin = e.origin)) then
    {c with counters := e :: c.counters, pending := true, generation := c.generation + 1}
  else c

/-- Even if a stale counter is withdrawn, its historical veto must be rechecked.
An unrelated withdrawal never destroys an independent live support. -/
def Claim.withdraw (c : Claim) (keys : List Key) : Claim :=
  let hit := fun e : Entry => e.live && e.touched keys
  if c.supports.any hit || c.counters.any hit then
    {supports := c.supports.map (Entry.withdraw keys)
     counters := c.counters.map (Entry.withdraw keys)
     pending := c.pending || c.counters.any hit
     generation := c.generation + 1}
  else c

theorem live_counter_blocks_reuse (c : Claim) (h : c.counters.any Entry.live = true) :
    c.usable = false := by
  have b := DualDomain.blocked_by_counter (c.supports.map Entry.route)
  simp [Claim.usable, h, b]

theorem withdrawal_does_not_clear_pending (c : Claim) (keys : List Key) (p : c.pending = true) :
    (c.withdraw keys).usable = false := by
  by_cases hit : (c.supports.any (fun e => e.live && e.touched keys) ||
      c.counters.any (fun e => e.live && e.touched keys)) = true <;>
    simp [Claim.withdraw, hit, Claim.usable, p]

theorem withdrawing_live_counter_requires_recheck (c : Claim) (keys : List Key)
    (h : c.counters.any (fun e => e.live && e.touched keys) = true) :
    (c.withdraw keys).pending = true ∧ (c.withdraw keys).usable = false := by
  simp [Claim.withdraw, h, Claim.usable]

theorem cutting_recorded_counter_blocks_reuse (c : Claim) (keys : List Key) (e : Entry)
    (live : e.live = true) (affected : keys.contains e.origin = true) :
    ((c.recordCounter e).withdraw keys).usable = false := by
  apply (withdrawing_live_counter_requires_recheck _ _ ?_).2
  have touches (row : Entry) (hl : row.live = true) (same : row.origin = e.origin) :
      row.live && row.touched keys = true := by
    simp only [hl, Entry.touched, same, affected, Bool.true_or, Bool.true_and, decide_true]
  cases prior : c.counters.any (fun row => row.live && decide (row.origin = e.origin)) with
  | false =>
    simp only [Claim.recordCounter, live, prior, Bool.not_false, Bool.and_self, ite_true]
    exact List.any_eq_true.mpr ⟨e, by simp, touches e live rfl⟩
  | true =>
    simp only [Claim.recordCounter, prior, Bool.not_true, Bool.and_false, Bool.false_eq_true, ite_false]
    obtain ⟨row, present, matched⟩ := List.any_eq_true.mp prior
    simp only [Bool.and_eq_true, decide_eq_true_eq] at matched
    exact List.any_eq_true.mpr ⟨row, present, touches row matched.1 matched.2⟩
theorem independent_support_survives (first kept : Entry) (keys : List Key)
    (cut : first.touched keys = true) (lost : first.live = true)
    (unaffected : kept.touched keys = false) (supported : kept.live = true) :
    (({supports := [first, kept]} : Claim).withdraw keys).usable = true := by
  have stay := untouched_route_is_preserved unaffected
  have keep : DualDomain.live kept.route = true := supported
  have gone : DualDomain.live (first.withdraw keys).route = false := touched_route_is_withdrawn cut
  simp [Claim.withdraw, Claim.usable, cut, lost, stay,
    DualDomain.supported_iff, gone, keep]

structure Recheck where
  subject : Nat
  version : Nat
  claimId : Nat
  generation : Nat
  independent : Bool
  support : Entry

def Recheck.accepts (r : Recheck) (subject version : Nat) (c : Claim) : Bool :=
  decide (r.subject = subject) && decide (r.version = version) &&
    decide (r.generation = c.generation) && r.independent && r.support.live &&
    !(c.counters ++ c.supports).any (fun row => decide (row.origin = r.support.origin))

/-- An intact negative route still blocks reuse, even after a positive recheck. -/
def Claim.recheck (c : Claim) (subject version : Nat) (r : Recheck) : Claim :=
  if r.accepts subject version c then
    {c with pending := false, supports := r.support :: c.supports, generation := c.generation + 1}
  else c

theorem stale_recheck_ignored (c : Claim) (s v : Nat) (r : Recheck)
    (h : r.generation ≠ c.generation) : c.recheck s v r = c := by
  simp [Claim.recheck, Recheck.accepts, h]

theorem previously_used_origin_cannot_recheck (c : Claim) (s v : Nat) (r : Recheck)
    (used : ∃ e ∈ c.counters ++ c.supports, e.origin = r.support.origin) :
    c.recheck s v r = c := by
  have duplicate : (c.counters ++ c.supports).any (fun e => decide (e.origin = r.support.origin)) = true := by
    obtain ⟨e, present, same⟩ := used
    exact List.any_eq_true.mpr ⟨e, present, decide_eq_true same⟩
  simp [Claim.recheck, Recheck.accepts, duplicate]
theorem accepted_recheck_cannot_be_replayed (c : Claim) (s v : Nat) (r : Recheck)
    (h : r.accepts s v c = true) :
    (c.recheck s v r).recheck s v r = c.recheck s v r := by
  have current : r.generation = c.generation := by
    simp only [Recheck.accepts, Bool.and_eq_true, decide_eq_true_eq] at h
    exact h.1.1.1.2
  apply stale_recheck_ignored
  simp [Claim.recheck, h, current]
theorem recheck_cannot_override_live_counter (c : Claim) (s v : Nat) (r : Recheck)
    (h : c.counters.any Entry.live = true) : (c.recheck s v r).usable = false := by
  apply live_counter_blocks_reuse
  unfold Claim.recheck
  split <;> exact h

abbrev Ledger := Nat → Claim

def Ledger.empty : Ledger := fun _ => {}
def Ledger.withdraw (ledger : Ledger) (keys : List Key) : Ledger :=
  fun id => (ledger id).withdraw keys
def Ledger.recordCounter (ledger : Ledger) (id : Nat) (e : Entry) : Ledger :=
  fun i => if i = id then (ledger i).recordCounter e else ledger i
def Ledger.recheck (ledger : Ledger) (s v : Nat) (r : Recheck) : Ledger :=
  fun i => if i = r.claimId then (ledger i).recheck s v r else ledger i

theorem counter_leaves_other_claim_unchanged (ledger : Ledger) (id other : Nat) (e : Entry)
    (h : other ≠ id) : (ledger.recordCounter id e) other = ledger other := by
  simp [Ledger.recordCounter, h]

private def depends : Entry := ⟨.trial 2, DualDomain.good, [.assumption 7]⟩
private def independent : Entry := ⟨.trial 8, DualDomain.good, []⟩
private def negative : Entry := ⟨.trial 3, DualDomain.good, []⟩
private def before : Claim := {supports := [depends, independent]}
private def trimmed : Claim := before.withdraw [.assumption 7]
private def challenged : Claim := trimmed.recordCounter negative
private def waiting : Claim := challenged.withdraw [.trial 3]
private def fresh : Recheck := ⟨10, 2, 1, waiting.generation, true, ⟨.trial 9, DualDomain.good, []⟩⟩
private def stale : Recheck := {fresh with generation := challenged.generation}

def demo : List (String × Bool) :=
  [("有两条独立于彼此的支持时，可用", before.usable),
   ("只撤失效依据，另一条支持仍可用", trimmed.usable),
   ("收到当前反例，暂停复用", challenged.usable),
   ("旧反例撤回，结论不自动恢复", waiting.usable),
   ("重放上次复验，仍不可用", (waiting.recheck 10 2 stale).usable),
   ("当前对象、版本和证据代次均匹配的独验，可重新支持", (waiting.recheck 10 2 fresh).usable)]

theorem demo_checks :
    demo.map Prod.snd = [true, true, false, false, false, true] := by decide

def demoJson : List Json := demo.map fun (label, usable) =>
  Json.mkObj [("label", toJson label), ("usable", toJson usable)]

end AWM.Evidence
