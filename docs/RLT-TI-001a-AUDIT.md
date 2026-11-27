# RLT-TI-001a — Independent Adversarial Audit

Revision 1.0 — 2026-11-27. Branch `rlt-ti-001a`, unmerged. Independent research by RLT-FRO under the Develop It Yourself (DIY) methodology; a proposed collaboration, rather than an established partnership.

The True Intelligence (TI) architecture is the work of **Carina Nicolosi, Harmonic Field Technologies LLC**. This audit keeps five evidence classes apart throughout: (1) the author's leading specifications, (2) our mathematical extensions, (3) relationships proved in Lean or checked by the RLT kernel, (4) finite computational evidence, and (5) physical validation, of which there is none. A proof below establishes a proposition about a stated mathematical model; physical correspondence remains an open obligation in every row.

---

## 1. Identities

### 1.1 Repositories

| Repository | Revision inspected (full SHA) | Role |
|---|---|---|
| `thinkthoughts/rlt-ti` baseline | `9e85dc57e663f2d4c5c7d5bc6552471c5dae4967` | previously verified mathematical baseline |
| `thinkthoughts/rlt-ti` main | `936c83b099c745762323edcf16f60ed9be75e0cc` | audit base (main had advanced one commit past the observed `d06a6aa`) |
| `thinkthoughts/rlt` main | `0ecc148e80b8f3f5086d25fabc297ffc228346f4` | external checker; read and built, left unchanged |
| `thinkthoughts/rlt-diy` main | `c35127a7e173cbecd6490c8bba80800881e4a6b2` | methodology; read, left unchanged |
| Mathlib | `d13f23b723b8a846827a245b89c10fc7d3f11612` (from `lake-manifest.json`) | Lean library |

### 1.2 Changes on main since the baseline `9e85dc5`

| Commit | Author date | Content | Audit relevance |
|---|---|---|---|
| `4677d3ed956d8a39d42d47b2c687a28a323e847f` | 2026-11-27 01:01 −07:00 | 16 website files under `trueintelligence-now/` (+96 lines: feed theme, styles, one line per page) | website only; mathematics, scripts and register unchanged |
| `d06a6aa3d86083e09dfb2cd2645d14968425f616` | 2026-11-27 01:02 −07:00 | `trueintelligence-now/styles/site.css` reading-point colours | website only |
| `936c83b099c745762323edcf16f60ed9be75e0cc` | 2026-11-27 01:28 −07:00 | adds `1795609168026.pdf` and `ssrn-6636339.pdf` at the repository root | **finding A-01** |

`git diff 9e85dc5 936c83b` touches no file under `lean/`, `scripts/`, `claims/`, `tests/`, `docs/`, `check.py`, `lakefile.toml`, `lake-manifest.json` or `lean-toolchain`. The mathematical baseline is therefore byte-identical at the audit base.

### 1.3 Leading specifications

| | SSRN preprint (April) | November document |
|---|---|---|
| Title | *True Intelligence (TI): A Cross-Domain Synchronization Observability Architecture for Human–Machine–Environment Systems* (subtitle: Application to Cardiovascular Monitoring in Embodied Cyber-Physical Systems) | *Why True Intelligence — The purpose behind the architecture, and why the foundation comes first* |
| Author | Carina Nicolosi, Founder, Harmonic Field Technologies LLC | Carina Nicolosi, Founder & CEO, Harmonic Field Technologies LLC |
| Locator | DOI 10.2139/ssrn.6636339; https://ssrn.com/abstract=6636339 | dated Nov 25, 2026; shared with the author's post; no DOI |
| SHA-256 | `b9f90aab71344fe6f4f5054cfd80d558ab7e0c3df4bf73faf34fd814f27dd609` | `9d6978c95329a32243e09f78f8df8de14c26c34807301bf339c5c4e9dedf38d0` |
| Bytes / pages | 193,617 / 13 | 1,302,115 / 6 |
| PDF metadata | Producer iOS 26.3.1 Quartz PDFContext; created 2026-04-23 11:52:16 MDT; SSRN "not peer reviewed" stamp on every page | Title/Author/Subject set; Producer ReportLab; created 2026-11-25 05:00:34 MST |
| Page locators | PDF page = printed page + 1 | PDF page = printed page + 1 (PDF 1 = title page; PDF 6 = printed 5, References) |
| Registration | `sources/manifest.json` (existing; digest and size reproduced) | **new**: `sources/why-true-intelligence.json`, appended to `sources/SHA256SUMS` |

Both supplied files were read directly (text extraction with `pdftotext -layout`, metadata with `pdfinfo`, page footers checked page by page). The bytes committed at the root of main in `936c83b` are identical to the supplied files (same SHA-256). The November document names three companion documents — *True Intelligence: What It Is*, *True Intelligence: The Measurement Foundation*, and *Can a wearable recognize the source of a magnetic signal?* — which were not supplied; they are listed in the November manifest as named but unregistered.

Locator convention in this report: **A** = SSRN preprint, **N** = November document, followed by section and printed page, e.g. A §6 p.4, N p.2.

### 1.4 Version comparison: refinements, differences and open definitions

Both versions are preserved; the table records each difference as stated, without reconciling them.

