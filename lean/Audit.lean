import Mathlib

/-!
# RLT-TI-001a audit theorems

Independent audit additions. They leave `lean/TI.lean` and `lean/Extensions.lean`
unchanged and introduce no new obligation; each theorem is evidence for a finding
in `docs/RLT-TI-001a-AUDIT.md` (finding IDs in comments).

Scope: every statement below is a mathematical proposition about the stated
model. None establishes sensor behaviour, phase-extraction fidelity, physical
coupling or physiological validity.
-/

namespace RLT.TI.Audit

open Complex Finset

/-- Discrete phase-locking value of `n` sampled phase differences. -/
noncomputable def plvDisc {n : ℕ} (δ : Fin n → ℝ) : ℝ :=
  ‖(1 / (n : ℂ)) * ∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖

/-- TI-01 (A-04), sampled analogue: for any nonempty window, 0 ≤ PLV ≤ 1. -/
theorem plvDisc_bounds {n : ℕ} (hn : 0 < n) (δ : Fin n → ℝ) :
    0 ≤ plvDisc δ ∧ plvDisc δ ≤ 1 := by
  refine ⟨norm_nonneg _, ?_⟩
  unfold plvDisc
  rw [norm_mul]
  have hsum : ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖ ≤ n := by
    calc ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖
        ≤ ∑ k : Fin n, ‖Complex.exp ((δ k : ℂ) * Complex.I)‖ := norm_sum_le _ _
      _ = n := by simp [Complex.norm_exp_ofReal_mul_I]
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have hinv : ‖(1 / (n : ℂ))‖ = 1 / (n : ℝ) := by
    rw [norm_div, norm_one, Complex.norm_natCast]
  rw [hinv]
  calc 1 / (n : ℝ) * ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖
      ≤ 1 / (n : ℝ) * n := by gcongr
    _ = 1 := by field_simp

/-- TI-01 (A-04), continuous window: the bound holds for every real phase
function and every positive window length. No measurability or integrability
hypothesis appears: Mathlib assigns the value 0 to a non-integrable integral,
so the bound is also satisfied by that junk value (finding A-07). -/
theorem plv_window_le_one (φ : ℝ → ℝ) {T t : ℝ} (hT : 0 < T) :
    ‖(1 / (T : ℂ)) * ∫ τ in (t - T)..t, Complex.exp ((φ τ : ℂ) * Complex.I)‖ ≤ 1 := by
  rw [norm_mul]
  have hint : ‖∫ τ in (t - T)..t, Complex.exp ((φ τ : ℂ) * Complex.I)‖ ≤ 1 * |t - (t - T)| :=
    intervalIntegral.norm_integral_le_of_norm_le_const (fun x _ => by
      rw [Complex.norm_exp_ofReal_mul_I])
  have hlen : |t - (t - T)| = T := by rw [sub_sub_cancel, abs_of_pos hT]
  rw [hlen, one_mul] at hint
  have hinv : ‖(1 / (T : ℂ))‖ = 1 / T := by
    rw [norm_div, norm_one, Complex.norm_real, Real.norm_eq_abs, abs_of_pos hT]
  rw [hinv]
  calc 1 / T * ‖∫ τ in (t - T)..t, Complex.exp ((φ τ : ℂ) * Complex.I)‖
      ≤ 1 / T * T := by gcongr
    _ = 1 := by field_simp

/-- A-07: the junk-value hazard made explicit. A phase function whose phasor is
not interval-integrable yields PLV equal to 0 in Lean, although the source's
quantity is undefined there. Stated for a general non-integrable phasor. -/
theorem plv_junk_zero (φ : ℝ → ℝ) {a b : ℝ}
    (h : ¬ IntervalIntegrable (fun τ => Complex.exp ((φ τ : ℂ) * Complex.I))
      MeasureTheory.volume a b) :
    ∫ τ in a..b, Complex.exp ((φ τ : ℂ) * Complex.I) = 0 :=
  intervalIntegral.integral_undef h

/-- TI-02 (A-05): with a zero weight, S = 1 while one pair has PLV 0. -/
theorem zero_weight_masks :
    (1 / 2 : ℝ) * 1 + (1 / 2) * 1 + 0 * 0 = 1 := by norm_num

