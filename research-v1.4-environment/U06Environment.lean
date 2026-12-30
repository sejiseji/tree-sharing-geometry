import Std
namespace TSG
-- A finite cost contract, not a botanical claim.
def potential (space light shadow move : Int) := 12*space + 2*light + 6*shadow + move
theorem cross_delta (n n' other : Int) : n'*other - n*other = (n'-n)*other := by
  exact (Int.sub_mul n' n other).symm
theorem potential_delta (s l h m ds dl dh dm : Int) :
 potential (s+ds) (l+dl) (h+dh) (m+dm) - potential s l h m = potential ds dl dh dm := by
 unfold potential; omega
theorem accepted_strictly_decreases (s l h m ds dl dh dm : Int)
 (hneg : potential ds dl dh dm < 0) :
 potential (s+ds) (l+dl) (h+dh) (m+dm) < potential s l h m := by
 unfold potential at *; omega
theorem nonnegative (s l h m : Int) (a : 0≤s) (b : 0≤l) (c : 0≤h) (d : 0≤m) :
 0≤potential s l h m := by unfold potential; omega
def pick {α : Type} (fixed authAllowed mode : Bool) (old new : α) :=
 if !fixed && authAllowed && mode then new else old
theorem fixed_unchanged {α : Type} (a b : α) (allowed mode : Bool) :
 pick true allowed mode a b = a := by simp [pick]
theorem refused_unchanged {α : Type} (a b : α) (fixed mode : Bool) :
 pick fixed false mode a b = a := by simp [pick]
theorem no_mode_unchanged {α : Type} (a b : α) (fixed allowed : Bool) :
 pick fixed allowed false a b = a := by simp [pick]
theorem pair_counterexample : potential 2 2 0 3 > potential 2 2 0 0 ∧
 potential 0 0 0 1 < potential 2 2 0 0 ∧
 potential 0 0 0 2 < potential 2 2 0 0 := by decide
theorem integer_steps_bound (old new : Int) (h : 0≤new) (hd : new < old) :
 new+1 ≤ old := by omega
end TSG