| Topic | April (A) | November (N) | Status for formalization |
|---|---|---|---|
| S(t) | Defined: weighted sum of three pairwise PLVs, weights summing to 1, stated range [0,1] (A §6 p.4) | "The exact formula for S(t) and its threshold are not yet defined; they are research questions" (N p.3) | November refinement: the April formula becomes one **candidate**; TI-02 remains a property of that candidate |
| Meaning of synchronization | M_s > 0 read as "system stable, within viability region" (A §8 p.5) | Greater synchronization "is not necessarily healthier or safer"; meaning validated per task (N p.3) | November supports the TI-05 finding |
| Lead time | L = min(t_fail, t_base) − t_S, with a conventional-threshold comparator (A §16 p.10) | L = t_event − t_alert, event independently defined; comparator stated in prose (N pp.3–4) | Two distinct definitions; both registered under TI-12 |
| Threshold | S_crit empirically determined per application (A §8 p.5) | S_crit defined in advance; outcome independent of the measurements; reproducible with acceptable false alarms (N p.3) | November adds preregistration and false-alarm requirements |
| Environment node | Includes "externally measurable biomagnetic fields generated by cardiac activity" (A §12 p.7) | Local magnetic field; the heart's field belongs to the human source and one magnetometer records the sum (N pp.1, 4) | **Node reassignment** — finding A-16 |
| Machine node | Sensing and computation: sampling clocks, latency, algorithm timing (A §12 p.7) | The wearable's own dynamics, including current and operating state (N p.1) | Different observables |
| Coupling | Reciprocally coupled triad stated as a principle (A §3 pp.2–3) | "Conceptual relationships, not a demonstrated coupling model" (N p.1) | November supports TI-03 |
| Timing | Sub-millisecond precision required (A §14 p.7) | Per-sensor delay and drift correction; outputs carry uncertainty (N pp.2–3) | Engineering refinement → RLT-TI-002a |
| Measurement record | Not specified | Eleven-field package and six-step frame algorithm (N p.2) | New engineering specification → RLT-TI-002a |
| First gate | Not stated | Magnetic source attribution; work stops if attribution fails (N p.4) | Prioritizes TI-13/TI-14 |
| Energy scaling | E_corr ∝ 1/M_s, stated as hypothesis (A §9 pp.5–6) | Not mentioned | TI-06 stays a registered April hypothesis |
| Network | S_net over N systems (A §15 p.9) | "comparison across consenting wearers" (N p.2), unspecified | TI-11 stays an April definition |
| Relation to AI | TI measures something "not accessible to any model operating on measured representations alone" (A §11 p.6) | TI is not a trained AI model; AI methods could be integrated later (N p.3) | Finding A-27 |

**Open definitions in the November document**: the S(t) formula; S_crit; the independently defined event; frame step; rolling-window length and step; the carried-forward policy; attribution confidence semantics; per-sensor delay and drift models and how they are obtained; uncertainty representation; the encoding of vector magnetometer readings within a scalar `measured value` field; the clock domain of the GPS fix timestamp; the content of "comparison across consenting wearers".

---

## 2. Reproduction

Environment: Linux x86_64; Lean `4.34.1` (commit `5045d0056413266e57c625dcd7c365b10e377c52`) installed by elan from `lean-toolchain`; Lake `5.0.0-src+5045d00`; Mathlib cache fetched with `lake exe cache get` (8,908 files from `cache.mathlib.org`); Python `3.13.18`; rustc `1.97.0` (pinned by `rlt/rust-toolchain.toml`).

### 2.1 Baseline, exactly as documented

```sh
lake exe cache get
bash scripts/verify-lean.sh                      # exit 0
python3 check.py --source <supplied SSRN PDF>    # exit 0
python3 -m unittest discover -s tests -v         # exit 0
```

| Reported baseline | Reproduced | Notes |
|---|---|---|
| 10 Lean theorems | **10** — 8 in `lean/TI.lean`, 2 in `lean/Extensions.lean`; `lake build TI` succeeded (8,925 jobs) | `Axiom policy passed for 10 theorems`; every theorem depends on exactly `propext, Classical.choice, Quot.sound`; no `sorry`, `admit` or extra axiom |
| 8 finite checks | **8** obligations exercised (TI-02, 03, 04, 05, 09, 12, 13, 14) | `PASS: finite exact checks …`; `PASS: source SHA-256 and size` |
| 5 Python tests | **5**, all OK | |
| Lean 4.34.1, pinned Mathlib | confirmed | toolchain and Mathlib revision pinned; transitive dependency revisions pinned by `lake-manifest.json` |

The counts reproduce. What the counts mean is examined in §3–§4.

### 2.2 Audit run

```sh
bash scripts/verify-audit.sh <path to rlt checkout at 0ecc148>
```

Recorded output: `evidence/RLT-TI-001a-verify.txt` (exit 0). The script runs the unchanged `scripts/verify-lean.sh` first, then:

| Step | Result |
|---|---|
| `lake env lean -DwarningAsError=true lean/Audit.lean` + `scripts/check_audit_axioms.py` | `Audit axiom policy passed for 17 theorems` (standard three axioms only) |
| `scripts/pin_statements.py --check` | `Statement pins passed for 27 theorems` (10 baseline + 17 audit) |
| `python3 check.py`, unittest | PASS, 5 tests OK |
| unittest under `python3 -O` | correctly **fails** (`PASS: tests refuse to pass under python -O`) |
| `scripts/check_sources.py` | both sources PASS (size and SHA-256) with local copies in `sources/`; warns that two PDFs are tracked in Git |
| `rlt check` on four certificates | ACCEPT ×4 under `ROBINSON-Q` |

