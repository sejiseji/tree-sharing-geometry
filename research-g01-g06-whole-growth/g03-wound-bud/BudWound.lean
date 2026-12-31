import Std
-- The finite ring/occurrence contract, not a biological theorem.
def admissible (host retained : Bool) (port wound occupied oldCount id clearance : Nat) : Prop :=
  host = true ∧ retained = true ∧ port < wound ∧ port ≠ occupied ∧ oldCount ≤ id ∧ 0 < clearance
def weight (ok : Bool) (score : Nat) : Nat := if ok then score + 1 else 0
theorem wound_excluded (h : admissible a b p w o c i d) : p ≠ w := by
  rcases h with ⟨_,_,h,_,_,_⟩; omega
theorem fresh_identity (h : admissible a b p w o c i d) : c ≤ i := h.2.2.2.2.1
theorem retained_host (h : admissible a b p w o c i d) : b = true := h.2.1
theorem positive_clearance (h : admissible a b p w o c i d) : 0 < d := h.2.2.2.2.2
theorem no_occupied (h : admissible a b p w o c i d) : p ≠ o := h.2.2.2.1
theorem cutface_rejected : ¬ admissible a b p p o c i d := by
  intro h; exact wound_excluded h rfl
theorem old_id_rejected (h : i < c) : ¬ admissible a b p w o c i d := by
  intro x; have := fresh_identity x; omega
theorem no_weight_invalid (s : Nat) : weight false s = 0 := rfl
theorem valid_weight_positive (s : Nat) : 0 < weight true s := by simp [weight]
def grant (water carbon : Nat) : Bool := water >= 1 && carbon >= 2
theorem zero_water (c : Nat) : grant 0 c = false := by simp [grant]
theorem water_conserved (w : Nat) (h : 1 ≤ w) : w - 1 + 1 = w := by omega
theorem carbon_conserved (c : Nat) (h : 2 ≤ c) : c - 2 + 2 = c := by omega
def distance2 (a b c : Int) := a*a+b*b+c*c
theorem rotate_xy (a b c : Int) : distance2 (-b) a c = distance2 a b c := by
  simp [distance2, Int.neg_mul, Int.mul_neg, Int.add_comm]
