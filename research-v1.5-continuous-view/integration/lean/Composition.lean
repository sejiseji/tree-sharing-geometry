import Std
namespace TSGComposition
/-- A primary raster pass with explicitly bounded changed-pixel support. -/
def bounded {Pixel Color : Type} (before after : Pixel → Color) (support : Pixel → Prop) : Prop :=
  ∀ p, ¬ support p → before p = after p
theorem support_compose {Pixel Color : Type} (a b c : Pixel → Color) (s t : Pixel → Prop)
    (h₁ : bounded a b s) (h₂ : bounded b c t) :
    bounded a c (fun p => s p ∨ t p) := by
  intro p h
  exact (h₁ p (fun hs => h (Or.inl hs))).trans (h₂ p (fun ht => h (Or.inr ht)))
theorem support_weaken {Pixel Color : Type} (a b : Pixel → Color) (s t : Pixel → Prop)
    (h : bounded a b s) (sub : ∀ p, s p → t p) : bounded a b t := by
  intro p ht
  exact h p (fun hs => ht (sub p hs))
theorem support_difference {Pixel Color : Type} (a b : Pixel → Color) (s : Pixel → Prop)
    (h : bounded a b s) (p : Pixel) (diff : a p ≠ b p) : s p := by
  classical
  by_cases hs : s p
  · exact hs
  · exact False.elim (diff (h p hs))
theorem unchanged_support {Pixel Color : Type} (a : Pixel → Color) : bounded a a (fun _ => False) := by
  intro p _; rfl
/-- Hash values in a key are abstract exact version identifiers, not a proof that SHA is collision-free. -/
structure Key where
  geometry : Nat
  proxy : Nat
  windEnvelope : Nat
  pose : Nat
  deriving DecidableEq
structure Observation where
  assets : List Key
  lighting : Nat
  camera : Nat
  clock : Nat
  pipeline : Nat
  deriving DecidableEq
def exactReuse (a b : Observation) : Bool := decide (a = b)
def boundReuse (a b : Key) : Bool := decide (a = b)
theorem exact_reuse_requires_key (a b : Observation) (h : exactReuse a b = true) : a = b :=
  of_decide_eq_true h
theorem changed_geometry_invalidates (a b : Key) (h : a.geometry ≠ b.geometry) :
    boundReuse a b = false := by
  simp [boundReuse]
  intro eq
  exact h (congrArg Key.geometry eq)
theorem changed_lighting_invalidates_image (a b : Observation) (h : a.lighting ≠ b.lighting) :
    exactReuse a b = false := by
  simp [exactReuse]
  intro eq
  exact h (congrArg Observation.lighting eq)
theorem changed_camera_invalidates_image (a b : Observation) (h : a.camera ≠ b.camera) :
    exactReuse a b = false := by
  simp [exactReuse]
  intro eq
  exact h (congrArg Observation.camera eq)
theorem unchanged_group_reuses_bound (a : Key) : boundReuse a a = true := by simp [boundReuse]
/-- Separation preserves state itself; projection/support computed anew for the camera. -/
def updateObserver {State : Type} (s : State) (o : Observation) : State × Observation := (s,o)
theorem observer_preserves_state {State : Type} (s : State) (o : Observation) :
    (updateObserver s o).1 = s := rfl
/-- Integer numerator of a common rational translation; denominator D is kept separate. -/
def scaledTranslate (D t d x : Int) : Int := D*x+t*d
theorem translation_edge_preserved (D t d x y : Int) :
    scaledTranslate D t d x - scaledTranslate D t d y = D*(x-y) := by
  simp only [scaledTranslate, Int.mul_sub]
  omega
/-- No endpoint-only attachment guarantee for a non-convex guide. -/
def allowed (x : Int) : Prop := x ≤ -1 ∨ 1 ≤ x
theorem disconnected_guide_counterexample : allowed (-1) ∧ allowed 1 ∧ ¬ allowed 0 := by
  simp [allowed]
end TSGComposition