### 2.3 Adversarial probes of the infrastructure

| Probe | Result |
|---|---|
| P1 — a registered name proved with `sorry` | `-DwarningAsError=true` fails the build (`declaration uses 'sorry'`); without it, the axiom checker fails closed on the missing reports. **Robust.** |
| P2 — all ten registered names restated as `theorem … : True := trivial` | Lean exit 0; `check_axioms.py`: **"Axiom policy passed for 10 theorems"** → finding A-02 |
| P2′ — `margin_positive` restated as `0 < s-c ∨ True` inside `lean/TI.lean` | unchanged `scripts/verify-lean.sh`: exit 0; new `pin_statements.py --check`: exit 1, `CHANGED RLT.TI.margin_positive` with both types printed. File restored byte-for-byte afterwards |
| P3 — `python3 -O -m unittest`, and `check.checks()` under `-O` with `plv_squared` replaced by a constant | both returned success → finding A-03 (now fails closed) |
| P4 — RLT certificate with one tampered step (`2 × 4` → `2 × 5`) | `REJECT at step s2`, exit 1. **Robust.** |
| P5 — false RLT goal (`… = 21 × (1 + 1)`) | `NOT_FOUND_WITHIN_BOUNDS`; no certificate issued |

---

## 3. Fourteen-obligation coverage matrix

Legend — **Lean (base)**: baseline theorem; **Lean (audit)**: theorem added in `lean/Audit.lean`; **Finite**: `check.py`; **RLT**: kernel certificate in `rlt/certificates/`. "Physical" is *not established* for every row.

| ID | Original claim (locator) | Precise proposition actually checked | Lean (base) | Lean (audit) | Finite | RLT | Added assumptions / remaining gap |
|---|---|---|---|---|---|---|---|
| TI-01 PLV bounds | 0 ≤ PLV ≤ 1 over window T (A §6 p.4) | Audit: sampled PLV of n > 0 phases in [0,1]; continuous window: ‖(1/T)∫ e^{iφ}‖ ≤ 1 for every φ, T > 0 | — | `plvDisc_bounds`, `plv_window_le_one` | — | outside language | Continuous bound holds without measurability because Lean assigns 0 to non-integrable integrals (A-07). Phase extraction (Hilbert, amplitude ≠ 0) is unformalized |
| TI-02 Convex aggregation | Weights sum to 1 ⇒ 0 ≤ S ≤ 1 (A §6 p.4) | Base: with **added** nonnegativity of weights and pair values in [0,1], S ∈ [0,1]; signed weights (2,−1,0) give S = 2. Audit: zero weight masks an unlocked pair; strictly positive weights ⇒ (S = 1 ⇔ all pairs = 1) | `convex_bound`, `signed_weight_counterexample` | `zero_weight_masks`, `full_sync_of_pos_weights` | grid in quarters | `TI02.zero_weight_masking` (closed instance, scaled by 2) | Nonnegativity is an added premise (source states only the sum). Counterexample is arithmetic; realizability with actual PLV values is shown only by the finite quarter-turn check. November leaves S(t) undefined |
| TI-03 Sync vs reciprocal coupling | Triad is reciprocally coupled (A §3 pp.2–3) | Base: (wt+a)−(wt+b) = a−b (ring identity; PLV absent). Audit: two **uncoupled** oscillators with equal rate have sampled PLV exactly 1 | `constant_phase_difference` | `uncoupled_full_lock` | quarter-turn grid | outside language | Proves synchronization ⇏ coupling. Causal or reciprocal coupling remains an experimental question (November agrees) |
| TI-04 Threshold margin | M_s = S − S_crit; sign readings (A §8 p.5) | M_s > 0 ⇔ S > S_crit; audit: S_crit < 0 makes M_s > 0 for every admissible S | `margin_positive` | `margin_vacuous_below_range` | grid | outside language (no subtraction/order on ℝ) | Pure algebra; informative only for S_crit ∈ (0,1]. Stability reading is the TI-05 question |
| TI-05 Viability correspondence | M_s > 0 ⇒ within viability region (A §8 p.5) | Base statement `∃ s c amplitude, s = 1 ∧ 0 < s−c ∧ ¬amplitude ≤ 1` is **equivalent to True** (A-06). Audit: model-connected counterexample — identical phase sequences give S = 1, M_s = 1/2, while a separately specified state (amplitude 2) lies outside {amplitude ≤ 1} | `margin_not_viability` (vacuous) | `margin_not_viability_is_trivial`, `sync_margin_positive_outside_safe_set` | literal arithmetic | outside language | Counterexample is to the inference from margin to viability in general; it is our model, not cardiovascular evidence. Viability must be defined independently (November agrees) |
| TI-06 Energy scaling | E_corr ∝ 1/M_s near boundary — hypothesis (A §9 pp.5–6) | Nothing proved; correctly registered as hypothesis | — | — | — | outside language | Formula is defined only for M_s > 0; it yields negative or undefined energy for M_s ≤ 0 (A-19). Units, constant and burden measure unspecified |
| TI-07 Twin divergence | Δ(t) grows monotonically in practice (A §10 p.6) | Audit: X_p = 0, X_d = e^{−t} gives Δ(1) < Δ(0) | — | `divergence_decreases` | — | outside language | Refutes monotonicity as a consequence of the definition; the empirical tendency remains untested |
| TI-08 Clock precision | Sub-ms timestamps preserve phase integrity (A §14 p.7) | Base: timing offsets d₁, d₂ at common rate w shift relative phase by w(d₁−d₂) (identity). Audit: a common constant offset leaves PLV unchanged | `relative_phase_error` | `plvDisc_offset_invariant` | — | outside language | PLV and S are blind to constant inter-sensor delay, while lag and relative phase are corrupted by it (A-10). Jitter, drift, aliasing and filter delay bounds are open |
| TI-09 Spectral centroid | f_c is "the frequency at which cross-domain phase relationships are maximally stable" (A §15 p.8) | Equal masses at 10 and 30 give centroid 20, where mass is zero | `centroid_not_peak` (numerals) | — | yes | `TI09.centroid_not_peak` (closed instance incl. 20 ≠ 10, 20 ≠ 30) | Discrete example only. Mean PSD across V, A and T is dimensionally inconsistent without normalization (A-18) |
| TI-10 Definedness | T > 0, amplitudes, denominators, Δt_phase ≠ 0 (A §§6, 15) | Audit: shows the hazard — non-integrable phasor yields 0 in Lean; N = 1 normalizer yields 0 | — | `plv_junk_zero`, `snet_single_system_is_zero` | — | outside language | Definedness must be an explicit predicate or option type; bounds theorems in Lean cannot discharge it (A-07) |
| TI-11 Network sync | S_net = 2/(N(N−1)) Σ C_ab (A §15 p.9) | Audit: average of finitely many values in [0,1] lies in [0,1] | — | `average_bounds` | — | outside language | Correspondence of 2/(N(N−1)) with 1/#pairs is stated, not proved. Phase "derived from its dominant coherent mode f_c" is undefined (f_c is a centroid) |
| TI-12 Lead time | L > 0 supports, L ≤ 0 falsifies (A §16 p.10); L = t_event − t_alert (N p.3) | For finite real crossing times, L > 0 ⇔ t_S precedes both | `lead_time_positive` | — | grid | `TI12.ordering_instance` (3 < 5 ∧ 3 < 7, instance) | Missing crossings, censoring, false alarms, repeated trials and post-hoc threshold choice are unformalized (A-20). November definition is unformalized |
| TI-13 Controlled interference | Independent extension (later LinkedIn proposal); attribution gate (N p.4) | Two known distinct inputs with invariant H, β identify β; audit: passive sum alone is non-identifiable; heart-locked current is non-identifiable | `interference_unique` | `passive_nonidentifiable`, `heart_locked_current_nonidentifiable` | grid | `TI13.intercept_cancels` (∀h, scaled instance b=2, u=1, v=4) | Invariance of H and β across conditions is an experimental assumption. Vector field, geometry and motion dependence of the coupling are open (A-14) |
| TI-14 Error sensitivity | Independent extension | Base: scaled identity (error)·(v−u) = e₂−e₁. Audit: **full bound** \|β̂ − β\| ≤ 2ε/\|v−u\| | `interference_error_scaled` | `interference_error_bound` | grid, ε = 1 | outside language | Exact inputs and invariant H, β assumed; input-current uncertainty, drift between conditions and confounding are open |

