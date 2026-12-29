import Std
namespace DLFSA
/-- Integer metrics: outward-rounded milli-gray units and parts-per-million. -/
structure Metrics where
  mae : Nat
  high : Nat
  iou : Nat
  tileMax : Nat
  tile95 : Nat
  temporal : Nat
  deriving DecidableEq
def passes (m : Metrics) : Prop :=
  m.mae≤3000 ∧ m.high≤60000 ∧ 980000≤m.iou ∧
  m.tileMax≤30000 ∧ m.tile95≤12000 ∧ m.temporal≤4500
instance (m : Metrics) : Decidable (passes m) := by unfold passes; infer_instance
/-- Exact finite-pose and predecessor keys, including immutable observation revision. -/
structure Key where
  revision : Nat
  pose : Nat
  previous : Nat
  deriving DecidableEq
inductive Mode where | direct | plane | warp deriving DecidableEq, Repr
structure Cert where
  key : Key
  mode : Mode
  measured : Metrics
def admit (k : Key) (c : Option Cert) : Mode :=
  match c with
  | none => .direct
  | some cert => if k=cert.key ∧ passes cert.measured then cert.mode else .direct
theorem missing_falls_back (k : Key) : admit k none=.direct := rfl
theorem changed_key_falls_back (k : Key) (c : Cert) (h : k≠c.key) :
 admit k (some c)=.direct := by simp [admit,h]
theorem excessive_error_falls_back (k : Key) (c : Cert) (h : ¬ passes c.measured) :
 admit k (some c)=.direct := by simp [admit,h]
theorem approximation_requires_certificate (k : Key) (c : Cert)
 (h : admit k (some c)≠.direct) : k=c.key ∧ passes c.measured := by
 by_cases hc : k=c.key ∧ passes c.measured
 · exact hc
 · simp [admit,hc] at h
theorem bounds_on_admitted (k : Key) (c : Cert)
 (h : admit k (some c)≠.direct) : c.measured.mae≤3000 ∧ 980000≤c.measured.iou := by
 have p := (approximation_requires_certificate k c h).2
 exact ⟨p.1,p.2.2.1⟩
/-- No universal radius proof: geometry bound and observed image error are different predicates. -/
theorem geometric_threshold_not_image_certificate :
 ¬ passes ⟨2000,100000,970000,40000,13000,0⟩ := by decide
end DLFSA