/-- TI-02 (A-05) repair: strictly positive normalized weights make S = 1
equivalent to every pair being fully locked. -/
theorem full_sync_of_pos_weights (a b c x y z : ℝ)
    (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) (hs : a + b + c = 1)
    (hx : x ≤ 1) (hy : y ≤ 1) (hz : z ≤ 1)
    (hS : a * x + b * y + c * z = 1) :
    x = 1 ∧ y = 1 ∧ z = 1 := by
  have h1 : 0 ≤ a * (1 - x) := mul_nonneg ha.le (by linarith)
  have h2 : 0 ≤ b * (1 - y) := mul_nonneg hb.le (by linarith)
  have h3 : 0 ≤ c * (1 - z) := mul_nonneg hc.le (by linarith)
  have hsum : a * (1 - x) + b * (1 - y) + c * (1 - z) = 0 := by nlinarith
  have e1 : a * (1 - x) = 0 := by linarith
  have e2 : b * (1 - y) = 0 := by linarith
  have e3 : c * (1 - z) = 0 := by linarith
  rcases mul_eq_zero.1 e1 with h | h <;> rcases mul_eq_zero.1 e2 with h' | h' <;>
    rcases mul_eq_zero.1 e3 with h'' | h'' <;>
    first
    | (exfalso; linarith)
    | exact ⟨by linarith, by linarith, by linarith⟩

