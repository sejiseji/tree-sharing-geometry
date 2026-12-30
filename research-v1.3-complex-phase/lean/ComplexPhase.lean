import Std
namespace ComplexPhase
structure ZC where
  re : Int
  im : Int
  deriving Repr, DecidableEq
def mul (a b : ZC) : ZC := ⟨a.re*b.re - a.im*b.im, a.re*b.im + a.im*b.re⟩
def conj (a : ZC) : ZC := ⟨a.re,-a.im⟩
def norm2 (a : ZC) : Int := a.re*a.re + a.im*a.im
def one : ZC := ⟨1,0⟩
theorem left_one (a : ZC) : mul one a = a := by cases a; simp [mul,one]
theorem right_one (a : ZC) : mul a one = a := by cases a; simp [mul,one]
theorem complex_comm (a b : ZC) : mul a b = mul b a := by
  cases a; cases b; simp [mul]
  constructor <;> ac_rfl
theorem complex_assoc (a b c : ZC) : mul (mul a b) c = mul a (mul b c) := by
  cases a with | mk x y =>
   cases b with | mk u v =>
    cases c with | mk s t =>
     simp only [mul, ZC.mk.injEq, Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add]
     constructor <;> simp only [Int.mul_assoc] <;> omega
theorem norm_product (a b : ZC) : norm2 (mul a b) = norm2 a * norm2 b := by
  cases a with | mk x y =>
   cases b with | mk u v =>
    simp only [norm2,mul,Int.sub_mul,Int.mul_sub,Int.add_mul,Int.mul_add]
    simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
    omega
theorem conjugate_inverse (a : ZC) : mul a (conj a) = ⟨norm2 a,0⟩ := by
  cases a with | mk x y =>
   simp [mul,conj,norm2, Int.mul_neg, Int.mul_comm] <;> omega
/-- Common planar factor may be applied once to an input before individual factors. -/
theorem share_factor (common offset input : ZC) :
    mul (mul common offset) input = mul offset (mul common input) := by
  rw [complex_comm common offset, complex_assoc]
/-- A changed phase cannot be treated as the same factor; e.g. quarter vs half turn. -/
theorem changed_phase_counterexample : mul ⟨0,1⟩ one ≠ mul ⟨-1,0⟩ one := by decide
/-- Fixed-axis rotation leaves the axial coordinate unchanged. -/
def rotateAxial (factor : ZC) (p : Int × ZC) : Int × ZC := (p.1, mul factor p.2)
theorem axis_unchanged (factor : ZC) (p : Int × ZC) : (rotateAxial factor p).1 = p.1 := rfl
theorem axial_composition (a b : ZC) (p : Int × ZC) :
    rotateAxial (mul a b) p = rotateAxial a (rotateAxial b p) := by
  simp [rotateAxial, complex_assoc]
theorem unit_norm_preserved (a b : ZC) (h : norm2 a = 1) :
    norm2 (mul a b) = norm2 b := by rw [norm_product,h,Int.one_mul]
/-- Rational unit factors: integer numerators and a nonzero denominator are kept separately. -/
theorem scaled_unit_product (a b : ZC) (da db : Int)
    (ha : norm2 a = da*da) (hb : norm2 b = db*db) :
    norm2 (mul a b) = (da*db)*(da*db) := by
  rw [norm_product,ha,hb]
  ac_rfl
def rotateX (p : Int × Int × Int) : Int × Int × Int := (p.1,-p.2.2,p.2.1)
def rotateY (p : Int × Int × Int) : Int × Int × Int := (p.2.2,p.2.1,-p.1)
theorem different_axes_do_not_commute :
    rotateX (rotateY (1,0,0)) ≠ rotateY (rotateX (1,0,0)) := by decide
end ComplexPhase
