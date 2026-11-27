# RLT-TI-001c — Independent Acceptance Corrections

Revision 1.0 — 2026-11-27. Branch `rlt-ti-001a`, continued from `f5ce66e23f378a66828cacb7bf9f40afce1e1fd1`; unmerged. Independent research by RLT-FRO under the Develop It Yourself methodology; the True Intelligence architecture is the work of **Carina Nicolosi, Harmonic Field Technologies LLC**.

Input: an independent inspection by ChatGPT of the RLT-TI-001b resolution report, the Lean statement pins, `lean/Resolution.lean`, the verification scripts and the certificate registry, relayed by the project owner. It accepted the four RLT mathematical readings within their stated scope and raised findings B-01 … B-05. This document records each finding, its resolution, its regression probes and its remaining limitations.

**Status.** Technical verification passes (§7). Release acceptance is **refused, as intended, because independent review is pending** (§6). No review record has been created and nothing on this branch approves the pins.

---

## 1. Technical verification and release acceptance

| | Technical verification | Release acceptance |
|---|---|---|
| Question | Are the artifacts internally consistent and machine-checked? | Has an independent reviewer approved exactly these artifacts? |
| Command | `bash scripts/verify-audit.sh RLT_CHECKOUT` | `bash scripts/verify-release.sh RLT_CHECKOUT` (technical suite, then `scripts/check_release.py`) |
| Review state | passes with `review_status: "pending"` | requires `review_status: "approved"` and a bound review record |
| Writes review data | never | never |

## 2. Findings and resolutions

### B-01 — Technical verification versus release acceptance

**Finding.** The Lean gate checked that approval metadata fields existed, not what they said.

**Resolution.**
- The pin file is renamed `claims/statement-pins.json` (formerly `claims/approved-statements.json`), with `review_status: "pending"`, `review_record: null`, `proposed_by`, and `proposer_identities: ["Claude", "RLT-TI-001b", "RLT-TI-001c"]`. The former `approved_by` field, which named the proposer, is removed.
- `scripts/lean_gate.py` is now explicitly the technical gate. It requires the metadata and a `review_status` from the vocabulary {`pending`, `approved`}, and reports the review state without judging it.
- `scripts/check_release.py` is the release gate. It passes only when:
  - the pin file says `approved` and names a review record;
  - `claims/reviews/<id>.json` exists with decision `approved`, a named reviewer and reviewer kind, a date, a scope and an independence statement;
  - the reviewer is none of the proposer identities;
  - the record binds **exactly** the reviewed artifact set to SHA-256 digests that equal the files now.
- The reviewed artifact set covers every registered Lean source, the source inventory, statement pins, obligation register, certificate registry, certificates, goals, Lake configuration, toolchain, source manifests, `check.py`, every verification script and the tests: 38 files at present. Any change after review invalidates the release.
- `scripts/verify-audit.sh` step 11 confirms the release gate's state is consistent: with review pending, it must refuse with the pending message.
- `docs/REVIEW-RECORD-TEMPLATE.json` gives the record format for the reviewer.

**Regression probes.**
- **A1:** pending review is refused.
- **A2:** `approved` without a record is refused.
- **A3:** a reviewer matching a proposer identity is refused.
- **A4:** an artifact edited after review is refused.
- **A5:** a decision of `changes_requested` is refused.
- **A6:** a probe fixture used outside the harness is refused.
- **A7 (control):** a fixture review bound to the current digests passes. It runs only in a throwaway copy with `TI_RELEASE_ALLOW_FIXTURE=1`.

**Remaining limitations.** The gate binds a review record to artifact digests. It does not verify who wrote the record. A signed commit or tag by the reviewer is recommended in the template (`signature`), but its verification is not automated. Whether a given reviewer qualifies as independent is for the project owner to decide; the gate only excludes the recorded proposer identities.

### B-02 — Source inventory coverage

**Finding.** The Lean gate enumerated a fixed list of four files, so a new Lean source could escape it.

