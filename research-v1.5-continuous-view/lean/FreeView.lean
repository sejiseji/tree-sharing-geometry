import Std
namespace TSG.FreeView
/- Scalar implications of the continuous geometric proof, in exact scaled integers.
   Euclidean rigid-transform/chord estimate and shader envelope are analytic premises;
   no statement below certifies floating point rendering or colors. -/
theorem interval_after_shift (q x e : Int)
    (h₁ : -e ≤ x-q) (h₂ : x-q ≤ e) : q-e ≤ x ∧ x ≤ q+e := by omega

theorem compose_radius (x p q d a : Int)
    (h₁ : -d ≤ p-x) (h₂ : p-x ≤ d)
    (h₃ : -a ≤ q-p) (h₄ : q-p ≤ a) :
    -(d+a) ≤ q-x ∧ q-x ≤ d+a := by omega

-- For z>0, these cross-multiplied statements express the extremal ratio x/z.
theorem ratio_lower_positive (a x z zh : Int)
    (ha : 0 ≤ a) (hx : a ≤ x) (hz : z ≤ zh) (hp : 0 ≤ zh) :
    a*z ≤ x*zh := by
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_left hz ha)
    (Int.mul_le_mul_of_nonneg_right hx hp)

theorem ratio_lower_negative (a x z zl : Int)
    (ha : a ≤ 0) (hx : a ≤ x) (hz : zl ≤ z) (hp : 0 ≤ zl) :
    a*z ≤ x*zl := by
  exact Int.le_trans (Int.mul_le_mul_of_nonpos_left ha hz)
    (Int.mul_le_mul_of_nonneg_right hx hp)

theorem ratio_upper_positive (b x z zl : Int)
    (hb : 0 ≤ b) (hx : x ≤ b) (hz : zl ≤ z) (hp : 0 ≤ zl) :
    x*zl ≤ b*z := by
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right hx hp)
    (Int.mul_le_mul_of_nonneg_left hz hb)

theorem ratio_upper_negative (b x z zh : Int)
    (hb : b ≤ 0) (hx : x ≤ b) (hz : z ≤ zh) (hp : 0 ≤ zh) :
    x*zh ≤ b*z := by
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right hx hp)
    (Int.mul_le_mul_of_nonpos_left hb hz)

-- Union support is represented by a predicate on the finite viewport pixel list.
theorem count_mono (pixels : List α) (changed covered : α → Bool)
    (h : ∀ p, changed p = true → covered p = true) :
    pixels.countP changed ≤ pixels.countP covered := by
  induction pixels with
  | nil => simp
  | cons p ps ih =>
    rw [List.countP_cons, List.countP_cons]
    by_cases hc : changed p = true
    · simp [hc, h p hc, ih]
    · simp [hc]; split <;> omega

theorem support_cap (pixels : List α) (changed covered : α → Bool)
    (h : ∀ p, changed p = true → covered p = true)
    (budget : Nat) (hb : pixels.countP covered ≤ budget) :
    pixels.countP changed ≤ budget :=
  Nat.le_trans (count_mono pixels changed covered h) hb

theorem union_covers_left (a b : α → Bool) (p : α) (h : a p=true) :
    (a p || b p)=true := by simp [h]
theorem union_covers_right (a b : α → Bool) (p : α) (h : b p=true) :
    (a p || b p)=true := by simp [h]

-- Contract selection is a separate finite implication; unsupported requests never select proxies.
def pick (context inside budget : Bool) : Nat := if context && inside && budget then 1 else 0
theorem incompatible_context (inside budget : Bool) : pick false inside budget=0 := by simp [pick]
theorem outside_cell (context budget : Bool) : pick context false budget=0 := by simp [pick]
theorem over_budget (context inside : Bool) : pick context inside false=0 := by simp [pick]
theorem admitted_has_contract (c i b : Bool) (h : pick c i b=1) :
    c=true ∧ i=true ∧ b=true := by
  cases c <;> cases i <;> cases b <;> simp_all [pick]
end TSG.FreeView
