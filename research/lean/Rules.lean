import Std

/- Abstract scheduler rules, not a verified translation of C++.
   Int models arrival order without arithmetic overflow; no native_decide.
   The input list has already undergone the original eligibility operations.
   Request command publication, filters and row-hit barriers are outside this model. -/
namespace Ramulator

structure Req where
  id : Nat
  arrival : Int
  deriving DecidableEq, Repr

structure Candidate where
  req : Req
  ready : Bool
  deriving DecidableEq, Repr

/-- The comparison tail shared by the two inspected policies. Ties keep incumbent. -/
def choose (inc : Candidate) (req : Req) (ready : Bool) : Candidate :=
  if inc.ready != ready then
    if ready then ⟨req, ready⟩ else inc
  else if req.arrival < inc.req.arrival then ⟨req, ready⟩ else inc

theorem ready_dominates (inc : Candidate) (req : Req) (ready : Bool)
    (hr : inc.ready = true) (ha : inc.req.arrival ≤ req.arrival) :
    choose inc req ready = inc := by
  cases ready <;> simp [choose, hr, Int.not_lt.mpr ha]

theorem stable_tie (inc : Candidate) (req : Req)
    (ha : req.arrival = inc.req.arrival) :
    choose inc req inc.ready = inc := by
  simp [choose, ha]

/-- Earliest equal-readiness representative dominates a class member.
    At equal arrival this requires representative to be encountered first.
    This local lemma does NOT certify a whole grouping implementation. -/
theorem representative_dominates (rep : Candidate) (req : Req)
    (ha : rep.req.arrival ≤ req.arrival) :
    choose rep req rep.ready = rep := by
  simp [choose, Int.not_lt.mpr ha]

def step (query : Req → Bool) (inc : Option Candidate) (req : Req) : Option Candidate :=
  match inc with
  | none => some ⟨req, query req⟩
  | some c => some (choose c req (query req))

def fastStep (query : Req → Bool) (inc : Option Candidate) (req : Req) : Option Candidate :=
  match inc with
  | none => some ⟨req, query req⟩
  | some c =>
    if c.ready = true ∧ c.req.arrival ≤ req.arrival then some c
    else some (choose c req (query req))

theorem step_eq (query : Req → Bool) (inc : Option Candidate) (req : Req) :
    fastStep query inc req = step query inc req := by
  cases inc with
  | none => rfl
  | some c =>
    simp only [fastStep, step]
    split
    next h => rw [ready_dominates c req (query req) h.1 h.2]
    next _ => rfl

/-- Arbitrary finite queues, initial candidates and pure readiness functions. -/
theorem scan_eq (query : Req → Bool) (xs : List Req) (initial : Option Candidate) :
    xs.foldl (fastStep query) initial = xs.foldl (step query) initial := by
  induction xs generalizing initial with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.foldl_cons, step_eq]
    exact ih _

/-- Preserve any previously computed eligibility mask in its original order. -/
theorem eligible_scan_eq (query : Req → Bool) (eligible : Req → Bool) (xs : List Req) :
    (xs.filter eligible).foldl (fastStep query) none =
    (xs.filter eligible).foldl (step query) none := scan_eq _ _ _

/-- Stateful/throwing query semantics, making effects visible in the result. -/
def checked (query : σ → Except String (Bool × σ)) (s : σ)
    (inc : Candidate) (req : Req) : Except String (Candidate × σ) :=
  match query s with
  | .error e => .error e
  | .ok (b, s') => .ok (choose inc req b, s')

theorem omit_if_effect_free (query : σ → Except String (Bool × σ)) (s : σ)
    (inc : Candidate) (req : Req) (b : Bool)
    (hq : query s = .ok (b, s))
    (hr : inc.ready = true) (ha : inc.req.arrival ≤ req.arrival) :
    checked query s inc req = .ok (inc, s) := by
  simp [checked, hq, ready_dominates inc req b hr ha]

def winner : Candidate := ⟨⟨0, 1⟩, true⟩
def later : Req := ⟨1, 2⟩

/-- Same winning request, different observation: unconditional omission is false. -/
theorem counter_effect_breaks_omission :
    checked (fun n : Nat => .ok (false, n + 1)) 0 winner later ≠
      .ok (winner, 0) := by
  simp [checked, choose, winner, later]

theorem exception_breaks_omission :
    checked (fun _ : Nat => .error "observed exception") 0 winner later ≠
      .ok (winner, 0) := by
  simp [checked, choose, winner, later]

/-- Equal arrival + readiness does not justify reordering representatives. -/
theorem swapped_tie_changes_winner :
    choose ⟨⟨0, 1⟩, true⟩ ⟨1, 1⟩ true ≠
    choose ⟨⟨1, 1⟩, true⟩ ⟨0, 1⟩ true := by decide

/-- Same bank/command alone cannot justify collapsing differing readiness. -/
theorem unequal_readiness_breaks_representative :
    choose ⟨⟨0, 1⟩, false⟩ ⟨1, 2⟩ true ≠ ⟨⟨0, 1⟩, false⟩ := by decide

/-- An arrival mutation during a query invalidates a guard evaluated before it. -/
theorem arrival_mutation_breaks_guard :
    choose { winner with req := { winner.req with arrival := 3 } } later true ≠
    { winner with req := { winner.req with arrival := 3 } } := by decide

/-- Forward a stable lookup result, but read state at the later instant. -/
theorem lookup_forwarding (lookup : σ → α → β) (read : σ → β → γ)
    (before after : σ) (addr : α)
    (stable : lookup after addr = lookup before addr) :
    read after (lookup after addr) = read after (lookup before addr) := by
  rw [stable]

/-- Forwarding an address is not permission to reuse the old value. -/
theorem old_state_is_not_live_state :
    (fun (state : Nat) (_bank : Nat) => state) 1 0 ≠
    (fun (state : Nat) (_bank : Nat) => state) 0 0 := by decide

/-- Readiness of two pure deadlines can share a maximum, at one snapshot. -/
theorem max_deadline (a b clk : Int) :
    (a ≤ clk ∧ b ≤ clk) ↔ max a b ≤ clk := by omega

/-- For pure Boolean queries, a shared prefix need only be evaluated once. -/
theorem shared_prefix (common left right : Bool) :
    ((common && left) && (common && right)) = (common && (left && right)) := by
  cases common <;> cases left <;> cases right <;> rfl

end Ramulator

#print axioms Ramulator.ready_dominates
#print axioms Ramulator.stable_tie
#print axioms Ramulator.representative_dominates
#print axioms Ramulator.step_eq
#print axioms Ramulator.scan_eq
#print axioms Ramulator.eligible_scan_eq
#print axioms Ramulator.omit_if_effect_free
#print axioms Ramulator.counter_effect_breaks_omission
#print axioms Ramulator.exception_breaks_omission
#print axioms Ramulator.swapped_tie_changes_winner
#print axioms Ramulator.unequal_readiness_breaks_representative
#print axioms Ramulator.lookup_forwarding
#print axioms Ramulator.old_state_is_not_live_state
#print axioms Ramulator.max_deadline
#print axioms Ramulator.shared_prefix
#print axioms Ramulator.arrival_mutation_breaks_guard
