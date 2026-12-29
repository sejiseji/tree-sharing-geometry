import Std
namespace TSG
def patch (removed : Nat → Bool) (old fresh : Nat → Nat) (ceiling i : Nat) : Nat :=
  if i < ceiling then if removed i then 0 else old i else fresh i
theorem retained_unchanged (r : Nat → Bool) (o f : Nat → Nat) (c i : Nat)
    (hi : i < c) (hr : r i = false) : patch r o f c i = o i := by simp [patch,hi,hr]
theorem removed_absent (r : Nat → Bool) (o f : Nat → Nat) (c i : Nat)
    (hi : i < c) (hr : r i = true) : patch r o f c i = 0 := by simp [patch,hi,hr]
theorem fresh_decoded (r : Nat → Bool) (o f : Nat → Nat) (c i : Nat)
    (hi : c ≤ i) : patch r o f c i = f i := by simp [patch, Nat.not_lt.mpr hi]
theorem fresh_not_retained (c i j : Nat) (h : i < c) (hj : c ≤ j) : i ≠ j := by omega
theorem no_self_parent (i p : Nat) (h : p < i) : i ≠ p := by omega
theorem no_reverse_edge (i p : Nat) (h : p < i) : ¬ i < p := by omega
theorem two_edits_commute (a b : Nat → Bool) (x : Nat → Nat) (i : Nat) :
    (if a i then 0 else if b i then 0 else x i) =
    (if b i then 0 else if a i then 0 else x i) := by cases h:a i <;> cases h':b i <;> simp [h,h']
end TSG