**Resolution.** `claims/lean-sources.json` registers each project Lean source with its library and module. `lean_gate.py` fails unless the registered list equals two things:
- every `*.lean` file in the working tree outside `.lake/` (external dependencies and build output) and `.git/`;
- the root modules of every `lean_lib` in `lakefile.toml`, with matching library names.

`lean_lib` keys beyond `name`, `srcDir` and `roots` (for example `globs`) fail, rather than being interpreted. The gate then elaborates exactly the registered sources.

**Regression probes.**
- **I1:** an unregistered `lean/Extra.lean` is refused.
- **I2:** an unregistered `tools/Stray.lean` is refused.
- **I3:** a registered source dropped from the Lakefile roots is refused.

**Remaining limitations.** Lean code embedded in non-`.lean` files (for example generated at build time) is outside the inventory. None exists in this repository.

### B-03 — Human-readable statements and expression pins

**Finding.** The certificate gate compared the pin's recorded human-readable type with the RLT goal, while only the expression hash was verified against Lean.

**Resolution.**
- `lean_gate.py` now also requires each pin's recorded `type` text to equal the type Lean pretty-prints in the same run. A text edit that leaves the hash unchanged fails.
- `check_rlt_certs.py` no longer reads the recorded text for correspondence. It elaborates the Lean files that contain the mirror and reading declarations afresh (through `lean_gate.enumerate_file`), and requires each freshly elaborated type to hash to its pin and to equal the recorded text. It then compares the **freshly elaborated** mirror type structurally with the RLT formula.
- Natural-number mirrors and real-valued readings are separate classes:
  - `certificate_mirror`: ℕ, with no `Real` in the elaborated expression;
  - `certificate_reading`: ℝ, with `Real` present.

  The gate checks the class and the number system of each.

**Regression probes.**
- **L8:** binder rename leaves the expression hash unchanged, so the only failure is stale recorded text (`RECORDED TYPE TEXT differs`, one problem, no `STATEMENT CHANGED`).
- **L9 (control):** an unmodified copy passes.
- **T1:** recorded type of `cert_TI09_nat` edited with its hash left unchanged; the Lean gate refuses.
- **T2:** the same edit; the certificate gate refuses.
- **T3:** mirror and reading swapped in the registry; refused.

**Remaining limitations.** The step from a certified ℕ instance to its real-valued reading is still a scaling stated in each registry entry's `reading` and accepted by review. The four readings were accepted within scope by the independent inspection.

### B-04 — Harmonic locking and frequency mismatch (TI-16)

**Resolution.** `lean/Acceptance.lean` states five distinct results, and retains the real-valued `RLT.TI.Resolution.harmonic_lock`.

| # | Statement | Theorem |
|---|---|---|
| 1 | Fixed non-aliased per-sample mismatch: e^{iδ} ≠ 1 ⇔ δ is no integer multiple of 2π | `nonaliased_iff` |
| 2 | Inverse-window-length upper bound: 1:1 PLV ≤ 2 / (n·\|e^{iδ} − 1\|) | `mismatchPLV_le_inv_window` |
| 3 | Exact cancellation over complete mismatch cycles: (e^{iδ})ⁿ = 1 ⇒ 1:1 PLV = 0 | `mismatchPLV_complete_cycles` |
| 4 | Non-monotonic in window length: δ = −π/2 gives PLV 1, 0, 1/5 at n = 1, 4, 5 | `mismatchPLV_not_monotone` |
| 5 | Harmonic locking with positive integer indices p, q: p·ω₁ = q·ω₂ ⇒ p:q PLV = 1 | `harmonic_lock_nat` |

**Paired example** (`paired_example`): on the same four samples t = 0, 1, 2, 3, with φ₁ = (π/2)·t and φ₂ = π·t, the 1:1 PLV is exactly 0 and the 2:1 PLV is exactly 1.

The bound in (2) is an upper envelope. (4) shows that the PLV itself oscillates under it as the window changes. No universal synchronization observable is selected; choosing a measure per pair remains author decision D-15.

