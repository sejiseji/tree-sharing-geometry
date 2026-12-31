import Std

namespace G08

def anchor (c v s : Int) : Int := c + s * (v - c)

theorem identityAnchor (c v : Int) : anchor c v 1 = v := by
  simp [anchor]
  omega

theorem shiftAnchor (c v s d : Int) :
    anchor c v (s + d) = anchor c v s + d * (v - c) := by
  simp [anchor, Int.add_mul]
  omega

theorem translateAnchor (c v s d : Int) :
    anchor (c+d) (v+d) s = anchor c v s + d := by
  have h : v + d - (c + d) = v - c := by omega
  simp [anchor, h]
  omega

theorem oppositeRingCenter (c v s : Int) :
    anchor c (c+v) s + anchor c (c-v) s = 2*c := by
  have a : c+v-c=v := by omega
  have b : c-v-c= -v := by omega
  simp [anchor, a, b, Int.mul_neg]
  omega

theorem embeddedCenterInvariant (c s : Int) :
    anchor c c s = c := by simp [anchor]

theorem monotoneParentSupport (child pre post : Nat)
    (h₁ : child ≤ pre) (h₂ : pre ≤ post) : child ≤ post := Nat.le_trans h₁ h₂

theorem belowThresholdCannotCut (child parent threshold : Nat)
    (h₁ : child ≤ parent) (h₂ : parent < threshold) :
    ¬ threshold ≤ child := by omega

theorem paidJointConservation (water carbon costW costC : Nat)
    (hw : costW ≤ water) (hc : costC ≤ carbon) :
    (water-costW)+costW=water ∧ (carbon-costC)+costC=carbon := by omega

theorem distinctBudNotWound (wound bud : Nat) (h : bud < wound) : bud ≠ wound := by omega

theorem newbornNotFrozen (t born : Nat) (h : t < born) : ¬ born ≤ t := by omega

example : anchor 10 14 2 = 18 := by decide
example : anchor 10 10 2 = 10 := by decide
example : ¬ 50 ≤ (49 : Nat) := by decide

end G08