Summary: 13 of 14 obligations now carry at least one related Lean theorem (TI-06 is a hypothesis with nothing to prove until it is specified); for TI-10 the theorems exhibit the definedness hazard and leave the obligation itself open. Of the 27 pinned Lean statements, 10 are closed numeral facts or algebraic identities whose value lies in serving as counterexamples or invariants, rather than as theorems about PLV, S or viability: `signed_weight_counterexample`, `constant_phase_difference`, `margin_not_viability`, `centroid_not_peak`, `relative_phase_error`, `interference_error_scaled`, `zero_weight_masks`, `snet_single_system_is_zero`, `passive_nonidentifiable`, `heart_locked_current_nonidentifiable`.

---

## 4. Findings, ranked by severity

Severity scale: **High** — could produce a false scientific or verification conclusion, or a rights problem; **Medium** — weakens traceability or leaves a stated claim unsupported; **Low** — hygiene. "Repaired" means repaired on this branch without changing any baseline theorem or acceptance criterion.

### High

**A-01 — Original PDFs tracked on main.** Commit `936c83b` adds both original PDFs at the repository root of main. `sources/manifest.json` states "Permission not established; PDF excluded from Git", and `.gitignore` covers only `sources/ssrn-6636339.pdf`, so the root copies are tracked. The audit session cloned the repository without credentials, so the files are readable to anyone with the repository URL. *Branch action*: `.gitignore` now excludes `sources/*.pdf`, and `scripts/check_sources.py` warns on every tracked PDF. The two root files are left in place on this branch because removing them from main, and deciding whether to rewrite history, are owner decisions. *Recommended*: remove both from main, then confirm redistribution terms with SSRN and with the author. *Status*: open (owner).

**A-02 — The axiom checker binds names, leaving statements free.** `scripts/check_axioms.py` passed ten theorems whose statements were all `True` (probe P2), and the unchanged `verify-lean.sh` passed a weakened `margin_positive` (P2′). Statement-to-source correspondence is therefore enforced by review alone. *Repaired (additive)*: `scripts/pin_statements.py` elaborates each source with `#check @Name` appended to a temporary copy and compares every type with `evidence/lean-statements.json` (27 pins). The P2′ substitution is rejected. *Remaining*: a pin fixes the statement in force, and a reviewer still decides whether that statement is the right transcription (§3, column 3).

