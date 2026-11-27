import Resolution
import Audit

/-!
# RLT-TI-001c acceptance corrections

B-04 (TI-16): five distinct statements about 1:1 PLV under a constant per-sample
phase mismatch and about harmonic locking, plus one paired example on a single
sample set. No universal synchronization observable is selected.

B-05 (TI-13): identifiability of both the device coupling and the invariant
intercept from two distinct controlled currents, kept separate from numerical
conditioning (error amplification) and from experimental feasibility (whether the
intercept really stays invariant across excitation conditions — an assumption).

`lean/Resolution.lean` is unchanged; every statement concerns its stated model.

RLT-TI-001d additions (final mathematical acceptance corrections):
* C-01 `plvWindowOpt_bounds`: the defined (option-valued) window PLV lies in
  [0, 1]; `RLT.TI.Audit.plv_window_le_one` keeps its total-function semantics.
* C-04 `coupling_design_criterion`: a sufficient current-separation criterion
  derived from `coupling_estimate_error`.
-/

namespace RLT.TI.Acceptance

open Complex Finset RLT.TI.Resolution

/-! ## C-01 (TI-01, TI-10): defined window PLV -/

/-- C-01. Whenever the option-valued window PLV is defined (`some v`, i.e. T > 0
and the phasor is interval-integrable on the window), its value lies in [0, 1].
This is the bound for the defined measurement quantity; the total-valued
expression bound `RLT.TI.Audit.plv_window_le_one` is retained separately. -/
theorem plvWindowOpt_bounds (φ : ℝ → ℝ) (T t : ℝ) {v : ℝ}
    (h : plvWindowOpt φ T t = some v) : 0 ≤ v ∧ v ≤ 1 := by
  unfold plvWindowOpt at h
  split_ifs at h with hc
  obtain rfl := Option.some.inj h
  exact ⟨norm_nonneg _, RLT.TI.Audit.plv_window_le_one φ hc.1⟩

/-! ## B-04 (TI-16) -/

/-- Sampled 1:1 PLV of a phase difference advancing by δ per sample over n samples. -/
noncomputable def mismatchPLV (n : ℕ) (δ : ℝ) : ℝ :=
  ‖(1 / (n : ℂ)) * ∑ k ∈ Finset.range n, Complex.exp ((((k : ℝ) * δ : ℝ) : ℂ) * Complex.I)‖

/-- (1) Fixed non-aliased mismatch. The hypothesis e^{iδ} ≠ 1 used below holds
exactly when δ is not an integer multiple of 2π, i.e. when the per-sample
mismatch is not aliased to zero phase advance. -/
theorem nonaliased_iff (δ : ℝ) :
    Complex.exp ((δ : ℂ) * Complex.I) ≠ 1 ↔ ∀ m : ℤ, δ ≠ m * (2 * Real.pi) := by
  rw [Ne, Complex.exp_eq_one_iff, not_exists]
  refine forall_congr' fun m => not_congr ?_
  constructor
  · intro h
    have h' := congrArg Complex.im h
    simp at h'
    linarith
  · intro h
    rw [h]
    push_cast
    ring

/-- (2) Inverse-window-length upper bound: PLV ≤ 2 / (n·|e^{iδ} − 1|). -/
theorem mismatchPLV_le_inv_window {n : ℕ} (hn : 0 < n) (δ : ℝ)
    (hδ : Complex.exp ((δ : ℂ) * Complex.I) ≠ 1) :
    mismatchPLV n δ ≤ 2 / ((n : ℝ) * ‖Complex.exp ((δ : ℂ) * Complex.I) - 1‖) :=
  plv_linear_mismatch_le hn δ hδ

/-- (3) Exact cancellation over complete mismatch cycles: PLV = 0 when
(e^{iδ})ⁿ = 1. -/
theorem mismatchPLV_complete_cycles {n : ℕ} (hn : 0 < n) (δ : ℝ)
    (hδ : Complex.exp ((δ : ℂ) * Complex.I) ≠ 1)
    (hcyc : Complex.exp ((δ : ℂ) * Complex.I) ^ n = 1) :
    mismatchPLV n δ = 0 :=
  plv_linear_mismatch_whole_cycles hn δ hδ hcyc

/-- The quarter-turn mismatch: e^{i(−π/2)} = −i. -/
theorem exp_neg_quarter_turn : Complex.exp (((-(Real.pi / 2) : ℝ) : ℂ) * Complex.I) = -Complex.I := by
  have : (((-(Real.pi / 2) : ℝ) : ℂ) * Complex.I) = -((Real.pi : ℂ) / 2 * Complex.I) := by
    push_cast; ring
  rw [this, Complex.exp_neg, Complex.exp_pi_div_two_mul_I, Complex.inv_I]

