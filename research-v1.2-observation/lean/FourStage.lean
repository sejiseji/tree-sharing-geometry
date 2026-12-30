import Std
namespace FourStage
/-- Abstract candidate clearance is independent of the policy's cost metric. -/
structure Candidate where
  level : Nat
  cost : Nat
  quality : Bool
  projection : Bool
  transition : Bool
  deriving Repr, DecidableEq
def eligible (x : Candidate) : Bool := x.quality && x.projection && x.transition
def better (current x : Candidate) : Candidate :=
  if eligible x && x.cost < current.cost then x else current
def choose (direct : Candidate) (certificate : Option (List Candidate)) : Candidate :=
  match certificate with
  | none => direct
  | some xs => xs.foldl better direct
theorem no_certificate (direct : Candidate) : choose direct none = direct := rfl
theorem better_eligible (a b : Candidate) (ha : eligible a = true) :
    eligible (better a b) = true := by
  unfold better
  split
  · rename_i h
    simp at h
    exact h.1
  · exact ha
theorem better_cost (a b : Candidate) : (better a b).cost ≤ a.cost := by
  unfold better
  split
  · rename_i h
    simp at h
    have h' : b.cost < a.cost := h.2
    omega
  · exact Nat.le_refl _
theorem fold_eligible (xs : List Candidate) (a : Candidate) (ha : eligible a = true) :
    eligible (xs.foldl better a) = true := by
  induction xs generalizing a with
  | nil => exact ha
  | cons b bs ih =>
    simp only [List.foldl_cons]
    exact ih (better a b) (better_eligible a b ha)
theorem fold_cost (xs : List Candidate) (a : Candidate) :
    (xs.foldl better a).cost ≤ a.cost := by
  induction xs generalizing a with
  | nil => exact Nat.le_refl _
  | cons b bs ih =>
    simp only [List.foldl_cons]
    exact Nat.le_trans (ih (better a b)) (better_cost a b)
theorem selected_safe (direct : Candidate) (certificate : Option (List Candidate))
    (h : eligible direct = true) : eligible (choose direct certificate) = true := by
  cases certificate with
  | none => exact h
  | some xs => exact fold_eligible xs direct h
theorem selected_cost (direct : Candidate) (certificate : Option (List Candidate)) :
    (choose direct certificate).cost ≤ direct.cost := by
  cases certificate with
  | none => exact Nat.le_refl _
  | some xs => exact fold_cost xs direct
theorem rejected_quality (a b : Candidate) (h : b.quality = false) :
    better a b = a := by simp [better, eligible, h]
theorem rejected_projection (a b : Candidate) (h : b.projection = false) :
    better a b = a := by simp [better, eligible, h]
theorem rejected_transition (a b : Candidate) (h : b.transition = false) :
    better a b = a := by simp [better, eligible, h]
theorem tie_prefers_current (a b : Candidate) (h : b.cost = a.cost) :
    better a b = a := by simp [better, h]
/-- State and wind clock are passed through, rather than being part of rendered level. -/
def viewUpdate {State : Type} (s : State) (clock : Nat) (direct : Candidate)
    (cert : Option (List Candidate)) : State × Nat × Candidate := (s, clock, choose direct cert)
theorem preserves_state {State : Type} (s : State) (clock : Nat) (d : Candidate) (c) :
    (viewUpdate s clock d c).1 = s := rfl
theorem preserves_clock {State : Type} (s : State) (clock : Nat) (d : Candidate) (c) :
    (viewUpdate s clock d c).2.1 = clock := rfl
/-- Waiting may retain an eligible previous representation, but never an unsafe one. -/
def dwell (prev next : Candidate) (wait : Bool) : Candidate :=
  if wait && eligible prev then prev else next
theorem dwell_safe (prev next : Candidate) (wait : Bool) (h : eligible next = true) :
    eligible (dwell prev next wait) = true := by
  unfold dwell
  split
  · rename_i hp
    simp at hp
    exact hp.2
  · exact h
theorem unsafe_cannot_dwell (prev next : Candidate) (wait : Bool)
    (h : eligible prev = false) : dwell prev next wait = next := by simp [dwell,h]
end FourStage