**A-14 — Attribution identifiability needs explicit excitation conditions.** TI-13 identifies the device coupling from two known, distinct current levels with invariant heart and ambient contributions. Two natural wearable situations violate those conditions: (i) passive recording alone, where (H, I) and (H + g, I − g) give the same observation (`passive_nonidentifiable`); and (ii) device current locked to the cardiac waveform — for example, processing or transmission triggered per beat — where cardiac gain β and coupling k are confounded for every g (`heart_locked_current_nonidentifiable`). The November gate (N p.4) depends on this. *Required*: current schedules decorrelated from the cardiac cycle and from ambient changes; a vector (three-axis) coupling model; geometry and motion dependence of k; and the "unresolved" outcome as a first-class result. *Status*: open; prerequisite for RLT-TI-004.

**A-16 — In April, the Environment node contains the heart's field.** A §12 (p.7) places "externally measurable biomagnetic fields generated by cardiac activity" in the Environment domain, while ECG and HRV are Human. PLV_HE then compares the cardiac rhythm with its own magnetic manifestation, which locks by physiology rather than by human–environment coordination. The November document reassigns the heart's field to the human source and makes attribution the gate (N pp.1, 4), which resolves this, but no registered obligation records it. *Recommended*: add obligation TI-15 "node assignment and attribution precede pairwise synchronization", sourced to both versions. *Status*: open (register change for owner review).

**A-17 — One-to-one PLV across very different natural frequencies.** The pairwise PLV in A §6 uses the 1:1 phase difference φ_i − φ_j. For a linear phase difference Δω·t over a window T, |(1/T)∫ e^{iΔωτ} dτ| = |sin(ΔωT/2)/(ΔωT/2)|, which tends to 0 as T grows. Typical TI rhythms differ by orders of magnitude (cardiac ≈ 1 Hz; mains 50/60 Hz; device clocks in kHz–MHz), so the 1:1 PLV between them is near 0 by construction for any window of a few cycles, and S(t) would then measure frequency mismatch. The finite check `plv_squared((0,0,0,0),(0,1,2,3)) = 0` is a discrete instance. *Required*: per-pair specification of the band and the locking ratio n:m, or of the specific events whose timing is compared (e.g. cue → response intervals in N p.1). *Status*: open; the November statement that S(t) is undefined is consistent with this.

### Medium

**A-03 — Finite checks pass with assertions disabled.** Every check in `check.py` is an `assert`; under `python3 -O` both the unit tests and `checks()` reported success with `plv_squared` replaced by a constant (P3). The `__debug__` guard covered only the command-line entry point. *Repaired*: `checks()` raises when assertions are disabled; `verify-audit.sh` asserts that `python3 -O -m unittest` fails.

**A-04 — TI-01 was unformalized in the baseline.** *Repaired (additive)*: `plvDisc_bounds` (sampled) and `plv_window_le_one` (continuous). Phase extraction remains outside scope.

**A-05 — Zero weights hide unsynchronized pairs.** Weights (½, ½, 0) with pair values (1, 1, 0) give S = 1 (`zero_weight_masks`; RLT certificate). With strictly positive weights, S = 1 holds exactly when all three pairs are fully locked (`full_sync_of_pos_weights`). *Recommended*: require strictly positive weights or report the three pairs alongside S. Note also that the baseline's nonnegativity premise is an assumption added during formalization (the source states only the sum).

**A-06 — `margin_not_viability` is vacuous.** Its three witnesses are unconstrained reals connected to no synchronization model; `margin_not_viability_is_trivial` proves the statement equivalent to `True`. *Repaired (additive)*: `sync_margin_positive_outside_safe_set` derives S = 1 from an actual sampled PLV and shows a positive margin outside a separately specified safe set. The baseline theorem is kept unchanged.

**A-07 — Lean total functions make undefined quantities evaluate to 0.** A non-integrable phasor integrates to 0 (`plv_junk_zero`), and the S_net normalizer at N = 1 is 0 (`snet_single_system_is_zero`). A bound such as `plv_window_le_one` is therefore satisfied by junk values, and the TI-10 obligation ("distinguish undefined results from zero") is discharged by no current theorem. *Recommended*: carry definedness as an explicit predicate (integrability, T > 0, nonzero amplitude, N ≥ 2) and use an option-valued type in the RLT-TI-002 software, where "undefined" is a state distinct from 0.

**A-08 — TI-14 bound was an identity only.** *Repaired (additive)*: `interference_error_bound` proves |β̂ − β| ≤ 2ε/|v − u|. Input uncertainty and coupling drift remain open.

**A-09 — TI-03 base theorem does not involve PLV.** `constant_phase_difference` is a ring identity. *Repaired (additive)*: `uncoupled_full_lock`.

**A-10 — S(t) is blind to constant clock offsets.** `plvDisc_offset_invariant`: a common constant phase offset leaves PLV unchanged. A constant inter-sensor delay at a common frequency is such an offset, so S cannot reveal a clock misalignment, while lag, relative phase and lead time are directly corrupted by it. Clock validation needs an independent reference (e.g. a shared injected marker). This supports the November requirement that each sensor's delay be known (N p.3).

