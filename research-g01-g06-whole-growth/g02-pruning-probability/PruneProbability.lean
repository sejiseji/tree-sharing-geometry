import Std
namespace TSG.PruneProbability
structure V where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq, Repr
def dot (a b : V) : Int := a.x*b.x+a.y*b.y+a.z*b.z
def sub (a b : V) : V := ⟨a.x-b.x,a.y-b.y,a.z-b.z⟩
def d2 (a b : V) : Int := dot (sub a b) (sub a b)
def rx (a : V) : V := ⟨a.x,-a.z,a.y⟩
def ry (a : V) : V := ⟨a.z,a.y,-a.x⟩
def rz (a : V) : V := ⟨-a.y,a.x,a.z⟩
theorem rx_dot (a b : V) : dot (rx a) (rx b)=dot a b := by cases a; cases b; simp [dot,rx,Int.neg_mul,Int.mul_neg]; omega
theorem ry_dot (a b : V) : dot (ry a) (ry b)=dot a b := by cases a; cases b; simp [dot,ry,Int.neg_mul,Int.mul_neg]; omega
theorem rz_dot (a b : V) : dot (rz a) (rz b)=dot a b := by cases a; cases b; simp [dot,rz,Int.neg_mul,Int.mul_neg]; omega
theorem rx_sub (a b : V) : sub (rx a) (rx b)=rx (sub a b) := by cases a; cases b; simp [sub,rx]; omega
theorem ry_sub (a b : V) : sub (ry a) (ry b)=ry (sub a b) := by cases a; cases b; simp [sub,ry]; omega
theorem rz_sub (a b : V) : sub (rz a) (rz b)=rz (sub a b) := by cases a; cases b; simp [sub,rz]; omega
theorem rx_distance (a b : V) : d2 (rx a) (rx b)=d2 a b := by simp [d2,rx_sub,rx_dot]
theorem ry_distance (a b : V) : d2 (ry a) (ry b)=d2 a b := by simp [d2,ry_sub,ry_dot]
theorem rz_distance (a b : V) : d2 (rz a) (rz b)=d2 a b := by simp [d2,rz_sub,rz_dot]
def score (v l target : V) (pressure intent : Int) : Int := dot v l / 60 - 3*pressure - (intent*d2 v target)/320
theorem rx_score (v l t : V) (p k : Int) : score (rx v) (rx l) (rx t) p k = score v l t p k := by simp [score,rx_dot,rx_distance]
theorem ry_score (v l t : V) (p k : Int) : score (ry v) (ry l) (ry t) p k = score v l t p k := by simp [score,ry_dot,ry_distance]
theorem rz_score (v l t : V) (p k : Int) : score (rz v) (rz l) (rz t) p k = score v l t p k := by simp [score,rz_dot,rz_distance]
def weight (eligible : Bool) (best s : Int) : Nat :=
  if eligible then 1+(max 0 (210+s-best)).toNat*(max 0 (210+s-best)).toNat else 0
theorem eligible_positive (best s : Int) : 0 < weight true best s := by simp [weight]; omega
theorem ineligible_zero (best s : Int) : weight false best s = 0 := by simp [weight]
theorem score_transport_weight (e : Bool) (b s b' s' : Int) (hb:b=b') (hs:s=s') : weight e b s=weight e b' s' := by rw [hb,hs]
theorem normalizer_invariant (a b : List Nat) (h:a=b) : a.sum=b.sum := by rw [h]
theorem equal_probability_numerator (w w' S S' : Nat) (h:w=w') (hs:S=S') : w*S'=w'*S := by rw [h,hs]
theorem categorical_split (x a b : Nat) (h:x<a+b) : x<a ∨ (a≤x ∧ x-a<b) := by omega
theorem no_double_interval (x a b : Nat) : ¬(x<a ∧ a≤x ∧ x<a+b) := by omega
theorem mass_partition (a b : Nat) : a+b=b+a := Nat.add_comm a b
theorem independent_product_mass (a b c d : Nat) : a*c+a*d+b*c+b*d=(a+b)*(c+d) := by simp only [Nat.add_mul,Nat.mul_add]; ac_rfl
theorem allocation_water (stock grant : Nat) (h:grant≤stock) : stock-grant+grant=stock := Nat.sub_add_cancel h
theorem allocation_carbon (stock grants : Nat) (h:2*grants≤stock) : stock-2*grants+2*grants=stock := Nat.sub_add_cancel h
theorem zero_water_no_grant (g : Nat) (h:g≤0) : g=0 := by omega
theorem fresh_identity (old newId : Nat) (h:old<newId) : old≠newId := by omega
def prune (_ : Bool) : Bool := false
theorem pruning_noninjective : prune true = prune false ∧ true ≠ false := by decide
theorem fixed_world_light_counterexample : score (rz (rz ⟨300,0,60⟩)) ⟨300,0,0⟩ ⟨0,0,0⟩ 0 0 ≠ score ⟨300,0,60⟩ ⟨300,0,0⟩ ⟨0,0,0⟩ 0 0 := by decide
end TSG.PruneProbability
