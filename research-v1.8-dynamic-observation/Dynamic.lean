import Std
namespace TSG
def localDraw (render : List Nat → Nat) (contributors : List Nat) (p : Nat) := render (contributors.filter (· = p))
theorem sameLocal (render : List Nat → Nat) (a b : List Nat) (p : Nat)
    (h : a.filter (· = p) = b.filter (· = p)) :
    localDraw render a p = localDraw render b p := by simp [localDraw,h]
theorem invalidOutside (old new : Nat → Prop) [DecidablePred old] [DecidablePred new] (p : Nat)
    (h : ¬ (old p ∨ new p)) : ¬ old p ∧ ¬ new p := by
  constructor
  · intro x; exact h (Or.inl x)
  · intro x; exact h (Or.inr x)
theorem bornSupport (old new : Nat → Prop) (p : Nat) (h : new p) : old p ∨ new p := Or.inr h
theorem deletedSupport (old new : Nat → Prop) (p : Nat) (h : old p) : old p ∨ new p := Or.inl h
theorem changedOutside (direct proxy : Nat → Nat) (old new : Nat → Prop)
    (h : ∀ p, ¬ old p → ¬ new p → direct p = proxy p) (p : Nat)
    (diff : direct p ≠ proxy p) [Decidable (old p)] [Decidable (new p)] : old p ∨ new p := by
  by_cases a : old p
  · exact Or.inl a
  · by_cases b : new p
    · exact Or.inr b
    · exact False.elim (diff (h p a b))
def count (f : Nat → Bool) : List Nat → Nat
  | [] => 0
  | x :: xs => (if f x then 1 else 0) + count f xs
theorem countMono (a b : Nat → Bool) (h : ∀ x, a x = true → b x = true)
    (ps : List Nat) : count a ps ≤ count b ps := by
  induction ps with
  | nil => simp [count]
  | cons p ps ih =>
    cases ha : a p <;> cases hb : b p
    · simp [count,ha,hb,ih]
    · simp [count,ha,hb]; omega
    · have hx := h p ha; rw [hb] at hx; contradiction
    · simp [count,ha,hb,ih]
theorem countUnion (a b : Nat → Bool) (ps : List Nat) :
    count (fun x => a x || b x) ps ≤ count a ps + count b ps := by
  induction ps with
  | nil => simp [count]
  | cons p ps ih =>
    cases ha : a p <;> cases hb : b p <;> simp [count,ha,hb] <;> omega
theorem countBudget (diff support : Nat → Bool) (h : ∀ p, diff p = true → support p = true)
    (ps : List Nat) (cap : Nat) (hc : count support ps ≤ cap) : count diff ps ≤ cap :=
  Nat.le_trans (countMono diff support h ps) hc
theorem tileBudget (changed n pixels cap : Nat) (h : changed ≤ n*pixels) (hc : n*pixels ≤ cap) :
    changed ≤ cap := Nat.le_trans h hc
theorem areaVsSum (a b intersection : Nat) : a+b-intersection ≤ a+b := by omega
def reusable (sameCell samePayload supported : Bool) := sameCell && samePayload && supported
theorem noStaleCell (payload supported : Bool) : reusable false payload supported = false := by simp [reusable]
theorem noStalePayload (cell supported : Bool) : reusable cell false supported = false := by cases cell <;> simp [reusable]
theorem noUnsupported (cell payload : Bool) : reusable cell payload false = false := by cases cell <;> cases payload <;> rfl
theorem validReuse (cell payload supported : Bool) (h : reusable cell payload supported = true) :
    cell = true ∧ payload = true ∧ supported = true := by cases cell <;> cases payload <;> cases supported <;> simp_all [reusable]
theorem exactOnReused {α β : Type} (f : α → β) (old new : α) (h : old = new) : f old = f new := congrArg f h
theorem errorSum (diff support : List Nat) (h : diff.length ≤ support.length) (maxValue : Nat) :
    diff.length * maxValue ≤ support.length * maxValue := Nat.mul_le_mul_right maxValue h
end TSG
namespace TSG
theorem oldOnlyFails : (fun x : Nat => x = 1) 2 = False := by decide
theorem newOnlyFails : (fun x : Nat => x = 2) 1 = False := by decide
theorem oldAndNewCoverBoth : count (fun x => x == 1 || x == 2) [1, 2, 3] = 2 := by decide
end TSG
