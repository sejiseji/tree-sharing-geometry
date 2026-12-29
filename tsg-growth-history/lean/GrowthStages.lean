import Std
namespace TSG
def eligible (stage cap host slot : Nat) : Prop :=
 stage < cap ∧ max 2 (slot+1) ≤ host
instance (s c h p : Nat) : Decidable (eligible s c h p) := by unfold eligible; infer_instance
def advance (stage cap host slot : Nat) (grant : Bool) : Nat :=
 if grant = true ∧ eligible stage cap host slot then stage+1 else stage
theorem stage_monotone (s c h p : Nat) (g : Bool) : s≤advance s c h p g := by
 unfold advance; split <;> omega
theorem stage_bounded (s c h p : Nat) (g : Bool) (bound : s≤c) :
 advance s c h p g≤c := by
 unfold advance; split
 · next hp => have hs := hp.2.1; omega
 · exact bound
theorem parent_precedes (s c h p : Nat) (g : Bool)
 (grow : s < advance s c h p g) : max 2 (p+1)≤h := by
 unfold advance at grow; split at grow
 · next hp => exact hp.2.2
 · omega
theorem refused_grant_stays (s c h p : Nat) :
 advance s c h p false = s := by simp [advance]
theorem immature_parent_stays (s c h p : Nat) (g : Bool) (hbad : h<max 2 (p+1)) :
 advance s c h p g=s := by
 unfold advance;split
 · next hgood => have hh:=hgood.2.2; omega
 · rfl
def settle (capacity : Nat) (ordered : List Nat) := ordered.take capacity
theorem grant_capacity (capacity : Nat) (ordered : List Nat) :
 (settle capacity ordered).length≤capacity := by
 simp [settle,List.length_take]; omega
theorem capacity_conservation (capacity : Nat) (ordered : List Nat) :
 (settle capacity ordered).length+(capacity-(settle capacity ordered).length)=capacity := by
 have h := grant_capacity capacity ordered; omega
theorem prefix_inclusion (xs : List α) (s t : Nat) (h : s≤t) :
 (xs.take t).take s=xs.take s := by simp [List.take_take, Nat.min_eq_left h]
theorem exact_recovery_at_full (xs : List α) : xs.take xs.length=xs := by simp
theorem dirty_free_unchanged (s : Nat) (g : Bool) (h : g=false) (c hst p : Nat) :
 advance s c hst p g=s := by simp [h,advance]
end TSG
