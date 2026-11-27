import Mathlib

/-!
# RLT-TI-001b resolution theorems

Additions for audit resolution RLT-TI-001b. `lean/TI.lean`, `lean/Extensions.lean`
and `lean/Audit.lean` are unchanged. Every statement is a proposition about a
stated mathematical model; none establishes sensor behaviour, physical coupling,
attribution performance or physiological meaning.

Sections:
1. Definedness: option-valued PLV, window PLV, network average and lead time,
   where "undefined" is `none`, a value distinct from `some 0` (A-07, TI-10).
2. TI-16: 1:1 PLV under constant frequency mismatch as a function of window
   length; harmonic (p:q) locking (A-17).
3. TI-15 / A-14: sensor identity versus source identity; linear identifiability,
   rank deficiency, reference measurements and controlled excitation.
4. Natural-number mirrors of the four RLT certificates and their real-valued
   readings (certificate-to-claim correspondence).
-/

namespace RLT.TI.Resolution

open Complex Finset

/-! ## 1. Definedness -/

/-- Sampled phase-locking value; local copy of `RLT.TI.Audit.plvDisc`. -/
noncomputable def plv {n : ℕ} (δ : Fin n → ℝ) : ℝ :=
  ‖(1 / (n : ℂ)) * ∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖

/-- Option-valued sampled PLV: `none` for an empty window. -/
noncomputable def plvOpt (n : ℕ) (δ : Fin n → ℝ) : Option ℝ :=
  if n = 0 then none else some (plv δ)

theorem plvOpt_none_iff (n : ℕ) (δ : Fin n → ℝ) : plvOpt n δ = none ↔ n = 0 := by
  unfold plvOpt; split_ifs with h <;> simp [h]

theorem plvOpt_bounds {n : ℕ} (δ : Fin n → ℝ) {v : ℝ} (h : plvOpt n δ = some v) :
    0 ≤ v ∧ v ≤ 1 := by
  unfold plvOpt at h
  split_ifs at h with hn
  obtain rfl := Option.some.inj h
  have hn' : (0 : ℝ) < n := by exact_mod_cast Nat.pos_of_ne_zero hn
  refine ⟨norm_nonneg _, ?_⟩
  unfold plv
  rw [norm_mul]
  have hsum : ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖ ≤ n := by
    calc ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖
        ≤ ∑ k : Fin n, ‖Complex.exp ((δ k : ℂ) * Complex.I)‖ := norm_sum_le _ _
      _ = n := by simp [Complex.norm_exp_ofReal_mul_I]
  have hinv : ‖(1 / (n : ℂ))‖ = 1 / (n : ℝ) := by
    rw [norm_div, norm_one, Complex.norm_natCast]
  rw [hinv]
  calc 1 / (n : ℝ) * ‖∑ k, Complex.exp ((δ k : ℂ) * Complex.I)‖
      ≤ 1 / (n : ℝ) * n := by gcongr
    _ = 1 := by field_simp

/-- Option-valued window PLV: defined exactly when T > 0 and the phasor is
interval-integrable on the window. -/
noncomputable def plvWindowOpt (φ : ℝ → ℝ) (T t : ℝ) : Option ℝ := by
  classical
  exact if 0 < T ∧ IntervalIntegrable (fun τ => Complex.exp ((φ τ : ℂ) * Complex.I))
      MeasureTheory.volume (t - T) t
    then some ‖(1 / (T : ℂ)) * ∫ τ in (t - T)..t, Complex.exp ((φ τ : ℂ) * Complex.I)‖
    else none

theorem plvWindowOpt_none_iff (φ : ℝ → ℝ) (T t : ℝ) :
    plvWindowOpt φ T t = none ↔
      ¬ (0 < T ∧ IntervalIntegrable (fun τ => Complex.exp ((φ τ : ℂ) * Complex.I))
        MeasureTheory.volume (t - T) t) := by
  unfold plvWindowOpt; split_ifs with h <;> simp [h]

/-- A continuous phase on a positive window gives a defined window PLV. -/
theorem plvWindowOpt_isSome_of_continuous {φ : ℝ → ℝ} (hφ : Continuous φ) {T : ℝ}
    (hT : 0 < T) (t : ℝ) : (plvWindowOpt φ T t).isSome := by
  have hi : IntervalIntegrable (fun τ => Complex.exp ((φ τ : ℂ) * Complex.I))
      MeasureTheory.volume (t - T) t :=
    (Complex.continuous_exp.comp
      ((Complex.continuous_ofReal.comp hφ).mul continuous_const)).intervalIntegrable _ _
  unfold plvWindowOpt
  simp [hT, hi]