/-- (4) PLV is not monotone in the window length. With δ = −π/2 per sample,
PLV is 1 at n = 1, 0 at n = 4 and 1/5 at n = 5: it falls to zero over a complete
cycle and rises again when the window extends past it. -/
theorem mismatchPLV_not_monotone :
    mismatchPLV 1 (-(Real.pi / 2)) = 1 ∧ mismatchPLV 4 (-(Real.pi / 2)) = 0 ∧
      mismatchPLV 5 (-(Real.pi / 2)) = 1 / 5 := by
  have hr : Complex.exp (((-(Real.pi / 2) : ℝ) : ℂ) * Complex.I) ≠ 1 := by
    rw [exp_neg_quarter_turn]
    intro h
    have := congrArg Complex.im h
    simp at this
  have h4 : (-Complex.I) ^ 4 = 1 := by
    rw [show (4 : ℕ) = 2 * 2 from rfl, pow_mul]; simp
  have hne : ‖-Complex.I - 1‖ ≠ 0 := by
    rw [← exp_neg_quarter_turn]; exact norm_ne_zero_iff.2 (sub_ne_zero.2 hr)
  refine ⟨?_, ?_, ?_⟩
  · unfold mismatchPLV; simp
  · exact plv_linear_mismatch_whole_cycles (by norm_num) _ hr (by rw [exp_neg_quarter_turn]; exact h4)
  · unfold mismatchPLV
    rw [plv_linear_mismatch (by norm_num) _ hr, exp_neg_quarter_turn,
      show (-Complex.I) ^ 5 = (-Complex.I) ^ 4 * (-Complex.I) from pow_succ _ 4, h4, one_mul]
    field_simp
    norm_num

/-- (5) Harmonic locking with positive integer indices p, q: if p·ω₁ = q·ω₂, the
p:q PLV equals 1 on every nonempty sample set. Specialization of the real-valued
`RLT.TI.Resolution.harmonic_lock`, which is retained. -/
theorem harmonic_lock_nat {N : ℕ} (hN : 0 < N) (p q : ℕ) (_hp : 0 < p) (_hq : 0 < q)
    (ω₁ ω₂ a b : ℝ) (h : (p : ℝ) * ω₁ = (q : ℝ) * ω₂) (t : Fin N → ℝ) :
    plv (fun k => (p : ℝ) * (ω₁ * t k + a) - (q : ℝ) * (ω₂ * t k + b)) = 1 :=
  harmonic_lock hN p q ω₁ ω₂ a b h t

/-- Paired example on one sample set. Samples t_k = k, k = 0,1,2,3; rhythms
φ₁ = (π/2)·t and φ₂ = π·t (so 2·ω₁ = 1·ω₂). On these same four samples the 1:1
PLV is exactly 0 and the 2:1 PLV is exactly 1. -/
theorem paired_example :
    plv (fun k : Fin 4 => (1 : ℝ) * (Real.pi / 2 * (k : ℝ) + 0) - (1 : ℝ) * (Real.pi * (k : ℝ) + 0)) = 0 ∧
    plv (fun k : Fin 4 => (2 : ℝ) * (Real.pi / 2 * (k : ℝ) + 0) - (1 : ℝ) * (Real.pi * (k : ℝ) + 0)) = 1 := by
  refine ⟨?_, ?_⟩
  · have hk : ∀ k : Fin 4,
        (1 : ℝ) * (Real.pi / 2 * (k : ℝ) + 0) - (1 : ℝ) * (Real.pi * (k : ℝ) + 0)
          = ((k : ℕ) : ℝ) * (-(Real.pi / 2)) := by
      intro k; ring
    unfold plv
    simp only [hk]
    rw [Fin.sum_univ_eq_sum_range (fun k => Complex.exp ((((k : ℝ) * (-(Real.pi / 2)) : ℝ) : ℂ) * Complex.I)) 4]
    exact (mismatchPLV_not_monotone).2.1
  · simpa using harmonic_lock_nat (N := 4) (by norm_num) 2 1 (by norm_num) (by norm_num)
      (Real.pi / 2) Real.pi 0 0 (by push_cast; ring) (fun k => (k : ℝ))

/-! ## B-05 (TI-13) -/

