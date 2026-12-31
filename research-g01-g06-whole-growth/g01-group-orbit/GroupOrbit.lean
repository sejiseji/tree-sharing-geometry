import Std
namespace TSG.GroupOrbit
structure Q where
  w : Int
  x : Int
  y : Int
  z : Int
  deriving Repr, DecidableEq

def mul (a b : Q) : Q :=
  ⟨a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z,
    a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,
    a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,
    a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w⟩
def conj (a : Q) : Q := ⟨a.w,-a.x,-a.y,-a.z⟩
def neg (a : Q) : Q := ⟨-a.w,-a.x,-a.y,-a.z⟩
def norm2 (a : Q) : Int := a.w*a.w+a.x*a.x+a.y*a.y+a.z*a.z
def one : Q := ⟨1,0,0,0⟩
def rotNum (a p : Q) : Q := mul (mul a p) (conj a)

theorem left_one (a : Q) : mul one a = a := by cases a; simp [mul,one]
theorem right_one (a : Q) : mul a one = a := by cases a; simp [mul,one]
theorem assoc (a b c : Q) : mul (mul a b) c = mul a (mul b c) := by
  cases a; cases b; cases c
  simp only [mul,Q.mk.injEq,Int.sub_mul,Int.add_mul,Int.mul_sub,Int.mul_add]
  repeat' constructor
  all_goals simp only [Int.mul_assoc] <;> omega

theorem conj_mul (a b : Q) : conj (mul a b) = mul (conj b) (conj a) := by
  cases a; cases b
  simp only [conj,mul,Q.mk.injEq,Int.neg_mul,Int.mul_neg,Int.neg_neg]
  repeat' constructor
  all_goals (try simp only [Int.mul_comm,Int.mul_left_comm]); all_goals omega

theorem conj_conj (a : Q) : conj (conj a) = a := by cases a; simp [conj]
theorem norm_conj (a : Q) : norm2 (conj a) = norm2 a := by
  cases a; simp [norm2,conj,Int.neg_mul,Int.mul_neg]
theorem norm_product (a b : Q) : norm2 (mul a b) = norm2 a * norm2 b := by
  cases a; cases b
  simp only [norm2,mul,Int.sub_mul,Int.add_mul,Int.mul_sub,Int.mul_add]
  simp only [Int.mul_assoc,Int.mul_comm,Int.mul_left_comm]
  omega

theorem conjugate_inverse_num (a : Q) : mul a (conj a) = ⟨norm2 a,0,0,0⟩ := by
  cases a
  simp only [mul,conj,norm2,Q.mk.injEq,Int.mul_neg,Int.neg_mul]
  repeat' constructor
  all_goals (try simp only [Int.mul_comm,Int.mul_left_comm]); all_goals omega

theorem rot_composition (a b p : Q) : rotNum (mul a b) p = rotNum a (rotNum b p) := by
  simp only [rotNum,conj_mul,assoc]

theorem rot_norm (a p : Q) : norm2 (rotNum a p) = norm2 a * norm2 p * norm2 a := by
  simp [rotNum,norm_product,norm_conj]

theorem pure_stays_pure (a p : Q) (hp : p.w=0) : (rotNum a p).w=0 := by
  cases a; cases p
  simp only [rotNum,mul,conj,Int.sub_mul,Int.add_mul,Int.mul_sub,Int.mul_add,Int.mul_neg,Int.neg_mul] at *
  subst_vars
  simp only [Int.mul_zero,Int.zero_mul,Int.zero_add,Int.sub_zero,Int.mul_assoc,Int.mul_comm,Int.mul_left_comm]
  omega

theorem double_cover (a p : Q) : rotNum (neg a) p = rotNum a p := by
  cases a; cases p
  simp only [rotNum,neg,mul,conj,Q.mk.injEq,Int.neg_mul,Int.mul_neg,Int.neg_neg,
    Int.sub_mul,Int.add_mul,Int.mul_sub,Int.mul_add]
  repeat' constructor
  all_goals omega

theorem rotation_noncommuting : mul ⟨1,1,0,0⟩ ⟨1,0,1,0⟩ ≠ mul ⟨1,0,1,0⟩ ⟨1,1,0,0⟩ := by decide

-- If all vertex and socket payloads are recovered, indexed ports and stable IDs
-- are unchanged. Sharing a shape alone is not permission to share state.
theorem indexed_port_preserved {V : Type} (a b : Nat → V) (h : ∀ i, a i = b i) (port : Nat) : a port = b port := h port
theorem retain_state {A B : Type} (x y : A) (state : B) (h:x=y) : (x,state)=(y,state) := by rw [h]
theorem nonmerge_distinct_state {A B : Type} (x : A) (s t : B) (h:s≠t) : (x,s)≠(x,t) := by
  intro e; exact h (congrArg Prod.snd e)
-- Ordered oriented-frame invariants used by the finite orbit classifier.
structure V where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq
def dot (a b : V) : Int := a.x*b.x+a.y*b.y+a.z*b.z
def cross (a b : V) : V := ⟨a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x⟩
theorem cross_left_orthogonal (a b : V) : dot a (cross a b) = 0 := by
  cases a; cases b; simp only [dot,cross,Int.mul_sub,Int.mul_assoc,Int.mul_comm,Int.mul_left_comm]; omega
theorem cross_right_orthogonal (a b : V) : dot b (cross a b) = 0 := by
  cases a; cases b; simp only [dot,cross,Int.mul_sub,Int.mul_assoc,Int.mul_comm,Int.mul_left_comm]; omega
theorem gram_determinant (a b : V) : dot (cross a b) (cross a b) = dot a a * dot b b - dot a b * dot a b := by
  cases a; cases b
  simp only [dot,cross,Int.sub_mul,Int.add_mul,Int.mul_sub,Int.mul_add,Int.mul_assoc,Int.mul_comm,Int.mul_left_comm]
  omega
theorem spatial_rotation_noncommuting :
  rotNum (mul ⟨1,1,0,0⟩ ⟨1,0,1,0⟩) ⟨0,7,11,13⟩ ≠
  rotNum (mul ⟨1,0,1,0⟩ ⟨1,1,0,0⟩) ⟨0,7,11,13⟩ := by decide
end TSG.GroupOrbit
