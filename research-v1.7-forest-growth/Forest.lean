import Std
namespace TSG.Forest

-- Arithmetic lemmas for the model's accounting and admissibility contracts.
-- These are not a formal refinement of the Python simulator or renderer.
theorem allocation_decomp (s n : Nat) : s % n + n * (s / n) = s :=
  Nat.mod_add_div s n

theorem split_bound (s n : Nat) (h : 0 < n) : s % n < n :=
  Nat.mod_lt s h

theorem debit_exact (stock cost : Nat) (h : cost ≤ stock) :
    stock - cost + cost = stock := by omega

theorem transfer_conserves (stock recv sent : Nat) (h : sent ≤ stock) :
    stock - sent + (recv + sent) = stock + recv := by omega

theorem delayed_send_conserves (stock flights sent : Nat) (h : sent ≤ stock) :
    stock - sent + (flights + sent) = stock + flights := by omega

theorem photosynthesis_water (water used : Nat) (h : used ≤ water) :
    water - used + used = water := by omega

theorem photosynthesis_carbon (carbon used : Nat) :
    carbon + 3 * used = carbon + used + used + used := by omega

theorem growth_water (stock : Nat) (h : 4 ≤ stock) :
    stock - 4 + 2 + 2 = stock := by omega

theorem growth_carbon (stock : Nat) (h : 12 ≤ stock) :
    stock - 12 + 8 + 4 = stock := by omega

theorem cap_spill (stock cap : Nat) :
    min stock cap + (stock - cap) = stock := by
  omega

theorem prune_conserves_with_loss (stock removed : Nat) (h : removed ≤ stock) :
    stock - removed + removed = stock := by omega

theorem new_id_not_retired (old next : Nat) (h : old < next) :
    old ≠ next := by omega

theorem parent_before_child (p fresh : Nat) (h : p < fresh) :
    p ≠ fresh ∧ ¬ fresh < p := by omega

theorem allocation_key_safe (s s' n n' : Nat) (hs : s = s') (hn : n = n')
    (rank : Nat) :
    s / n + (if rank < s % n then 1 else 0) =
    s' / n' + (if rank < s' % n' then 1 else 0) := by simp [hs, hn]

theorem reservation_distinct (p q : Nat) (occupied : Nat → Prop)
    (h : ¬ (occupied q ∨ q = p)) : q ≠ p := by
  intro he
  exact h (Or.inr he)

theorem prune_reserve (live reserve removed cap : Nat)
    (h : live + reserve ≤ cap) (hr : removed ≤ live) :
    live - removed + (reserve + removed) ≤ cap := by omega

theorem regrow_consumes_reserve (live reserve cap : Nat)
    (h : live + reserve ≤ cap) (hr : 0 < reserve) :
    live + 1 + (reserve - 1) ≤ cap := by omega

theorem normal_birth_preserves_reserve (live reserve cap : Nat)
    (h : live + reserve < cap) : live + 1 + reserve ≤ cap := by omega

theorem stale_arrival_refused (old fresh : Nat) (h : old < fresh) :
    ¬ (old = fresh) := by omega

-- Direction choice can change when the neighboring environment changes.
def choiceScore (light density : Int) : Int := 5 * light - 4 * density
example : choiceScore 14 0 > choiceScore 10 0 := by decide
example : choiceScore 14 8 < choiceScore 10 0 := by decide

end TSG.Forest