**Regression evidence.** Each statement is pinned (class, status, obligation TI-16); probes L1/L5/L6 cover statement, body and `sorry` mutations for all pinned declarations.

**Remaining limitations.** These results concern ideal sampled phases with an exactly constant mismatch. Estimated phases, noise, non-uniform sampling and drifting frequencies remain outside them.

### B-05 — Controlled-current identifiability (TI-13)

**Resolution.**
- The existing `RLT.TI.Resolution.excitation_two_currents_identify_k` is retained.
- New `two_currents_identify`: if y₁ = H + k·I₁ = H′ + k′·I₁ and y₂ = H + k·I₂ = H′ + k′·I₂ with I₁ ≠ I₂, then k = k′ and H = H′. H and H′ are distinct candidate invariant intercepts.
- Three properties are kept apart:
  - **Mathematical identifiability:** `two_currents_identify` holds for every pair of distinct currents.
  - **Numerical conditioning:** with reading errors |e₁|, |e₂| ≤ ε, the estimates satisfy |k̂ − k| ≤ 2ε / |I₂ − I₁| (`coupling_estimate_error`) and |Ĥ − H| ≤ ε·(|I₁| + |I₂|) / |I₂ − I₁| (`intercept_estimate_error`). Both grow as the currents approach each other, although the model stays identifiable.
  - **Experimental feasibility** (preserved assumption): the intercept — the heart and ambient contribution — stays invariant across the two excitation conditions; the injected currents are known exactly; the response is linear in current. None of these is proved; each is a bench question for RLT-TI-003/004.

## 3. Pin, register and inventory changes

- `claims/statement-pins.json`: 70 declarations. The 59 earlier pins are unchanged in statement and hash; the four `cert_*_real` pins are reclassified `certificate_reading`; 11 new Acceptance declarations are added. Review status: **pending**.
- `claims/obligations.json`: Lean lists for TI-13, TI-14 and TI-16 are regenerated from the pins; TI-13 and TI-16 propositions and scopes are updated; the assumptions are added to TI-13's open items.
- `claims/lean-sources.json`: new, 5 sources. `lakefile.toml`: `Acceptance` added to `TIAudit`.

## 4. Counts

| Evidence | Count |
|---|---|
| Registered Lean sources | 5 |
| Lean theorems | **63** (TI 8, Extensions 2, Audit 17, Resolution 26, Acceptance 10) |
| Lean definitions | 7 |
| Pin classes | 37 universal theorems, 8 counterexamples, 7 definitions, 5 algebraic identities, 4 certificate mirrors, 4 certificate readings, 3 closed numeral facts, 2 definedness hazards |
| Pin status | 67 current, 2 superseded, 1 vacuous |
| RLT certificates | 4 (ACCEPT at `0ecc148`; tampered copies REJECT) |
| Finite exact checks | 8 obligations |
| Python tests | 5 |
| Adversarial probes | 34 |
| Reviewed artifact set (release binding) | 38 files |
| Physical evidence | none |

## 5. Regression probe results

PROBE_TABLE

## 6. Release acceptance refuses pending review

RELEASE_REFUSAL

## 7. Technical verification from a clean checkout

CLEAN_RUN

## 8. Remaining before final acceptance

1. **Independent review.** A reviewer independent of the proposer identities inspects the pins, classifications, register and certificate readings. If approved, they set `review_status: "approved"` and `review_record`, record `claims/reviews/<id>.json` binding the 38 artifact digests (template in `docs/REVIEW-RECORD-TEMPLATE.json`), preferably in a signed commit, and run `bash scripts/verify-release.sh RLT_CHECKOUT`.
2. **Unchanged from RLT-TI-001b, beyond this branch's acceptance:** author decisions D-6, D-11 and D-15, and the open November definitions (S(t), S_crit, events); physical validation (attribution bench, timing reference); CI; redistribution terms for the original PDFs.

Not done here, as instructed: RLT-TI-002a implementation; changes to the RLT kernel, `rlt-diy` or the deployed website.

*Leading specifications admit trailing generalizations.*
