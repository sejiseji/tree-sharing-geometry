import Std
namespace OCTS
def localize (base : Nat) (indices : List Nat) : List Nat :=
  indices.map (fun i => i - base)
def place (base : Nat) (indices : List Nat) : List Nat :=
  indices.map (fun i => base+i)
theorem restore_index (b i : Nat) (h : b ≤ i) : b+(i-b)=i := by omega
theorem local_index_in_block (b n i : Nat) (h1 : b≤i) (h2 : i<b+n) :
    i-b<n := by omega
theorem placed_index_in_block (b n i : Nat) (h : i<n) :
    b≤b+i ∧ b+i<b+n := by omega
theorem place_local (b : Nat) (xs : List Nat) (h : ∀ i ∈ xs, b ≤ i) :
    place b (localize b xs) = xs := by
  induction xs with
  | nil => rfl
  | cons i rest ih =>
    have hi : b≤i := h i (by simp)
    have hr : ∀ j ∈ rest, b≤j := by
      intro j hj
      exact h j (by simp [hj])
    simp only [place,localize,List.map_cons] at *
    rw [restore_index b i hi, ih hr]
theorem local_place (b : Nat) (xs : List Nat) : localize b (place b xs)=xs := by
  induction xs with
  | nil => rfl
  | cons i rest ih =>
    have h : b+i-b=i := by omega
    simp only [localize,place,List.map_cons] at *
    rw [h,ih]
theorem placement_preserves_arity (b : Nat) (xs : List Nat) :
    (place b xs).length=xs.length := by simp [place]
end OCTS
