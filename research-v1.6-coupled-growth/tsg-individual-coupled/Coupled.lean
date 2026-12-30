import Std.Tactic
namespace TSG
-- Abstract one-resource ledger, for nonnegative integer tokens.
theorem paid_balance (stock incoming ext spill pay send : Nat)
    (hspill : spill ≤ stock + incoming + ext)
    (hpay : pay ≤ stock + incoming + ext - spill)
    (hsend : send ≤ stock + incoming + ext - spill - pay) :
    stock + incoming + ext =
      (stock + incoming + ext - spill - pay - send) + send + spill + pay := by omega

theorem two_node_conservation
    (oldA flightA externalA usedA nextA sendA oldB flightB externalB usedB nextB sendB : Nat)
    (hA : oldA + flightA + externalA = nextA + sendA + usedA)
    (hB : oldB + flightB + externalB = nextB + sendB + usedB) :
    oldA + oldB + flightA + flightB + externalA + externalB =
      nextA + nextB + sendA + sendB + usedA + usedB := by omega

theorem finite_tank (a cap : Nat) : min a cap ≤ cap := Nat.min_le_right _ _
theorem overflow_balance (a cap : Nat) : min a cap + (a-cap) = a := by
  by_cases h : a ≤ cap
  · rw [Nat.min_eq_left h]; omega
  · have h' : cap ≤ a := by omega
    rw [Nat.min_eq_right h']; omega

-- Carried permits are not used. Paid radial growth and prefixCost growth consume disjoint budget.
theorem disjoint_debits (available radial prefixCost : Nat)
    (hr : radial ≤ available) (hp : prefixCost ≤ available-radial) :
    radial + prefixCost ≤ available := by omega

theorem no_current_send_as_input (arrived sent : Nat)
    (h : sent > 0) : arrived < arrived + sent := by omega

theorem grant_cap (g cap : Nat) (h : g ≤ cap) :
    g + (cap-g) = cap := by omega

theorem prefix_bounded (old target : Nat) (h : old < target) :
    old + 1 ≤ target := by omega

theorem radial_monotone (r : Nat) (h : r < 60) :
    r + 1 ≤ 60 ∧ r ≤ r+1 := by omega

theorem prune_id_disjoint (old fresh ceiling : Nat)
    (h₁ : old < ceiling) (h₂ : ceiling ≤ fresh) : old ≠ fresh := by omega

theorem old_grant_cannot_name_fresh (old fresh ceiling : Nat)
    (h₁ : old < ceiling) (h₂ : ceiling ≤ fresh) :
    (old == fresh) = false := by
  have h : old ≠ fresh := prune_id_disjoint old fresh ceiling h₁ h₂
  simpa using h

theorem no_photo_without_water (available light : Nat) (h : available = 0) :
    min available light = 0 := by simp [h]

theorem no_photo_without_light (available light : Nat) (h : light = 0) :
    min available light = 0 := by simp [h]

theorem initial_credit_only (r c : Nat) (h : c = 0) :
    min r c = 0 := by simp [h]

-- If an operation has no active permit, no unused numerical capacity may be applied.
theorem no_grant_zero_cap (grant cap : Nat) (h : grant ≤ cap) (hz : cap = 0) :
    grant = 0 := by omega
end TSG
