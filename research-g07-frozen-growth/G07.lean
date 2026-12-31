import Lean
namespace G07

-- Abstract integer budget, with independent costs. The concrete Python run
-- is checked separately; this is not a refinement proof of that code.
structure Budget where
  water : Nat
  carbon : Nat
deriving DecidableEq, Repr

def canPay (b d : Budget) : Prop := d.water ≤ b.water ∧ d.carbon ≤ b.carbon
def spend (b d : Budget) : Budget := ⟨b.water - d.water, b.carbon - d.carbon⟩

theorem water_conservation (b d : Budget) (h : canPay b d) :
  (spend b d).water + d.water = b.water := by
  have hw := h.1
  simp [spend]
  omega

theorem carbon_conservation (b d : Budget) (h : canPay b d) :
  (spend b d).carbon + d.carbon = b.carbon := by
  have hc := h.2
  simp [spend]
  omega

theorem pay_twice_water (b d e : Budget) (hd : canPay b d)
    (he : canPay (spend b d) e) : d.water + e.water ≤ b.water := by
  have hdw := hd.1
  have hew := he.1
  simp [spend] at hew
  omega

theorem pay_twice_carbon (b d e : Budget) (hd : canPay b d)
    (he : canPay (spend b d) e) : d.carbon + e.carbon ≤ b.carbon := by
  have hdc := hd.2
  have hec := he.2
  simp [spend] at hec
  omega

theorem disjoint_not_enough (a b supply : Nat) (h : supply < a + b) : ¬ (a + b ≤ supply) := by omega

theorem different_draw_keys (tick a b : Nat) (hab : a ≠ b) :
    (tick,a) ≠ (tick,b) := by
  intro h
  exact hab (congrArg Prod.snd h)

theorem fresh_id (newId oldId : Nat) (historical : oldId < newId) :
    newId ≠ oldId := by omega

theorem radius_bound (r support : Nat) (grant : r < support) : r+1 ≤ support := by omega

theorem thin_parent_never_eligible (r parent limit : Nat)
    (support : r ≤ parent) (thin : parent < limit) : ¬ limit ≤ r := by omega

theorem radial_crossing (r limit : Nat)
    (before : r < limit) (after : limit ≤ r+1) : r+1=limit := by omega

theorem cap_released (live removed cap added : Nat)
    (valid : live ≤ cap) (rem : removed ≤ live) (newBound : added ≤ removed) :
    live-removed+added ≤ cap := by omega

theorem near_bud_not_wound (slot wound : Nat) (near : slot+1=wound) : slot ≠ wound := by omega

theorem below_cut_retains (slot wound : Nat) (h : slot<wound) : ¬ wound≤slot := by omega

theorem exact_anchor_transport (start oldCenter oldRadius newCenter newRadius normal : Int)
    (attached : start=oldCenter+oldRadius*normal) :
    start+(newCenter+newRadius*normal-(oldCenter+oldRadius*normal))=
    newCenter+newRadius*normal := by
  rw [attached]
  omega

-- Independent coordinates and shared reservations: concrete priority witness.
def reserve (occupied : List Nat) (choices : List Nat) : Option Nat :=
  choices.find? (fun c => !(occupied.contains c))
example : reserve [] [1,2] = some 1 := by decide
example : reserve [1] [1,3] = some 3 := by decide
example : reserve [1] [1,2] = some 2 := by decide
example : ¬canPay ⟨1,20⟩ ⟨2,3⟩ := by simp [canPay]
example : ¬canPay ⟨20,2⟩ ⟨2,3⟩ := by simp [canPay]
end G07
