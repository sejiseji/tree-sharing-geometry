import Std
namespace NES
def used (s t : Nat) := min s t
def grantNum (s t d : Nat) : Nat := d * used s t
def remaining (s t : Nat) : Nat := s - used s t
theorem use_le_supply (s t : Nat) : used s t ≤ s := Nat.min_le_left s t
theorem use_le_demand (s t : Nat) : used s t ≤ t := Nat.min_le_right s t
theorem grant_le_demand (s t d : Nat) : grantNum s t d ≤ d*t :=
 Nat.mul_le_mul_left d (use_le_demand s t)
theorem equal_demand_equal_grant (s t d e : Nat) (h : d=e) :
 grantNum s t d = grantNum s t e := by rw [h]
theorem grant_sum (s t : Nat) (ds : List Nat) :
 (ds.map (grantNum s t)).sum = ds.sum * used s t := by
 induction ds with
 | nil => simp
 | cons d ds ih => simp [List.sum_cons, Nat.add_mul, grantNum, used] at *; exact ih
theorem remaining_conservation (s t : Nat) : used s t + remaining s t=s := by
 unfold remaining; have h := use_le_supply s t; omega
theorem column_two_cells_conservation (s a b : Nat) :
 used s a + used (remaining s a) b + remaining (remaining s a) b=s := by
 have h := remaining_conservation s a
 have j := remaining_conservation (remaining s a) b
 omega
theorem common_denominator_conservation (s t : Nat) (ds : List Nat)
 (h : ds.sum=t) :
 (ds.map (grantNum s t)).sum + remaining s t*t = s*t := by
 rw [grant_sum,h, Nat.mul_comm t (used s t), ← Nat.add_mul, remaining_conservation]
theorem equal_proposal_key {K P : Type} (f : K → P) (a b : K) (h : a=b) : f a=f b := congrArg f h
theorem claimant_change_counterexample :
 (grantNum 1 2 1, 2) ≠ (grantNum 1 1 1, 1) := by decide
theorem newly_blocked_column :
 used (remaining 1000 1000) 400=0 ∧ used 1000 400=400 := by decide
end NES