/-- Mathematical identifiability from two distinct controlled currents. Model:
reading y = H + k·I with an intercept H that is invariant across the two
excitation conditions (physical assumption, not proved here). If two candidate
pairs (H, k) and (H', k') produce identical readings at currents I₁ ≠ I₂, they
are equal: both the coupling and the intercept are identified. -/
theorem two_currents_identify (H k H' k' I₁ I₂ : ℝ) (hI : I₁ ≠ I₂)
    (h1 : H + k * I₁ = H' + k' * I₁) (h2 : H + k * I₂ = H' + k' * I₂) :
    k = k' ∧ H = H' := by
  have e : (k - k') * (I₁ - I₂) = 0 := by linarith
  have hk : k = k' := by
    rcases mul_eq_zero.1 e with h | h
    · linarith
    · exact absurd (sub_eq_zero.1 h) hI
  exact ⟨hk, by subst hk; linarith⟩

/-- Numerical conditioning (distinct from identifiability). With reading errors
|e₁|, |e₂| ≤ ε, the coupling estimate k̂ = (y₂ − y₁)/(I₂ − I₁) satisfies
|k̂ − k| ≤ 2ε / |I₂ − I₁|: error grows without bound as the currents approach
each other, although the model stays identifiable for every I₁ ≠ I₂. -/
theorem coupling_estimate_error (H k I₁ I₂ e₁ e₂ ε : ℝ) (hI : I₂ - I₁ ≠ 0)
    (he₁ : |e₁| ≤ ε) (he₂ : |e₂| ≤ ε) :
    |((H + k * I₂ + e₂) - (H + k * I₁ + e₁)) / (I₂ - I₁) - k| ≤ 2 * ε / |I₂ - I₁| := by
  have key : ((H + k * I₂ + e₂) - (H + k * I₁ + e₁)) / (I₂ - I₁) - k = (e₂ - e₁) / (I₂ - I₁) := by
    field_simp; ring
  rw [key, abs_div]
  have : |e₂ - e₁| ≤ 2 * ε := by
    calc |e₂ - e₁| ≤ |e₂| + |e₁| := abs_sub _ _
      _ ≤ 2 * ε := by linarith
  exact div_le_div_of_nonneg_right this (abs_nonneg _)

/-- Numerical conditioning for the intercept: Ĥ = (y₁·I₂ − y₂·I₁)/(I₂ − I₁)
satisfies |Ĥ − H| ≤ ε·(|I₁| + |I₂|) / |I₂ − I₁|. -/
theorem intercept_estimate_error (H k I₁ I₂ e₁ e₂ ε : ℝ) (hI : I₂ - I₁ ≠ 0)
    (he₁ : |e₁| ≤ ε) (he₂ : |e₂| ≤ ε) :
    |((H + k * I₁ + e₁) * I₂ - (H + k * I₂ + e₂) * I₁) / (I₂ - I₁) - H|
      ≤ ε * (|I₁| + |I₂|) / |I₂ - I₁| := by
  have key : ((H + k * I₁ + e₁) * I₂ - (H + k * I₂ + e₂) * I₁) / (I₂ - I₁) - H
      = (e₁ * I₂ - e₂ * I₁) / (I₂ - I₁) := by
    field_simp; ring
  rw [key, abs_div]
  have : |e₁ * I₂ - e₂ * I₁| ≤ ε * (|I₁| + |I₂|) := by
    calc |e₁ * I₂ - e₂ * I₁| ≤ |e₁ * I₂| + |e₂ * I₁| := abs_sub _ _
      _ = |e₁| * |I₂| + |e₂| * |I₁| := by rw [abs_mul, abs_mul]
      _ ≤ ε * |I₂| + ε * |I₁| := by gcongr
      _ = ε * (|I₁| + |I₂|) := by ring
  exact div_le_div_of_nonneg_right this (abs_nonneg _)

/-- C-04. Sufficient design criterion derived from `coupling_estimate_error`:
for ε ≥ 0, a target accuracy τ > 0 and distinct currents, a separation
|I₂ − I₁| ≥ 2ε/τ guarantees coupling-estimate error at most τ, under the same
measurement model (invariant intercept, exact known currents, additive reading
errors bounded by ε). It states no noise floor and no physical feasibility. -/
theorem coupling_design_criterion (H k I₁ I₂ e₁ e₂ ε τ : ℝ) (_hε : 0 ≤ ε) (hτ : 0 < τ)
    (hI : I₂ - I₁ ≠ 0) (hsep : 2 * ε / τ ≤ |I₂ - I₁|) (he₁ : |e₁| ≤ ε) (he₂ : |e₂| ≤ ε) :
    |((H + k * I₂ + e₂) - (H + k * I₁ + e₁)) / (I₂ - I₁) - k| ≤ τ := by
  have hpos : 0 < |I₂ - I₁| := abs_pos.2 hI
  have hb := coupling_estimate_error H k I₁ I₂ e₁ e₂ ε hI he₁ he₂
  have h2 : 2 * ε ≤ |I₂ - I₁| * τ := (div_le_iff₀ hτ).1 hsep
  have h3 : 2 * ε / |I₂ - I₁| ≤ τ := by
    rw [div_le_iff₀ hpos]; linarith
  exact hb.trans h3

end RLT.TI.Acceptance
