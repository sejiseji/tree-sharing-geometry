import Std
namespace TreeColor
universe u v w z a b c
variable {X : Type u} {K : Type v} {S : Type w} {C : Type z} {G : Type a} {I : Type b} {V : Type c}

def Shares (key : X → K) (direct : X → S → C) : Prop :=
  ∀ x y, key x = key y → ∀ s, direct x s = direct y s

def sharedColor (key : X → K) (rep : K → X) (direct : X → S → C) (x : X) (s : S) :=
  direct (rep (key x)) s

theorem shared_exact (key : X → K) (rep : K → X) (direct : X → S → C)
    (hrep : ∀ x, key (rep (key x)) = key x) (h : Shares key direct) :
    ∀ x s, sharedColor key rep direct x s = direct x s :=
  fun x s => h (rep (key x)) x (hrep x) s

theorem exact_implies_shares (key : X → K) (rep : K → X) (direct : X → S → C)
    (h : ∀ x s, sharedColor key rep direct x s = direct x s) :
    Shares key direct := by
  intro x y hxy s
  calc
    direct x s = sharedColor key rep direct x s := (h x s).symm
    _ = sharedColor key rep direct y s := by simp [sharedColor, hxy]
    _ = direct y s := h y s

theorem exact_iff (key : X → K) (rep : K → X) (direct : X → S → C)
    (hrep : ∀ x, key (rep (key x)) = key x) :
    (∀ x s, sharedColor key rep direct x s = direct x s) ↔ Shares key direct :=
  ⟨exact_implies_shares key rep direct, shared_exact key rep direct hrep⟩

theorem factorization_shares (key : X → K) (f : K → S → C) :
    Shares key (fun x s => f (key x) s) := by
  intro x y h s
  change f (key x) s = f (key y) s
  rw [h]

def output (geometry : G) (direct : X → S → C) (s : S) : G × (X → C) :=
  (geometry, fun x => direct x s)

theorem geometry_invariant (g : G) (f : X → S → C) (s t : S) :
    (output g f s).1 = (output g f t).1 := rfl

theorem color_and_geometry_exact (g : G) (key : X → K) (rep : K → X) (direct : X → S → C)
    (hrep : ∀ x, key (rep (key x)) = key x) (h : Shares key direct) (s : S) :
    output g (sharedColor key rep direct) s = output g direct s := by
  unfold output
  apply Prod.ext
  · rfl
  · funext x
    exact shared_exact key rep direct hrep h x s

def Local (dep : X → I → Prop) (f : X → (I → V) → C) : Prop :=
  ∀ x s t, (∀ i, dep x i → s i = t i) → f x s = f x t

theorem unchanged_outside_support (dep : X → I → Prop) (f : X → (I → V) → C)
    (h : Local dep f) (x : X) (s t : I → V)
    (hdisjoint : ∀ i, s i ≠ t i → ¬ dep x i) : f x s = f x t := by
  apply h x s t
  intro i hi
  classical
  by_cases he : s i = t i
  · exact he
  · exact False.elim (hdisjoint i he hi)

def patched (affected : X → Bool) (f : X → S → C) (old new : S) (x : X) :=
  if affected x then f x new else f x old

theorem exact_patch (affected : X → Bool) (f : X → S → C) (old new : S)
    (h : ∀ x, affected x = false → f x old = f x new) :
    ∀ x, patched affected f old new x = f x new := by
  intro x
  cases hx : affected x <;> simp [patched, hx, h]

def counter (x s : Bool) : Nat := if x && s then 1 else 0
theorem same_now : counter false false = counter true false := rfl
theorem different_later : counter false true ≠ counter true true := by decide
theorem same_now_not_shares : ¬ Shares (fun (_ : Bool) => ()) counter := by
  intro h
  have hh := h false true rfl true
  exact different_later hh

def seasonDepends (leaf : Bool) (s : Nat) : Nat := if leaf then s else 0
theorem bark_no_phenology (s t : Nat) : seasonDepends false s = seasonDepends false t := rfl
theorem leaf_phenology_distinct : seasonDepends true 0 ≠ seasonDepends true 1 := by decide

-- A model where season changes the number of leaves does not satisfy fixed geometry.
def leafCount (season : Bool) : Nat := if season then 0 else 10
theorem abscission_changes_geometry : leafCount false ≠ leafCount true := by decide
end TreeColor
