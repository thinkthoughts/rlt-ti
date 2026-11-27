# RLT-TI-001d — Final Mathematical Acceptance Corrections

Revision 1.0 — 2026-11-27. Branch `rlt-ti-001a`, continued from `e87ce85a2650952be132784225dd9895235a41ed`; unmerged. Independent research by RLT-FRO under the Develop It Yourself methodology; the True Intelligence architecture is the work of **Carina Nicolosi, Harmonic Field Technologies LLC**.

**Status.** Technical verification passes (§4). Release acceptance remains **pending**: it requires an approved review record bound to the final reviewed artifact set, and none exists (§5). The qualified DeepSeek assessment is recorded as an assessment, not as release approval.

Scope: the five qualifications C-01 to C-05 only. Mathematical additions are limited to the two theorems they call for; every earlier statement is unchanged in expression and hash.

---

## 1. Independent assessment (C-05)

Recorded in `claims/assessments/RLT-TI-ASSESS-001.json`.

| Field | Record |
|---|---|
| Assessor | DeepSeek (AI system); relayed by the project owner |
| Decision | **ACCEPT WITH QUALIFICATIONS** |
| Finding | No mathematical errors identified in the inspected Lean statements |
| Qualifications | C-01 to C-05 (below) |
| Limitations | Could not execute Lean or RLT; limited access to `docs/RLT-TI-001c-ACCEPTANCE.md`; exact files and digests inspected were not recorded |
| Secondary review | ChatGPT reviewed the findings |
| Release effect | None. Release acceptance requires `review_status: "approved"` and a separate record in `claims/reviews/` with decision `approved`, binding the final artifact digests |

Because the assessor ran no checker, machine confirmation rests on the technical evidence: `evidence/RLT-TI-001d-nonaliased.txt` and the clean run in §4.

