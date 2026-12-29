import Std
namespace DLFS
structure Hit where
 depth : Int
 color : Nat
 deriving DecidableEq, Repr
/-- Nearer fragment wins; first hit wins an exact tie. -/
def choose (a b : Option Hit) : Option Hit :=
 match a,b with
 | none,b => b
 | a,none => a
 | some x,some y => if x.depth ≤ y.depth then some x else some y
def atPlane (cut : Int) : Option Hit → Option Hit
 | none => none
 | some h => some {h with depth := cut}
def readColor : Option Hit → Option Nat
 | none => none
 | some h => some h.color
theorem front_wins (a b : Hit) (h : a.depth ≤ b.depth) :
 choose (some a) (some b)=some a := by simp [choose,h]
theorem color_plane_same_ray (a b : Hit) (cut : Int)
 (ha : a.depth ≤ cut) (hb : cut ≤ b.depth) :
 readColor (choose (some a) (atPlane cut (some b))) =
 readColor (choose (some a) (some b)) := by
 have h : a.depth ≤ b.depth := by omega
 simp [choose,atPlane,ha,h]
theorem hole_preserves_rear_color (b : Hit) (cut : Int) :
 readColor (choose none (atPlane cut (some b))) = readColor (choose none (some b)) := by rfl
theorem empty_rear_keeps_front (a : Option Hit) (cut : Int) :
 choose a (atPlane cut none) = a := by cases a <;> rfl
/-- Between fixed proxy and true depth, a third object is incorrectly hidden. -/
theorem depth_plane_counterexample :
 readColor (choose (some ⟨3,7⟩) (atPlane 2 (some ⟨4,9⟩))) ≠
 readColor (choose (some ⟨3,7⟩) (some ⟨4,9⟩)) := by decide
theorem exact_depth_preserves_order (front external rear rear' : Option Hit)
 (h : rear'=rear) :
 choose (choose front external) rear'=choose (choose front external) rear := by rw [h]
theorem quantization_nearer_safe (x r q e : Int) (hq : r-e≤q) (hx : x<r-e) : x<q := by omega
theorem quantization_farther_safe (x r q e : Int) (hq : q≤r+e) (hx : r+e<x) : q<x := by omega
/-- Reuse is conditional on the entire observation key. -/
theorem exact_key_reuse {K V : Type} (render : K → V) (a b : K) (h : a=b) : render a=render b := congrArg render h
end DLFS
