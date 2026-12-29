import Std
namespace Root
/-- Every edge connects a child to an earlier root record. -/
inductive Up : Nat → Nat → Prop
 | step {p c : Nat} : p < c → Up c p
 | chain {c p q : Nat} : Up c p → Up p q → Up c q
theorem ancestor_earlier {c p : Nat} (h : Up c p) : p < c := by
  induction h with
  | step h => exact h
  | chain _ _ h1 h2 => omega
theorem no_parent_cycle (c : Nat) : ¬ Up c c := by
  intro h
  have h' := ancestor_earlier h
  omega
structure Point where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq
def sqDist (a b : Point) : Int :=
  (a.x-b.x)*(a.x-b.x)+(a.y-b.y)*(a.y-b.y)+(a.z-b.z)*(a.z-b.z)
def Attached (parent child : Point) (pr cr : Nat) (tol : Int) : Prop :=
  sqDist parent child ≤ tol*tol ∧ cr ≤ pr
theorem exact_socket (p : Point) (pr cr : Nat) (h : cr ≤ pr) : Attached p p pr cr 0 := by
  simp [Attached,sqDist,h]
theorem exact_recovery_keeps_contract (a b a' b' : Point) (pr cr pr' cr' : Nat) (tol : Int)
    (ha : a'=a) (hb : b'=b) (hp : pr'=pr) (hc : cr'=cr) :
    Attached a' b' pr' cr' tol ↔ Attached a b pr cr tol := by
  simp [ha,hb,hp,hc]
theorem equal_ring_keeps_seam (original direct restored : List Point)
    (h : restored = direct) :
    (restored = original) ↔ (direct = original) := by rw [h]
theorem preserve_old_prefix (old added restored : List Point) (h : restored=old++added) :
    restored.take old.length=old := by simp [h]
theorem local_index_restores (start i : Nat) (h : start ≤ i) : start + (i-start)=i := by omega
end Root
