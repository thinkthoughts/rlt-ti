import Mathlib

namespace RLT.TI

-- TI-02: conditional on each PLV lying in [0,1].
theorem convex_bound (a b c x y z : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c)
    (hs : a + b + c = 1)
    (hx : 0 ≤ x) (hx' : x ≤ 1)
    (hy : 0 ≤ y) (hy' : y ≤ 1)
    (hz : 0 ≤ z) (hz' : z ≤ 1) :
    0 ≤ a*x+b*y+c*z ∧ a*x+b*y+c*z ≤ 1 := by
  constructor
  · exact add_nonneg (add_nonneg (mul_nonneg ha hx) (mul_nonneg hb hy)) (mul_nonneg hc hz)
  · have h1 := mul_le_mul_of_nonneg_left hx' ha
    have h2 := mul_le_mul_of_nonneg_left hy' hb
    have h3 := mul_le_mul_of_nonneg_left hz' hc
    linarith

-- Algebraic counterexample; continuous PLV realizability is a separate obligation.
theorem signed_weight_counterexample :
    (2 : ℝ) + (-1) + 0 = 1 ∧  (1 : ℝ) < 2*1 + (-1)*0 + 0*0 := by
  norm_num

-- TI-03: phase difference invariant for equal slopes (not a dynamics proof).
theorem constant_phase_difference (w t a b : ℝ) :
    (w*t+a)-(w*t+b) = a-b := by ring

-- TI-04.
theorem margin_positive (s c : ℝ) : 0 < s-c ↔ c < s := by
  exact sub_pos

-- TI-05: abstract example with a separately specified amplitude safe set.
theorem margin_not_viability :
    ∃ s c amplitude : ℝ, s = 1 ∧ 0 < s-c ∧ ¬ amplitude ≤ 1 := by
  refine ⟨1, 1/2, 2, ?_⟩
  norm_num

-- TI-09: equal masses at two distinct frequency bins.
theorem centroid_not_peak :
    ((10 : ℝ)+30)/2 = 20 ∧ (20 : ℝ) ≠ 10 ∧ (20 : ℝ) ≠ 30 := by norm_num

-- TI-12: finite, observed crossing times only.
theorem lead_time_positive (failure baseline sync : ℝ) :
    0 < min failure baseline - sync ↔ sync < failure ∧ sync < baseline := by
  rw [sub_pos, lt_min_iff]

-- TI-13: uniqueness under invariant intercept and constant coupling.
theorem interference_unique (h b u v : ℝ) (hne : v-u ≠ 0) :
    ((h+b*v)-(h+b*u))/(v-u) = b := by
  apply (div_eq_iff hne).2
  ring

#print axioms convex_bound
#print axioms signed_weight_counterexample
#print axioms constant_phase_difference
#print axioms margin_positive
#print axioms margin_not_viability
#print axioms centroid_not_peak
#print axioms lead_time_positive
#print axioms interference_unique

end RLT.TI
