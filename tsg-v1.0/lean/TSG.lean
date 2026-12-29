import Std
namespace TSG
inductive Turn where | a | b | c | d deriving DecidableEq, Repr
def compose : Turn → Turn → Turn
  | .a, k => k
  | .b, .a => .b | .b, .b => .c | .b, .c => .d | .b, .d => .a
  | .c, .a => .c | .c, .b => .d | .c, .c => .a | .c, .d => .b
  | .d, .a => .d | .d, .b => .a | .d, .c => .b | .d, .d => .c
def V := Int × Int × Int
def add (p q : V) : V := (p.1+q.1,p.2.1+q.2.1,p.2.2+q.2.2)
def rot (k : Turn) (p : V) : V :=
  match k with
  | .a => p | .b => (-p.2.2,p.2.1,p.1)
  | .c => (-p.1,p.2.1,-p.2.2) | .d => (p.2.2,p.2.1,-p.1)
theorem rotation_comp (i j : Turn) (p : V) : rot i (rot j p) = rot (compose i j) p := by
  rcases p with ⟨x,y,z⟩
  cases i <;> cases j <;> simp [rot,compose]
theorem rotation_height (i : Turn) (p : V) : (rot i p).2.1 = p.2.1 := by
  cases i <;> rfl
theorem rotation_distribution (i : Turn) (p q : V) :
    rot i (add p q) = add (rot i p) (rot i q) := by
  cases i <;> simp [rot,add,Int.neg_add]
theorem add_assoc (p q r : V) : add (add p q) r = add p (add q r) := by
  simp [add,Int.add_assoc]
theorem frame_comp (i j : Turn) (p q d : V) :
    add p (rot i (add q (rot j d))) = add (add p (rot i q)) (rot (compose i j) d) := by
  rw [rotation_distribution, rotation_comp, add_assoc]
theorem root_height_safe (y d : Int) (hy : y ≤ 0) (hd : d ≤ 0) : y+d ≤ 0 := by omega
theorem crown_height_safe (y d : Int) (hy : y ≥ 0) (hd : d ≥ 0) : y+d ≥ 0 := by omega
theorem allocation_conserve (s d : Nat) : min s d + (s-min s d) = s := by omega
theorem allocation_bounded (s d : Nat) : min s d ≤ s ∧ min s d ≤ d := by omega
-- The following abstract tree is intentionally binary; Rust uses ordered variable-arity trees.
inductive Shape where
  | leaf : Nat → Shape
  | fork : Nat → Shape → Shape → Shape
  deriving DecidableEq
def count : Shape → Nat
  | .leaf _ => 1
  | .fork _ l r => 1 + count l + count r
def copies : Shape → Shape := fun t => Shape.fork 0 t t
theorem copies_count (t : Shape) : count (copies t) = 1+2*count t := by
  simp [copies,count]; omega
def editLeft (t u : Shape) : Shape :=
  match t with
  | .leaf n => .leaf n
  | .fork n _ r => .fork n u r
theorem occurrence_isolation (n : Nat) (l r u : Shape) :
  editLeft (.fork n l r) u = .fork n u r := rfl
theorem not_equal_if_distinct (n : Nat) (l r u : Shape) (h : l ≠ u) :
    Shape.fork n l r ≠ Shape.fork n u r := by
  intro eq
  cases eq
  exact h rfl
end TSG
namespace TSG
def grant (s d : Nat) := 2 * (min s d / 2)
theorem grant_cap_supply (s d : Nat) : grant s d ≤ s := by
  unfold grant
  omega
theorem grant_cap_demand (s d : Nat) : grant s d ≤ d := by
  unfold grant
  omega
theorem grant_even (s d : Nat) : grant s d % 2 = 0 := by
  unfold grant
  omega
theorem grant_ledger (s d : Nat) : grant s d + (s - grant s d) = s := by
  have h := grant_cap_supply s d
  omega
def allocate : Nat → List Nat → Nat × Nat
  | s, [] => (0,s)
  | s, d::ds =>
    let g := grant s d
    let tail := allocate (s-g) ds
    (g+tail.1,tail.2)
theorem all_grants_conserve (s : Nat) (ds : List Nat) :
    (allocate s ds).1 + (allocate s ds).2 = s := by
  induction ds generalizing s with
  | nil => simp [allocate]
  | cons d rest ih =>
    have h := ih (s-grant s d)
    have h2 := grant_ledger s d
    simp only [allocate]
    omega
-- Sharing a deterministic rule is safe only when the complete input is equal.
theorem complete_key_same_output {K R : Type} (f : K → R) (k1 k2 : K) (h : k1=k2) : f k1=f k2 := by
  rw [h]
theorem projection_not_sufficient :
    ∃ a b : Nat × Nat, a.1=b.1 ∧ a.2≠b.2 := by
  exact ⟨(1,0),(1,2),rfl,by decide⟩
end TSG