**A-15 — Coherence and PLV are different estimators.** A §15 (p.8) states that, under weak stationarity, PLV and magnitude-squared coherence (MSC) are "complementary estimators of the same underlying synchronization structure". MSC is amplitude-weighted and linear, while PLV is amplitude-independent; two signals with constant relative phase and independent amplitude fluctuations have PLV = 1 and MSC < 1. A degenerate case: MSC estimated from a single segment equals 1 at every bin with nonzero spectra, whatever the signals (`msc_single_segment_is_one`). *Required*: segment count, window and overlap as part of the MSC definition.

**A-18 — Coherence-weighted spectral density mixes units.** P(f) is "the mean power spectral density across the three domains" (A §15 p.8), whose spectra are in V²/Hz, A²/Hz and T²/Hz. The mean is defined only after normalization, so f_c depends on an unstated choice. f_c is a centroid, as TI-09 shows; "the frequency at which cross-domain phase relationships are maximally stable" describes an arg-max, which is a different estimator.

**A-19 — The energy-scaling hypothesis needs a stated domain.** E_corr ∝ 1/M_s is undefined at M_s = 0 and negative for M_s < 0. The hypothesis is meaningful on M_s > 0, with units, constant and burden measure fixed before testing (as A §9 itself requires).

**A-20 — Lead time needs censoring and selection rules.** For a single trajectory, any S that decreases before t_base can be given L > 0 by choosing S_crit after the fact (e.g. S_crit = S(t) at some earlier t). The definitions also leave out runs with no S crossing, no event, or alerts with no event (false alarms). The November document requires S_crit defined in advance, an independent outcome and acceptable false alarms (N p.3). *Required*: preregistered S_crit; event definitions independent of S; handling of censored runs; false-alarm rate and lead-time distribution across repeated trials; and the two registered L definitions kept separate.

**A-21 — Records disagree with the verified state.** `claims/obligations.json` lists `"lean": "pending"` for all 14 obligations; `README.md` says "No Lean or RLT kernel execution is claimed"; `lean/README.md` says "Candidate Lean layer — not yet checked" and "eight candidate statements"; `LEAN-SETUP.md` describes CI checks but the repository has no `.github/` directory. *Recommended*: update the register with per-axis status (§7) after owner review. This branch leaves the register unchanged so that status changes stay an owner decision.

**A-22 — The obligation register lacks the fields of the DIY integration contract.** `specifications/RLT-INTEGRATION.md` (rlt-diy) asks for source location, original meaning, formal statement, premises, dependencies, verification method, artifact locator, tool/version, result and limitations per obligation; the register holds title, section, and four status strings. November locators are absent.

**A-27 — The AI comparison is an unsupported generalization.** A §§10–11 (p.6) hold that divergence origin is "not a quantity accessible to any model operating on measured representations alone", while TI computes S(t) from digitized sensor measurements, which are themselves measured representations. The claim is outside mathematical formalization; the November document replaces it with the narrower statement that TI is not a trained AI model.

### Low

**A-11 — Margin is vacuous for S_crit outside (0,1]** (`margin_vacuous_below_range`). The register should restrict S_crit.

**A-12 — TI-07 counterexample was prose only.** *Repaired (additive)*: `divergence_decreases`.

**A-13 — Network average.** *Repaired (additive)*: `average_bounds`. The phase of a whole system "derived from its dominant coherent mode" remains undefined.

**A-23 — November document and companions unregistered.** *Repaired*: November registered; three named companions recorded as unregistered.

**A-24 — Website counts.** Pages state "10 Lean theorems"; six of those ten are numeral facts or algebraic identities, one of them vacuous (A-06). Suggested wording: "10 baseline Lean statements (invariants, counterexamples and conditional bounds); 17 audit statements". Website left unchanged.

**A-25 — `lean/Extensions.lean` lies outside the Lake library.** `lakefile.toml` builds only `lean/TI.lean`; Extensions (and Audit) are checked with `lake env lean` and are not importable. This is acceptable for checking, and a library root would allow later reuse.

**A-26 — Supply chain.** Toolchain, Mathlib and transitive revisions are pinned; the Mathlib cache is downloaded from `cache.mathlib.org` and trusted. A from-source Mathlib build would remove that trust at large CPU cost. Recorded for completeness.

**A-28 — Two finite assertions exercise no model.** `assert 2*1-1*0==2` (TI-02) and `assert 1-Q(1,2)>0 and not 2<=1` (TI-05) are literal arithmetic. They are harmless and should be labelled as arithmetic witnesses.

---

## 5. Proposed repairs and counterexamples (consolidated)

| Repair | Where | Status |
|---|---|---|
| Statement pinning for all Lean theorems | `scripts/pin_statements.py`, `evidence/lean-statements.json` | done on branch |
| Fail closed under `python -O` | `check.py` (2-line guard), `verify-audit.sh` negative test | done on branch |
| Register November source; verify both sources; warn on tracked PDFs | `sources/why-true-intelligence.json`, `sources/SHA256SUMS`, `scripts/check_sources.py`, `.gitignore` | done on branch |
| Model-connected TI-05 counterexample; TI-01, TI-07, TI-11, TI-14 theorems; definedness hazards; attribution non-identifiability; MSC degeneracy | `lean/Audit.lean` (17 theorems) | done on branch |
| Remove PDFs from main; confirm redistribution terms | main | owner |
| Add TI-15 (node assignment / attribution precedes synchronization) and TI-16 (n:m locking or event-timing definition per pair) | `claims/obligations.json` | proposed |
| Restrict S_crit to (0,1]; require strictly positive weights or per-pair reporting | TI-02/TI-04 register text | proposed |
| Replace status strings with the six DIY axes and statement/premise/locator fields | `claims/obligations.json` schema | proposed |
| Update `README.md`, `lean/README.md`, `LEAN-SETUP.md` to the verified state; add CI or remove the CI description | docs | proposed |