**`nonaliased_iff` confirmed through the pinned Mathlib build.** Lean 4.34.1 with Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612`; the checkout equals `lake-manifest.json`.

```text
RLT.TI.Acceptance.nonaliased_iff : ∀ (δ : ℝ), Complex.exp (↑δ * Complex.I) ≠ 1 ↔ ∀ (m : ℤ), δ ≠ ↑m * (2 * Real.pi)
'RLT.TI.Acceptance.nonaliased_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
@Complex.exp_eq_one_iff : ∀ {x : ℂ}, Complex.exp x = 1 ↔ ∃ n, x = ↑n * (2 * ↑Real.pi * Complex.I)
```

The pinned type hash `c2fbcd8c…481d48d08` is unchanged since `185a8c4`, and the Lean gate re-verifies it in every run.

**Probes added.**
- **A8:** a review record whose decision is `ACCEPT WITH QUALIFICATIONS` is refused (`review decision is 'ACCEPT WITH QUALIFICATIONS'`).
- **A9:** pins naming the assessment as their review record are refused (`no review record at claims/reviews/RLT-TI-ASSESS-001.json`).

## 2. Resolutions

### C-01 — Continuous-window PLV definedness (TI-01, TI-10)

`Audit.plv_window_le_one` is retained with its total-function semantics. New theorem `Acceptance.plvWindowOpt_bounds`:

> `plvWindowOpt φ T t = some v → 0 ≤ v ∧ v ≤ 1`

Two quantities are now distinguished in TI-01, TI-10 and the pin notes:

| Quantity | Meaning | Bound |
|---|---|---|
| Total-valued expression ‖(1/T)∫ e^{iφ}‖ | defined for every φ; a non-integrable phasor gives Lean's value 0 | `Audit.plv_window_le_one` |
| Defined measurement quantity `plvWindowOpt φ T t` | `some v` exactly when T > 0 and the phasor is interval-integrable (`plvWindowOpt_none_iff`) | `Acceptance.plvWindowOpt_bounds` |

### C-02 — Non-monotonicity (TI-16)

The Lean theorem `Acceptance.mismatchPLV_not_monotone` is retained: PLV is 1, 0 and 1/5 at n = 1, 4, 5 for δ = −π/2. The conclusion it establishes is that **PLV need not be monotone in window length**. The 001c sentence saying PLV "oscillates" is replaced by this conclusion, and the TI-16 register text and pin note now say the same.

### C-03 — Single-segment coherence (TI-16)

Stated explicitly in TI-16 and in the pin note of `Audit.msc_single_segment_is_one`: the single-segment magnitude-squared coherence expression |X·conj Y|² / (|X|²·|Y|²) equals 1 whenever both complex coefficients X and Y are nonzero. General multi-segment (averaged) coherence estimation is a different estimator; it is not formalized, and its segment count and windowing belong to the per-pair measure definition (author decision D-15).

### C-04 — Engineering conditioning (TI-13, TI-14)

The exact identifiability theorem `Acceptance.two_currents_identify` is retained: distinct currents identify both the coupling and the intercept. Practical estimation also requires a current separation suited to the measurement uncertainty and the desired accuracy. New theorem `Acceptance.coupling_design_criterion`, derived from `coupling_estimate_error`:

> For ε ≥ 0, τ > 0 and I₂ − I₁ ≠ 0, if |I₂ − I₁| ≥ 2ε/τ and |e₁|, |e₂| ≤ ε, then |k̂ − k| ≤ τ.

The measurement model and error assumptions are the existing ones: reading = H + k·I + e, with an invariant intercept H, exactly known currents, and additive errors bounded by ε. The criterion is sufficient, not necessary. It states no universal noise floor, no value of ε, and no physical feasibility of any separation. The hypothesis ε ≥ 0 follows the stated criterion; the implication itself does not need it.

## 3. Changed artifacts

| File | Change |
|---|---|
| `lean/Acceptance.lean` | `plvWindowOpt_bounds` (C-01), `coupling_design_criterion` (C-04); `import Audit` added; all earlier declarations unchanged |
| `claims/statement-pins.json` | 2 new pins; notes updated for `plv_window_le_one` (C-01), `msc_single_segment_is_one` (C-03), `mismatchPLV_not_monotone` (C-02); `review_status` stays **pending** |
| `claims/obligations.json` | TI-01, TI-10 (C-01), TI-13 (C-04), TI-16 (C-02, C-03) |
| `claims/assessments/RLT-TI-ASSESS-001.json` | new: DeepSeek assessment (C-05) |
| `docs/RLT-TI-001c-ACCEPTANCE.md` | "oscillates" sentence corrected (C-02) |
| `scripts/probe_gates.py` | probes A8, A9 |
| `evidence/RLT-TI-001d-*` | `nonaliased_iff` confirmation, clean run, probe results |

Unchanged: the RLT kernel, `rlt-diy`, the deployed website, measurement infrastructure, and all 70 earlier pinned statements.

## 4. Technical verification

Clean checkout on 2026-11-27, 16:27–17:03 UTC, in a new directory from GitHub, with both original PDFs supplied locally. Log: `evidence/RLT-TI-001d-clean-run.txt`; probes: `evidence/RLT-TI-001d-probes.json`.

```sh
git clone --branch rlt-ti-001a https://github.com/thinkthoughts/rlt-ti     # HEAD 7e85991fffd4e9bf920b619f613010a2999f9190
git clone https://github.com/thinkthoughts/rlt && git -C rlt checkout 0ecc148e80b8f3f5086d25fabc297ffc228346f4
cp <locally supplied originals> rlt-ti/sources/                             # git status clean; 0 tracked PDFs
cd rlt-ti && lake exe cache get
bash scripts/verify-audit.sh ../rlt                                         # exit 0, 1,974 s
python3 scripts/check_release.py                                            # exit 1 (review pending)
```

Lean 4.34.1, Mathlib `d13f23b`, Python 3.13.18, rustc 1.97.0. As in earlier runs, the Mathlib build files were unpacked from the session's local Mathlib cache; the project and its `.lake` were new.

| Step | Gate | Result |
|---|---|---|
| 1 | sources (`--require-local`) | both originals PASS (size, SHA-256); no tracked PDF or original |
| 2 | manifest | 9 packages at manifest revisions; Lean 4.34.1 |
| 3 | baseline `verify-lean.sh` (unchanged) | 10 theorems, axiom policy passed |
| 4 | audit axiom reports | 17 theorems passed |
| 5 | `lake build TIAudit` | completed |
| 6 | Lean gate | 5 registered sources; **65 theorems, 7 definitions**; statements and recorded types match pins; review pending |
| 7 | RLT certificates at `0ecc148` | 4 ACCEPT; mirrors freshly elaborated, structurally equal; ℕ mirrors and ℝ readings confirmed; tampered copies REJECT |
| 8 | finite checks, tests | 8 obligations; 5 tests OK |
| 9 | optimized-mode probe | intended guard failure |
| 10 | register | 16 obligations; Lean 15/16; RLT 4/16; finite 8/16; physical 0/16 |
| 11 | release-acceptance state | refuses while review pending (intended) |
| 12 | adversarial probes | **36/36** intended outcomes (A8, A9 new) |

Final line: `TECHNICAL VERIFICATION PASSED (independent review: pending)`. The commit recording this evidence changes only `evidence/` and this document (`git diff --stat 7e85991 HEAD`).

## 5. Release acceptance

Clean checkout at `7e85991`, after technical verification:

```text
$ python3 scripts/check_release.py
REFUSED independent review is 'pending': release acceptance requires review_status 'approved' and a separately recorded independent review
release gate exit=1
```

Release acceptance remains **pending** until an independent reviewer approves the final reviewed artifact set. Probes A8 and A9 show that the qualified DeepSeek assessment cannot stand in for that approval.

## 6. Counts

| Evidence | Count |
|---|---|
| Registered Lean sources | 5 |
| Lean theorems | **65** (TI 8, Extensions 2, Audit 17, Resolution 26, Acceptance 12) |
| Lean definitions | 7 |
| Pin classes | 39 universal theorems, 8 counterexamples, 7 definitions, 5 algebraic identities, 4 certificate mirrors, 4 certificate readings, 3 closed numeral facts, 2 definedness hazards |
| Pin status | 69 current, 2 superseded, 1 vacuous |
| RLT certificates | 4 (ACCEPT at `0ecc148`) |
| Finite exact checks / tests | 8 obligations / 5 |
| Adversarial probes | 36 |
| Reviewed artifact set | 38 files |
| Physical evidence | none |

## 7. Remaining before release

An independent reviewer approves the final reviewed artifact set by doing the following:
- set `review_status: "approved"` and `review_record` in `claims/statement-pins.json`;
- add `claims/reviews/<id>.json` with decision `approved`, binding the 38 artifact digests (`docs/REVIEW-RECORD-TEMPLATE.json`);
- run `bash scripts/verify-release.sh RLT_CHECKOUT`.

Whether the DeepSeek and ChatGPT assessments, together with C-01 to C-05, satisfy the qualifications is for that reviewer and the project owner to decide; this branch records them and approves nothing.

*Leading specifications verify trailing generalizations.*
