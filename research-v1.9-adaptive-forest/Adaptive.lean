import Std
namespace TSG
-- Discrete contract algebra. The affine box envelope is shown for integer
-- coordinates; Godot floating-point rasterization is inspected separately.
theorem sumBounds (a b c x y z : Int)
    (ha : -a ≤ x ∧ x ≤ a) (hb : -b ≤ y ∧ y ≤ b) (hc : -c ≤ z ∧ z ≤ c) :
    -(a+b+c) ≤ x+y+z ∧ x+y+z ≤ a+b+c := by omega
theorem translateBounds (c r e p d : Int)
    (hr : c-r ≤ p ∧ p ≤ c+r) (he : -e ≤ d ∧ d ≤ e) :
    c-r-e ≤ p+d ∧ p+d ≤ c+r+e := by omega
theorem enlargeEnvelope (lo hi e f p : Int)
    (hef : e ≤ f) (h : lo-e ≤ p ∧ p ≤ hi+e) :
    lo-f ≤ p ∧ p ≤ hi+f := by omega
def eligible (valid : Bool) (bound cap : Nat) : Bool := valid && (bound ≤ cap)
def selectProxy (valid : Bool) (bound cap proxyCost directCost : Nat) : Bool :=
    eligible valid bound cap && (proxyCost < directCost)
theorem invalidDirect (b c p d : Nat) : selectProxy false b c p d = false := by simp [selectProxy,eligible]
theorem budgetDirect (b c p d : Nat) (h : c < b) :
    selectProxy true b c p d = false := by simp [selectProxy,eligible,Nat.not_le_of_lt h]
theorem selectedSafe (v : Bool) (b c p d : Nat) (h : selectProxy v b c p d = true) :
    v = true ∧ b ≤ c ∧ p < d := by
  cases v <;> simp_all [selectProxy,eligible]
theorem tieDirect (v : Bool) (b c d : Nat) : selectProxy v b c d d = false := by simp [selectProxy,eligible]
theorem predictionCannotOverride (v : Bool) (b c p d : Nat)
    (h : selectProxy v b c p d) : b ≤ c := by exact (selectedSafe v b c p d h).2.1
-- Break-even with a known nonnegative per-step saving; no prediction guarantee.
theorem amortized (setup n saving : Nat) (h : setup ≤ n*saving) (base : Nat) :
    setup+n*base ≤ n*(base+saving) := by rw [Nat.mul_add]; omega
theorem recertificationCost (setup rebuild n : Nat) :
    setup ≤ setup+n*rebuild := by omega
theorem thresholdMonotone (s n m : Nat) (h : n ≤ m) (h2 : s ≤ n) : s ≤ m := Nat.le_trans h2 h
theorem capReject (actual limit : Nat) (h : limit < actual) :
    ¬ actual ≤ limit := Nat.not_le_of_lt h
theorem chunkKeyEquality {α β : Type} (f : α → β) (x y : α) (h : x = y) :
    f x = f y := congrArg f h
-- The conservative resource estimate uses 36 logical bytes per vertex and
-- three vertices per unindexed triangle.
theorem unindexedBytes (n : Nat) : (3*n)*36 = 108*n := by omega
theorem savedBytes (a b : Nat) (h : a ≤ b) : 108*a ≤ 108*b := Nat.mul_le_mul_left 108 h
end TSG