Counterexamples established by this audit (all as Lean theorems, four also as RLT certificates): signed weights (base); zero-weight masking; uncoupled full lock; margin positive outside a safe set; decreasing divergence; centroid at a zero-mass bin (base); constant offset invisible to PLV; single-segment MSC ≡ 1; passive and heart-locked non-identifiability; junk-value definedness.

---

## 6. Independent RLT compatibility assessment

RLT at `0ecc148` was built with `cargo build --release` (rustc 1.97.0) and left unchanged (`git status` clean). Its kernel has **one sort, ℕ**, function symbols `0, S, +, ×`, equality, first-order connectives and quantifiers, unary numerals ≤ 1000, and registered axiom sets PEANO-ADD, PEANO-ARITH and ROBINSON-Q (no induction schema). Definitions add `<` and `∣`.

### 6.1 Classification

| ID | Classification | Reason |
|---|---|---|
| TI-02 (masking instance) | **Directly supported** — certificate issued | closed ℕ arithmetic after scaling by 2 |
| TI-09 (centroid instance) | **Directly supported** — certificate issued | closed ℕ equation and two disequalities |
| TI-12 (ordering instance) | **Supported through registered definitions** (`lt`, NAT-DEF) — certificate issued | closed instance only; the general equivalence needs ordered reals and `min` |
| TI-13 (intercept cancellation) | **Directly supported** — certificate issued, universally quantified in h | ∀h. h + 2×4 = (h + 2×1) + 2×3 follows from Q4–Q7 without induction |
| TI-02, TI-04, TI-11, TI-12, TI-14 (general statements) | **Require additional infrastructure** | ordered field (ℚ or ℝ), subtraction or integers, division, finite sums, induction for general n |
| TI-01, TI-03, TI-05, TI-08, TI-10 | **Outside the current formal language** | complex exponentials, integrals, analysis |
| TI-06, TI-07, TI-09 (continuous) | **Outside the current formal language** | real analysis, limits, measure |

### 6.2 Certificates issued

Produced by `rlt prove` from the goal files in `rlt/goals/`; each certificate was re-read and replayed by the kernel. Γ = ∅ for all; the axiom set is `ROBINSON-Q`.

| Certificate | Statement | Axioms used | SHA-256 |
|---|---|---|---|
| `TI001a.TI02.zero_weight_masking.rlt` | 1×1 + 1×1 + 0×0 = 2 | add_succ, add_zero, mul_succ, mul_zero | `2962829315bab90c8843c24a69327be1808a7151ca13536b70dcfe9f499b890f` |
| `TI001a.TI09.centroid_not_peak.rlt` | 1×10 + 1×30 = 20×(1+1) ∧ ¬(20 = 10) ∧ ¬(20 = 30) | + q1_succ_inj, q2_zero_ne_succ | `ff7cb0f26d696c5bd478c990e9ceeb3102871bd4173b7a34805a0ea5ad0839f0` |
| `TI001a.TI12.ordering_instance.rlt` | 3 < 5 ∧ 3 < 7 | add_succ, add_zero | `bad7728926eeb1e2daf03b4c36c944edd9ef0ca79153dae874c8437207a1f52e` |
| `TI001a.TI13.intercept_cancels.rlt` | ∀h. h + 2×4 = (h + 2×1) + 2×3 | add_succ, add_zero, mul_succ, mul_zero | `7abdec979e7f41abdcfde24974250de368d9addd52bb9ea7a7efbae418243666` |

Reproduce: `cd <rlt checkout> && target/release/rlt check <rlt-ti>/rlt/certificates/<file>`; the four are also run by `scripts/verify-audit.sh <rlt checkout>`.

**Correspondence.** Each certificate is a scaled natural-number *instance* of an audit fact: masses and weights are scaled to integers, and the TI-13 certificate uses specific b, u, v. The correspondence between a certificate and the real-valued TI statement is our reading, stated here and unchecked by any tool. The certificates add independent-checker evidence for the arithmetic only, and remain separate from the Lean evidence, as `RLT-INTEGRATION.md` requires.

### 6.3 Precise missing capability for general TI statements in RLT

1. An ordered-field sort (ℚ at minimum) with subtraction and division, under a registered axiom set — needed by TI-02, 04, 11, 12, 13, 14 in general form.
2. An induction schema (Peano rather than Q) — needed for statements over arbitrary window length n or N systems.
3. Finite summation as a registered definition — needed by TI-01 (sampled), TI-02, TI-11.
4. Complex numbers and analysis remain far outside scope; Lean should carry TI-01, 03, 05, 07, 08, 10.

Each is a general kernel or axiom-set proposal for `thinkthoughts/rlt`, with soundness argument and audit, and independent of TI. No such change was made.

---

## 7. Remaining physical validation requirements

Every TI obligation remains `physical_correspondence: not established`. The physical gates, in the November order:

