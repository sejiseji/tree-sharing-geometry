import Std
namespace TSG
def slew (g t : Int) : Int := max (g - 150) (min (g + 150) t)
theorem slew_lower (g t : Int) : g - 150 ≤ slew g t := by unfold slew; omega
theorem slew_upper (g t : Int) : slew g t ≤ g + 150 := by unfold slew; omega
theorem slew_nonneg (g t : Int) (hg : 0 ≤ g) (ht : 0 ≤ t) : 0 ≤ slew g t := by unfold slew; omega
theorem slew_cap (g t : Int) (hg : g ≤ 1000) (ht : t ≤ 1000) : slew g t ≤ 1000 := by unfold slew; omega
theorem prefix_preserved (xs : List Nat) (y : Nat) :
  (xs ++ [y]).take xs.length = xs := by simp
def nextCredit (c g : Nat) := if c + g ≥ 2400 then c + g - 2400 else c + g
theorem credit_bound (c g : Nat) (hc : c < 2400) (hg : g ≤ 1000) : nextCredit c g < 2400 := by
  unfold nextCredit; split <;> omega
theorem allocation_key_reuse {K V : Type} (f : K → V) (old new : K) (h : old = new) :
  f old = f new := by rw [h]
end TSG
