import Std
namespace FOCS
structure Tree (T B L R : Type) where
 trunk : T
 branch : B
 leaves : L
 roots : R
def setLeaves (s : Tree T B L R) (l : L) : Tree T B L R := {s with leaves := l}
def setTrunk (s : Tree T B L R) (t : T) : Tree T B L R := {s with trunk := t}
theorem leaf_edit_separate (s : Tree T B L R) (l : L) :
 (setLeaves s l).trunk = s.trunk ∧ (setLeaves s l).branch = s.branch ∧
 (setLeaves s l).roots = s.roots := by simp [setLeaves]
theorem trunk_edit_separate (s : Tree T B L R) (t : T) :
 (setTrunk s t).branch = s.branch ∧ (setTrunk s t).leaves = s.leaves ∧
 (setTrunk s t).roots = s.roots := by simp [setTrunk]
theorem edits_commute_as_data (s : Tree T B L R) (l : L) (t : T) :
 setLeaves (setTrunk s t) l = setTrunk (setLeaves s l) t := by rfl
/-- Admission is separate from storage. Edits need all three interfaces checked. -/
def Valid (tb : T → B → Prop) (bl : B → L → Prop) (tr : T → R → Prop)
 (s : Tree T B L R) : Prop :=
 tb s.trunk s.branch ∧ bl s.branch s.leaves ∧ tr s.trunk s.roots
theorem replace_leaf_if_compatible (s : Tree T B L R) (l : L)
 (tb : T → B → Prop) (bl : B → L → Prop) (tr : T → R → Prop)
 (h : Valid tb bl tr s) (hl : bl s.branch l) :
 Valid tb bl tr (setLeaves s l) := by
 exact ⟨h.1,hl,h.2.2⟩
theorem replace_trunk_if_compatible (s : Tree T B L R) (t : T)
 (tb : T → B → Prop) (bl : B → L → Prop) (tr : T → R → Prop)
 (h : Valid tb bl tr s) (htb : tb t s.branch) (htr : tr t s.roots) :
 Valid tb bl tr (setTrunk s t) := by exact ⟨htb,h.2.1,htr⟩
/-- Deterministic shared evaluation is sound only with equal complete dependency keys. -/
theorem complete_key_sufficient {K O : Type} (eval : K → O) (k₁ k₂ : K)
 (h : k₁ = k₂) : eval k₁ = eval k₂ := congrArg eval h
structure Env where
 light : Nat
 soil : Nat
 deriving DecidableEq
def toyGrowth (shape : Nat) (e : Env) : Nat := shape + min e.light e.soil
theorem equal_shape_not_enough :
 toyGrowth 5 ⟨1,4⟩ ≠ toyGrowth 5 ⟨3,4⟩ := by decide
end FOCS