/-- Option-valued network synchronization: `none` for fewer than two systems. -/
noncomputable def snetOpt (N : ℕ) (C : ℕ → ℕ → ℝ) : Option ℝ :=
  if N < 2 then none
  else some ((2 : ℝ) / ((N : ℝ) * ((N : ℝ) - 1)) *
    ∑ p ∈ (Finset.range N ×ˢ Finset.range N).filter (fun p => p.1 < p.2), C p.1 p.2)

theorem snetOpt_none_iff (N : ℕ) (C : ℕ → ℕ → ℝ) : snetOpt N C = none ↔ N < 2 := by
  unfold snetOpt; split_ifs with h <;> simp [h]

/-- November lead time L = t_event − t_alert, `none` when either time is absent
(censored run, missed alert, or alert without event). -/
def leadTimeOpt (tEvent tAlert : Option ℝ) : Option ℝ :=
  match tEvent, tAlert with
  | some e, some a => some (e - a)
  | _, _ => none

theorem leadTimeOpt_none_iff (tEvent tAlert : Option ℝ) :
    leadTimeOpt tEvent tAlert = none ↔ tEvent = none ∨ tAlert = none := by
  cases tEvent <;> cases tAlert <;> simp [leadTimeOpt]

theorem leadTimeOpt_pos_iff (e a : ℝ) :
    (∃ L, leadTimeOpt (some e) (some a) = some L ∧ 0 < L) ↔ a < e := by
  simp [leadTimeOpt, sub_pos]

/-! ## 2. TI-16: constant frequency mismatch, window length, harmonic locking -/

/-- Exact sampled 1:1 PLV for a phase difference that advances by δ per sample,
over `n` samples, when the per-sample phasor differs from 1. -/
theorem plv_linear_mismatch {n : ℕ} (hn : 0 < n) (δ : ℝ)
    (hδ : Complex.exp ((δ : ℂ) * Complex.I) ≠ 1) :
    ‖(1 / (n : ℂ)) * ∑ k ∈ Finset.range n, Complex.exp ((((k : ℝ) * δ : ℝ) : ℂ) * Complex.I)‖
      = ‖Complex.exp ((δ : ℂ) * Complex.I) ^ n - 1‖
        / ((n : ℝ) * ‖Complex.exp ((δ : ℂ) * Complex.I) - 1‖) := by
  have hk : ∀ k : ℕ, Complex.exp ((((k : ℝ) * δ : ℝ) : ℂ) * Complex.I)
      = Complex.exp ((δ : ℂ) * Complex.I) ^ k := by
    intro k
    rw [← Complex.exp_nat_mul]
    congr 1
    push_cast
    ring
  simp only [hk]
  rw [geom_sum_eq hδ n, norm_mul, norm_div, norm_div, norm_one, Complex.norm_natCast]
  have hn' : (n : ℝ) ≠ 0 := by exact_mod_cast hn.ne'
  field_simp

/-- Window-length decay: under a fixed mismatch, the sampled 1:1 PLV is at most
2 / (n·|e^{iδ} − 1|), so it tends to 0 as the window grows. -/
theorem plv_linear_mismatch_le {n : ℕ} (hn : 0 < n) (δ : ℝ)
    (hδ : Complex.exp ((δ : ℂ) * Complex.I) ≠ 1) :
    ‖(1 / (n : ℂ)) * ∑ k ∈ Finset.range n, Complex.exp ((((k : ℝ) * δ : ℝ) : ℂ) * Complex.I)‖
      ≤ 2 / ((n : ℝ) * ‖Complex.exp ((δ : ℂ) * Complex.I) - 1‖) := by
  rw [plv_linear_mismatch hn δ hδ]
  have hden : 0 < (n : ℝ) * ‖Complex.exp ((δ : ℂ) * Complex.I) - 1‖ :=
    mul_pos (by exact_mod_cast hn) (norm_pos_iff.2 (sub_ne_zero.2 hδ))
  have hnum : ‖Complex.exp ((δ : ℂ) * Complex.I) ^ n - 1‖ ≤ 2 := by
    calc ‖Complex.exp ((δ : ℂ) * Complex.I) ^ n - 1‖
        ≤ ‖Complex.exp ((δ : ℂ) * Complex.I) ^ n‖ + ‖(1 : ℂ)‖ := norm_sub_le _ _
      _ = 2 := by rw [norm_pow, Complex.norm_exp_ofReal_mul_I]; norm_num
  exact div_le_div_of_nonneg_right hnum hden.le

/-- Whole beat cycles: when the window spans a whole number of mismatch cycles
(e^{iδ})ⁿ = 1, the sampled 1:1 PLV is exactly 0, however strongly the two
rhythms are related at another ratio. -/
theorem plv_linear_mismatch_whole_cycles {n : ℕ} (hn : 0 < n) (δ : ℝ)
    (hδ : Complex.exp ((δ : ℂ) * Complex.I) ≠ 1)
    (hcyc : Complex.exp ((δ : ℂ) * Complex.I) ^ n = 1) :
    ‖(1 / (n : ℂ)) * ∑ k ∈ Finset.range n, Complex.exp ((((k : ℝ) * δ : ℝ) : ℂ) * Complex.I)‖
      = 0 := by
  rw [plv_linear_mismatch hn δ hδ, hcyc, sub_self, norm_zero, zero_div]