/-- TI-03 (A-09): two uncoupled oscillators with equal angular rate and arbitrary
constant offsets have discrete PLV exactly 1 on every nonempty sample set.
Full locking therefore carries no information about reciprocal coupling. -/
theorem uncoupled_full_lock {n : ℕ} (hn : 0 < n) (ω a b : ℝ) (t : Fin n → ℝ) :
    plvDisc (fun k => (ω * t k + a) - (ω * t k + b)) = 1 := by
  unfold plvDisc
  have hk : ∀ k, (ω * t k + a) - (ω * t k + b) = a - b := fun k => by ring
  simp only [hk, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  rw [← mul_assoc, one_div, inv_mul_cancel₀ hn', one_mul, Complex.norm_exp_ofReal_mul_I]

/-- TI-08 (A-10): a common constant phase offset leaves the discrete PLV
unchanged. A constant inter-sensor delay at a common frequency is such an
offset, so PLV and S are blind to it while lag and relative phase are not. -/
theorem plvDisc_offset_invariant {n : ℕ} (δ : Fin n → ℝ) (c : ℝ) :
    plvDisc (fun k => δ k + c) = plvDisc δ := by
  unfold plvDisc
  have hk : ∀ k, Complex.exp (((δ k + c : ℝ) : ℂ) * Complex.I)
      = Complex.exp ((δ k : ℂ) * Complex.I) * Complex.exp ((c : ℂ) * Complex.I) := by
    intro k; rw [← Complex.exp_add]; push_cast; ring_nf
  simp only [hk, ← Finset.sum_mul, ← mul_assoc]
  rw [norm_mul _ (Complex.exp _), Complex.norm_exp_ofReal_mul_I, mul_one]

/-- TI-04 (A-11): a threshold below the PLV range makes the margin positive for
every admissible S; the margin is informative only for Scrit in (0, 1]. -/
theorem margin_vacuous_below_range (s c : ℝ) (hs : 0 ≤ s) (hc : c < 0) :
    0 < s - c := by linarith

/-- TI-05 (A-06): the existing `RLT.TI.margin_not_viability` statement is
equivalent to `True`; its witnesses are unconstrained reals connected to no
model, so it carries no information about S, Scrit or viability. -/
theorem margin_not_viability_is_trivial :
    (∃ s c amplitude : ℝ, s = 1 ∧ 0 < s - c ∧ ¬ amplitude ≤ 1) ↔ True :=
  ⟨fun _ => trivial, fun _ => ⟨1, 1 / 2, 2, by norm_num⟩⟩

/-- TI-05 (A-06) repair: a model-connected counterexample. Two sampled phase
sequences that are identical give S = 1 for any weights summing to 1;
with Scrit = 1/2 the margin is 1/2 while the separately specified state variable
(amplitude 2) lies outside the safe set {amplitude ≤ 1}. -/
theorem sync_margin_positive_outside_safe_set {n : ℕ} (hn : 0 < n)
    (θ : Fin n → ℝ) (wHM wHE wME : ℝ) (hw : wHM + wHE + wME = 1) :
    let p := plvDisc (fun k => θ k - θ k)
    let S := wHM * p + wHE * p + wME * p
    let amplitude : ℝ := 2
    0 < S - 1 / 2 ∧ ¬ amplitude ≤ 1 := by
  intro p S amplitude
  have hp : p = 1 := by
    have := uncoupled_full_lock hn 0 0 0 (fun k => θ k)
    simpa [p, plvDisc] using this
  have hS : S = 1 := by
    simp only [S, hp, mul_one]; linarith
  refine ⟨by rw [hS]; norm_num, by norm_num [amplitude]⟩

/-- TI-07 (A-12): divergence need not grow. With Xp = 0 and Xd(t) = exp(-t),
‖Xp - Xd‖ is strictly smaller at t = 1 than at t = 0. -/
theorem divergence_decreases :
    |(0 : ℝ) - Real.exp (-1)| < |(0 : ℝ) - Real.exp (-0)| := by
  rw [zero_sub, zero_sub, abs_neg, abs_neg, abs_of_pos (Real.exp_pos _),
    abs_of_pos (Real.exp_pos _), neg_zero, Real.exp_zero]
  exact Real.exp_lt_one_iff.2 (by norm_num)

/-- TI-11 (A-13): an average of finitely many pair values in [0,1] lies in [0,1]. -/
theorem average_bounds {ι : Type*} (s : Finset ι) (hs : s.Nonempty) (f : ι → ℝ)
    (h0 : ∀ i ∈ s, 0 ≤ f i) (h1 : ∀ i ∈ s, f i ≤ 1) :
    0 ≤ (∑ i ∈ s, f i) / s.card ∧ (∑ i ∈ s, f i) / s.card ≤ 1 := by
  have hc : (0 : ℝ) < s.card := by exact_mod_cast hs.card_pos
  refine ⟨div_nonneg (Finset.sum_nonneg h0) hc.le, ?_⟩
  rw [div_le_one hc]
  calc ∑ i ∈ s, f i ≤ ∑ _i ∈ s, (1 : ℝ) := Finset.sum_le_sum h1
    _ = s.card := by simp

/-- TI-11 (A-13): the network normalizer 2 / (N(N−1)) evaluates to 0 in Lean
at N = 1 (division by zero is total), so a one-system network silently reports
S_net = 0 rather than "undefined". -/
theorem snet_single_system_is_zero (C : ℝ) :
    (2 : ℝ) / ((1 : ℝ) * (1 - 1)) * C = 0 := by simp

/-- TI-14 (A-08): the full two-condition error bound. With additive errors
|e₁|, |e₂| ≤ ε, exact known inputs u ≠ v and invariant h, b, the slope estimate
differs from b by at most 2ε / |v − u|. -/
theorem interference_error_bound (h b u v e1 e2 ε : ℝ) (hne : v - u ≠ 0)
    (he1 : |e1| ≤ ε) (he2 : |e2| ≤ ε) :
    |((h + b * v + e2) - (h + b * u + e1)) / (v - u) - b| ≤ 2 * ε / |v - u| := by
  have key : ((h + b * v + e2) - (h + b * u + e1)) / (v - u) - b = (e2 - e1) / (v - u) := by
    field_simp
    ring
  rw [key, abs_div]
  have hnum : |e2 - e1| ≤ 2 * ε := by
    calc |e2 - e1| ≤ |e2| + |e1| := abs_sub _ _
      _ ≤ 2 * ε := by linarith
  exact div_le_div_of_nonneg_right hnum (abs_nonneg _)

/-- TI-13 (A-14): passive additive measurement alone cannot separate sources.
Two decompositions (H, I) and (H + g, I − g) produce the same observation. -/
theorem passive_nonidentifiable (H I g : ℝ) : H + I = (H + g) + (I - g) := by ring

/-- §15 coherence (A-15): a magnitude-squared coherence estimated from a single
segment (no averaging across segments) equals 1 at every frequency bin with
nonzero spectra, whatever the two signals are. -/
theorem msc_single_segment_is_one (X Y : ℂ) (hX : X ≠ 0) (hY : Y ≠ 0) :
    ‖X * (starRingEnd ℂ) Y‖ ^ 2 / (‖X‖ ^ 2 * ‖Y‖ ^ 2) = 1 := by
  rw [norm_mul, Complex.norm_conj, mul_pow]
  have hx : ‖X‖ ^ 2 ≠ 0 := pow_ne_zero _ (norm_ne_zero_iff.2 hX)
  have hy : ‖Y‖ ^ 2 ≠ 0 := pow_ne_zero _ (norm_ne_zero_iff.2 hY)
  exact div_self (mul_ne_zero hx hy)

/-- TI-13 (A-14): if the device current is locked to the cardiac waveform,
I(t) = α·c(t), then cardiac gain β and device coupling k are not separately
identifiable from the magnetometer signal: (β, k) and (β + gα, k − g) give the
same observation for every g, at every time. -/
theorem heart_locked_current_nonidentifiable (β k α g Bamb : ℝ) (c : ℝ → ℝ) (t : ℝ) :
    β * c t + k * (α * c t) + Bamb = (β + g * α) * c t + (k - g) * (α * c t) + Bamb := by
  ring

#print axioms msc_single_segment_is_one
#print axioms heart_locked_current_nonidentifiable
#print axioms plvDisc_bounds
#print axioms plv_window_le_one
#print axioms plv_junk_zero
#print axioms zero_weight_masks
#print axioms full_sync_of_pos_weights
#print axioms uncoupled_full_lock
#print axioms plvDisc_offset_invariant
#print axioms margin_vacuous_below_range
#print axioms margin_not_viability_is_trivial
#print axioms sync_margin_positive_outside_safe_set
#print axioms divergence_decreases
#print axioms average_bounds
#print axioms snet_single_system_is_zero
#print axioms interference_error_bound
#print axioms passive_nonidentifiable

end RLT.TI.Audit
