import Std
namespace Radial
def Q : Nat := 1024
def T : Nat := 200
def scale (b t : Nat) := b + (Q-b)*t/T
theorem seed (b : Nat) : scale b 0 = b := by simp [scale]
theorem mature (b : Nat) (hb : b ≤ Q) : scale b T = Q := by
  unfold scale
  have ht : 0 < T := by decide
  rw [Nat.mul_div_cancel _ ht]
  omega
theorem positive (b t : Nat) (hb : 0 < b) : 0 < scale b t := by
  unfold scale
  exact Nat.lt_of_lt_of_le hb (Nat.le_add_right _ _)
theorem monotonic (b t u : Nat) (h : t ≤ u) : scale b t ≤ scale b u := by
  unfold scale
  have hprod := Nat.mul_le_mul_left (Q-b) h
  simp only [T]
  omega
def seam (a b : Nat) : Prop := a = b
theorem shared_seam (b c t : Nat) (h : b = c) : seam (scale b t) (scale c t) := by simp [seam,h]
theorem wrong_seam : ¬ seam (scale 512 0) (scale 768 0) := by simp [seam,seed]
theorem mature_seam (b c : Nat) (h : b ≤ Q) (h' : c ≤ Q) : seam (scale b T) (scale c T) := by rw [seam,mature b h,mature c h']
theorem taper_product (a b q r : Nat) (h₁ : b ≤ a) (h₂ : r ≤ q) : b*r ≤ a*q :=
  Nat.mul_le_mul h₁ h₂
theorem socket_center (x y : Int) (q : Int) (h : x = y) : x + q * (y-x) = x := by simp [h]
end Radial