/-- Harmonic (p:q) locking: rhythms with p·ω₁ = q·ω₂ have generalized phase
difference p·φ₁ − q·φ₂ constant, so the p:q PLV equals 1 on every nonempty sample
set — even when, by `plv_linear_mismatch_whole_cycles`, their 1:1 PLV is 0. -/
theorem harmonic_lock {N : ℕ} (hN : 0 < N) (p q ω₁ ω₂ a b : ℝ) (h : p * ω₁ = q * ω₂)
    (t : Fin N → ℝ) :
    plv (fun k => p * (ω₁ * t k + a) - q * (ω₂ * t k + b)) = 1 := by
  unfold plv
  have hk : ∀ k, p * (ω₁ * t k + a) - q * (ω₂ * t k + b) = p * a - q * b := by
    intro k; linear_combination (t k) * h
  simp only [hk, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul]
  have hN' : (N : ℂ) ≠ 0 := by exact_mod_cast hN.ne'
  rw [← mul_assoc, one_div, inv_mul_cancel₀ hN', one_mul, Complex.norm_exp_ofReal_mul_I]

/-! ## 3. TI-15 and A-14: source identity, sensor identity, identifiability -/

/-- TI-15, mixed-source channel. A channel registered to the environment node
whose content is the cardiac source plus an ambient source with weight w.
With w = 0 its phasor-normalized PLV against the cardiac channel is 1 for every
ambient phase sequence: sensor identity (node role) does not fix source identity. -/
theorem mixed_channel_self_lock {n : ℕ} (hn : 0 < n) (θH θA : Fin n → ℝ) (w : ℝ)
    (hw : w = 0) :
    let z : Fin n → ℂ := fun k =>
      Complex.exp ((θH k : ℂ) * Complex.I) + w * Complex.exp ((θA k : ℂ) * Complex.I)
    ‖(1 / (n : ℂ)) * ∑ k, (z k / ‖z k‖) *
        (starRingEnd ℂ) (Complex.exp ((θH k : ℂ) * Complex.I))‖ = 1 := by
  intro z
  have hz : ∀ k, z k / ‖z k‖ * (starRingEnd ℂ) (Complex.exp ((θH k : ℂ) * Complex.I)) = 1 := by
    intro k
    simp only [z, hw, Complex.ofReal_zero, zero_mul, add_zero, Complex.norm_exp_ofReal_mul_I,
      Complex.ofReal_one, div_one]
    rw [Complex.mul_conj, Complex.normSq_eq_norm_sq, Complex.norm_exp_ofReal_mul_I]
    norm_num
  simp only [hz, Finset.sum_const, Finset.card_univ, Fintype.card_fin, nsmul_eq_mul, mul_one]
  have hn' : (n : ℂ) ≠ 0 := by exact_mod_cast hn.ne'
  rw [one_div, inv_mul_cancel₀ hn', norm_one]

section Linear

variable {R V W U : Type*} [CommRing R] [AddCommGroup V] [Module R V]
  [AddCommGroup W] [Module R W] [AddCommGroup U] [Module R U]

/-- A-14: attribution through a linear observation model `A` (sources ↦ sensor
readings) is identifiable exactly when `A` has trivial kernel. -/
theorem attribution_identifiable_iff (A : V →ₗ[R] W) :
    (∀ s s' : V, A s = A s' → s = s') ↔ LinearMap.ker A = ⊥ := by
  rw [LinearMap.ker_eq_bot]
  rfl

/-- A-14, rank deficiency: any nonzero kernel direction gives two distinct source
configurations with identical observations. -/
theorem rank_deficient_nonidentifiable (A : V →ₗ[R] W) {g : V}
    (hg : g ∈ LinearMap.ker A) (hg0 : g ≠ 0) (s : V) :
    A s = A (s + g) ∧ s ≠ s + g := by
  refine ⟨by rw [map_add, LinearMap.mem_ker.1 hg, add_zero], fun h => hg0 ?_⟩
  simpa using congrArg (· - s) h.symm

/-- A-14, additional reference measurements: stacking a reference model `B` with
`A` makes attribution identifiable exactly when no nonzero source configuration
is invisible to both. -/
theorem reference_resolves_iff (A : V →ₗ[R] W) (B : V →ₗ[R] U) :
    Function.Injective (A.prod B) ↔ LinearMap.ker A ⊓ LinearMap.ker B = ⊥ := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_prod]

/-- A-14: a reference that sees a source direction missed by `A` removes that
ambiguity: if `g ∈ ker A` but `B g ≠ 0`, the stacked observations differ. -/
theorem reference_separates (A : V →ₗ[R] W) (B : V →ₗ[R] U) {g : V}
    (hB : B g ≠ 0) (s : V) : A.prod B s ≠ A.prod B (s + g) := by
  intro h
  have := congrArg Prod.snd h
  simp only [LinearMap.prod_apply, map_add] at this
  exact hB (by simpa using congrArg (· - B s) this.symm)

end Linear

/-- A-14, controlled excitation (scalar model y = β·c + k·I + b with cardiac
reference c, device current I and ambient b). Three samples with
(c, I) = (0, 0), (0, 1), (1, 0) determine (β, k, b) uniquely. Whether such samples
exist physically — a cardiac reference value held at 0 while the current is
switched, and invariant β, k, b across samples — is an experimental assumption. -/
theorem excitation_design_identifies (β k b β' k' b' : ℝ)
    (h1 : β * 0 + k * 0 + b = β' * 0 + k' * 0 + b')
    (h2 : β * 0 + k * 1 + b = β' * 0 + k' * 1 + b')
    (h3 : β * 1 + k * 0 + b = β' * 1 + k' * 0 + b') :
    β = β' ∧ k = k' ∧ b = b' :=
  ⟨by linarith, by linarith, by linarith⟩

/-- A-14: decorrelated excitation over any two samples with equal cardiac value
and distinct currents identifies the device coupling k, given invariant β and b. -/
theorem excitation_two_currents_identify_k (β k b k' c I₁ I₂ : ℝ) (hI : I₁ ≠ I₂)
    (h1 : β * c + k * I₁ + b = β * c + k' * I₁ + b)
    (h2 : β * c + k * I₂ + b = β * c + k' * I₂ + b) : k = k' := by
  have e : (k - k') * (I₁ - I₂) = 0 := by linarith
  rcases mul_eq_zero.1 e with h | h
  · linarith
  · exact absurd (sub_eq_zero.1 h) hI

/-! ## 4. Mirrors of the RLT certificates -/

/-- Mirror of RLT certificate `TI001a.TI02.zero_weight_masking` (goal
`1 × 1 + 1 × 1 + 0 × 0 = 2`). -/
theorem cert_TI02_nat : (1 * 1 + 1 * 1 + 0 * 0 : ℕ) = 2 := by norm_num

/-- Real reading of `cert_TI02_nat`: dividing by the scale 2 gives
S = (1/2)·1 + (1/2)·1 + 0·0 = 1 with one pair value 0. -/
theorem cert_TI02_real :
    ((1 * 1 + 1 * 1 + 0 * 0 : ℕ) : ℝ) / 2 = (1 / 2) * 1 + (1 / 2) * 1 + 0 * 0 ∧
      (1 / 2 : ℝ) * 1 + (1 / 2) * 1 + 0 * 0 = 1 := by norm_num

/-- Mirror of RLT certificate `TI001a.TI09.centroid_not_peak`. -/
theorem cert_TI09_nat :
    (1 * 10 + 1 * 30 : ℕ) = 20 * (1 + 1) ∧ (20 : ℕ) ≠ 10 ∧ (20 : ℕ) ≠ 30 := by norm_num

/-- Real reading of `cert_TI09_nat`: the centroid of unit masses at 10 and 30 is
20, a frequency carrying no mass. -/
theorem cert_TI09_real :
    ((1 : ℝ) * 10 + 1 * 30) / (1 + 1) = 20 ∧ (20 : ℝ) ≠ 10 ∧ (20 : ℝ) ≠ 30 := by norm_num

/-- Mirror of RLT certificate `TI001a.TI12.ordering_instance`. -/
theorem cert_TI12_nat : (3 : ℕ) < 5 ∧ (3 : ℕ) < 7 := by norm_num

/-- Real reading of `cert_TI12_nat` (April definition, t_S = 3, t_base = 5,
t_fail = 7): L = min(7, 5) − 3 = 2 > 0. -/
theorem cert_TI12_real : (0 : ℝ) < min 7 5 - 3 := by norm_num

/-- Mirror of RLT certificate `TI001a.TI13.intercept_cancels`. -/
theorem cert_TI13_nat : ∀ h : ℕ, h + 2 * 4 = (h + 2 * 1) + 2 * 3 := by intro h; ring

/-- Real reading of `cert_TI13_nat`: for every intercept h, the two-condition
slope estimate with b = 2, u = 1, v = 4 returns b. -/
theorem cert_TI13_real : ∀ h : ℝ, ((h + 2 * 4) - (h + 2 * 1)) / (4 - 1) = 2 := by
  intro h; norm_num

end RLT.TI.Resolution
