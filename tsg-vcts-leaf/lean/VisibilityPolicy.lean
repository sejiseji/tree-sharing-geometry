import Std
namespace VCTS
inductive Detail where | near | mid | far deriving DecidableEq, Repr
/-- Screen diameter in milli-pixels; invalid / near-plane crossing is None.
    These are geometric admission thresholds, not photometric error limits. -/
def select (p : Detail) (u : Option Nat) : Detail :=
 match u with
 | none => .near
 | some d => match p with
   | .near => if d ≤ 1700 then .far else if d ≤ 6000 then .mid else .near
   | .mid => if 8000 < d then .near else if d ≤ 1700 then .far else .mid
   | .far => if 8000 < d then .near else if 2500 < d then .mid else .far
theorem fail_closed (p : Detail) : select p none = .near := by rfl
theorem far_admissible (p : Detail) (d : Nat) (h : select p (some d)=.far) : d≤2500 := by
 cases p <;> simp [select] at h <;> split at h <;> simp_all <;> omega
theorem mid_admissible (p : Detail) (d : Nat) (h : select p (some d)=.mid) : d≤8000 := by
 cases p <;> simp [select] at h <;> split at h <;> simp_all <;> omega
theorem refine_near (p : Detail) (d : Nat) (h : 8000 < d) : select p (some d)=.near := by
 cases p <;> simp [select, show ¬ d≤1700 by omega, show ¬ d≤6000 by omega, h]
theorem retain_near_band (d : Nat) (h₁ : 6000<d) (h₂ : d≤8000) :
 select .near (some d)=.near ∧ select .mid (some d)=.mid := by
 simp [select, show ¬ d≤1700 by omega, show ¬ d≤6000 by omega, show ¬ 8000<d by omega]
theorem retain_far_band (d : Nat) (h₁ : 1700<d) (h₂ : d≤2500) :
 select .mid (some d)=.mid ∧ select .far (some d)=.far := by
 simp [select, show ¬ d≤1700 by omega, show ¬ 8000<d by omega, show ¬ 2500<d by omega]
theorem completely_far (p : Detail) (d : Nat) (h : d≤1700) : select p (some d)=.far := by
 cases p <;> simp [select, h, show ¬ 8000<d by omega, show ¬ 2500<d by omega]
/-- View selection only adds a representation choice, never mutates stored state. -/
def observe (state : α) (prev : Detail) (u : Option Nat) := (state, select prev u)
theorem stored_state_unchanged (s : α) (p : Detail) (u : Option Nat) :
 (observe s p u).1 = s := rfl
end VCTS