1. **Attribution (gate).** Bench: a known current path and a reference magnetometer or gradiometer; a programmed current schedule decorrelated from any simulated cardiac source; three-axis measurement; recovery of the coupling vector with uncertainty; an explicit *unresolved* outcome; stop rule if recovery fails (N p.4). Phantom (cardiac-like dipole source) before any wearer. Motion dependence of the coupling (Ghahremani Arekhloo et al., 2024) and unshielded MCG feasibility (Yaga et al., 2025) are the cited literature leads; their numerical parameters are yet to be inspected.
2. **Timing.** Per-sensor delay and drift measured against a common reference with injected markers; uncertainty propagated into every lag and lead-time output (A-10).
3. **Relationship measures.** Per-pair specification of band, locking ratio or event-timing definition (A-17), segment-averaged coherence (A-15), and validation of each measure against synthetic ground truth before physical data.
4. **Viability and warning.** Independently defined operating limits and events; preregistered S_crit; repeated trials with false-alarm rates and lead-time distributions (A-20); comparator against per-component monitoring.
5. **Human studies.** Qualified collaborators, ethics review and consent. This audit authorizes no human experiment.

Wearable performance, clinical efficacy and physical viability remain unestablished by any proof or simulation in this repository.

---

## 8. Reusable DIY methodology findings

Each is a proposal for `thinkthoughts/rlt-diy`; that repository was left unchanged.

| # | Finding | Proposed DIY rule | Belongs in |
|---|---|---|---|
| D-1 | Name-and-axiom checks accept any statement (A-02) | Pin elaborated statement types; fail on any change; review pin diffs like code | DIY methodology step 6; template |
| D-2 | Existential "counterexamples" can be vacuous (A-06) | For every ∃-statement, show it is model-connected: the witness must be built from the defined quantity. Add a vacuity probe (`↔ True`) to audits | DIY audit prompt |
| D-3 | Total functions in proof assistants hide undefinedness (A-07) | Definedness obligations carry explicit predicates; software uses option types distinct from 0 | DIY methodology step 3 |
| D-4 | Assertion-based tests pass under optimization (A-03) | Checks fail closed when their checking mechanism is disabled; mutation probes are part of the audit | DIY methodology step 6 |
| D-5 | Leading specifications evolve (April → November) | Register each version separately; keep a version-difference table; mark refinements, retractions and new open definitions explicitly | DIY workflow step 1–2; template |
| D-6 | Source PDFs reached a public main (A-01) | A source checker that warns on every tracked original; `.gitignore` by directory, not by filename | DIY workflow step 1 |
| D-7 | Status records lagged the verified state (A-21) | Records regenerated from verification output, with six independent status axes | DIY integration contract |
| D-8 | Independent-checker coverage is narrow | Record each RLT certificate as an *instance* with an explicit correspondence note; never as a proof of the general real-valued claim | DIY integration contract |
| D-9 | Adversarial probes found more than reruns did | Audit = reproduce + mutate (statement, test, certificate, source) + record each probe and outcome | DIY audit prompt |

Layer placement: application mathematics, audit theorems, certificates for TI instances and the measurement software belong in `rlt-ti`; D-1 to D-9 belong in `rlt-diy`; the ordered-field sort, induction and finite sums (§6.3) belong in `rlt` as separately reviewed general proposals.

---

## 9. Recommended next milestone

**RLT-TI-002a — measurement package schema and immutable raw record** (specification: `docs/RLT-TI-002a-SPEC.md`), bounded to: the eleven-field package, typed validation, sequence-gap detection, unit validation, content-addressed append-only storage, and the synthetic/physical record split, with negative tests. Clock correction and frame construction (002b) follow once the decisions listed in the specification are settled.

Before starting it: (1) owner decision on A-01; (2) owner review of the proposed register additions TI-15 and TI-16; (3) optional author input on the open November definitions (§1.4), especially vector encoding and the carried-forward policy.

---

## 10. Changed files on this branch

| File | Change |
|---|---|
| `docs/RLT-TI-001a-AUDIT.md` | new — this report |
| `docs/RLT-TI-002a-SPEC.md` | new — preliminary measurement specification |
| `lean/Audit.lean` | new — 17 audit theorems |
| `evidence/lean-statements.json` | new — 27 elaborated statement pins |
| `evidence/RLT-TI-001a-verify.txt` | new — audit run output |
| `scripts/pin_statements.py`, `scripts/check_audit_axioms.py`, `scripts/check_sources.py`, `scripts/verify-audit.sh` | new — additive verification |
| `rlt/goals/*.goal`, `rlt/certificates/*.rlt` | new — four RLT goals and kernel-accepted certificates |
| `sources/why-true-intelligence.json`, `sources/SHA256SUMS` | November registration |
| `check.py` | two-line fail-closed guard in `checks()` (A-03) |
| `.gitignore` | `sources/*.pdf` |

Unchanged: `lean/TI.lean`, `lean/Extensions.lean`, `scripts/verify-lean.sh`, `scripts/check_axioms.py`, `claims/obligations.json`, `tests/`, `lakefile.toml`, `lake-manifest.json`, `lean-toolchain`, the website under `trueintelligence-now/`, and the RLT and DIY repositories.

---

*Leading specifications admit trailing generalizations.*

References cited by the author and named here as literature leads: Ghahremani Arekhloo, N. et al. (2024), *Frontiers in Medical Technology* 6, 1457535, https://doi.org/10.3389/fmedt.2024.1457535; Yaga, L. et al. (2025), *Sensors* 25(15), 4642, https://doi.org/10.3390/s25154642.
