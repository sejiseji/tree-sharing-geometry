import Std

theorem local_water_balance (w retain send used : Nat) (h : w = retain + send + used) : retain + used ≤ w := by omega

theorem local_carbon_balance (c produce retain send used : Nat) (h : c + produce = retain + send + used) : used ≤ c + produce := by omega

theorem compose_two_balances (a b x y s t e f : Nat)
    (h₁ : a = x + s + e) (h₂ : b + s = y + t + f) : a + b = x + y + t + e + f := by omega

theorem settlement_with_delay (oldStored oldFlight supply newStored newFlight consumed : Nat)
    (h : oldStored + oldFlight + supply = newStored + newFlight + consumed) :
      newStored + newFlight ≤ oldStored + oldFlight + supply := by omega

theorem no_same_tick_relay (old : Nat) (h : old = 0) : min old 12 = 0 := by simp [h]

theorem cap_safe (stock cap : Nat) : min stock cap ≤ stock := Nat.min_le_left _ _

theorem allocation_safe (stock a b c : Nat) (h : a + b + c ≤ stock) : a ≤ stock ∧ b ≤ stock ∧ c ≤ stock := by omega

theorem pure_proposal_share {A B : Type} (f : A → B) (a b : A) (h : a = b) : f a = f b := congrArg f h

theorem no_creation_without_input (stored flight consumed : Nat) (h : 0 = stored + flight + consumed) : stored = 0 ∧ flight = 0 ∧ consumed = 0 := by omega

theorem three_node_transport (oldR oldT oldC arriveR arriveT arriveC grant usedR usedT usedC newR newT newC sendR sendT sendC : Nat)
  (hr : oldR + arriveR + grant = newR + sendR + usedR)
  (ht : oldT + arriveT = newT + sendT + usedT)
  (hc : oldC + arriveC = newC + sendC + usedC) :
    oldR+oldT+oldC+arriveR+arriveT+arriveC+grant = newR+newT+newC+sendR+sendT+sendC+usedR+usedT+usedC := by omega
