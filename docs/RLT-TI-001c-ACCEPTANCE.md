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

The bound in (2) is an upper bound. (4) is a three-point counterexample establishing that PLV need not be monotone in window length (corrected in RLT-TI-001d, C-02). No universal synchronization observable is selected; choosing a measure per pair remains author decision D-15.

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

Full results: `evidence/RLT-TI-001c-probes.json` (from the clean run, §7). Probes L1–L9, R1–R5, S1–S4, O1, G1–G2 carry over from RLT-TI-001b (L8 re-expected, L9 added); I1–I3, T1–T3 and A1–A7 are new.

| Probe | Mutation | Gate | Expected | Exit | Intended | Message |
|---|---|---|---|---|---|---|
| L1 | baseline statement weakened (margin_positive → `0 < s-c ∨ True`) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.margin_positive: STATEMENT CHANGED` |
| L2 | unpinned `lemma` added (declaration keyword invisible to a `^theorem` regex) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.extra_fact: declared but not pinned (theorem coverage incomplete)` |
| L3 | `axiom` declared inside the namespace | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.Resolution.cheat: unapproved declaration kind axiom` |
| L4 | theorem outside the RLT.TI namespace (`_root_`) | `lean_gate.py` | fail | 1 | yes | `FAIL stray: outside the RLT.TI namespace` |
| L5 | definition body changed while all proofs still compile (leadTimeOpt adds `+ 0`) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.Resolution.leadTimeOpt: DEFINITION BODY CHANGED` |
| L6 | `sorry` in a pinned theorem | `lean_gate.py` | fail | 1 | yes | `FAIL elaboration of lean/Resolution.lean:` |
| L7 | pin file stripped of review metadata | `lean_gate.py` | fail | 1 | yes | `FAIL pin file lacks metadata field review_status` |
| L8 | bound variables renamed only: expression hash unchanged, recorded text now stale (B-03) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.margin_positive: RECORDED TYPE TEXT differs from the elaborated statement` |
| L9 | control: unmodified copy passes the Lean gate | `lean_gate.py` | pass | 0 | yes | `Lean gate passed (technical verification): 5 registered sources; 63 theorems, 7 definitions; per file {'lean/T` |
| R1 | pinned RLT revision differs from the checkout | `check_rlt_certs.py` | fail | 1 | yes | `FAIL RLT revision 0ecc148e80b8f3f5086d25fabc297ffc228346f4 differs from pinned 0000000000000000000000000000000` |
| R2 | certificate bytes altered (comment appended) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI02.zero_weight_masking: certificate SHA-256 differs from pin` |
| R3 | unregistered certificate present | `check_rlt_certs.py` | fail | 1 | yes | `FAIL certificate files differ from registry: extra={'rlt/certificates/extra.rlt'} missing=set()` |
| R4 | Lean mirror swapped to a different formula (TI-09 → TI-02 mirror) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI09.centroid_not_peak: RLT goal and elaborated Lean mirror differ structurally` |
| R5 | checker missing (no RLT checkout argument) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL usage: check_rlt_certs.py RLT_CHECKOUT (the checker is required)` |
| S1 | registered original tracked under an innocuous name | `check_sources.py` | fail | 1 | yes | `FAIL tracked file notes.bin has the digest of registered original ssrn-6636339.pdf` |
| S2 | upper-case PDF force-added | `check_sources.py` | fail | 1 | yes | `FAIL tracked PDF Copy.PDF (redistribution permission not established)` |
| S3 | local original absent under --require-local | `check_sources.py` | fail | 1 | yes | `FAIL sources/1795609168026.pdf not present locally` |
| S4 | local original altered by one byte | `check_sources.py` | fail | 1 | yes | `FAIL sources/ssrn-6636339.pdf: 193617 bytes, sha256 545c449c2b2a01b42eddef91dbdc9e3f0c027ae75655b3ccc6ed951932` |
| O1 | fail-closed guard removed from check.py | `check_optimized.py` | fail | 1 | yes | `FAIL unittest passed under python -O` |
| G1 | register lists a theorem the pins do not attribute to it | `check_register.py` | fail | 1 | yes | `FAIL TI-06: lean list ['RLT.TI.convex_bound'] != pins citing it []` |
| G2 | register claims physical validation | `check_register.py` | fail | 1 | yes | `FAIL TI-01: physical axis passed without an evidence register` |
| I1 | unregistered Lean source added in lean/ (B-02) | `lean_gate.py` | fail | 1 | yes | `FAIL unregistered Lean source lean/Extra.lean (add it to claims/lean-sources.json and lakefile.toml)` |
| I2 | unregistered Lean source added outside lean/ (B-02) | `lean_gate.py` | fail | 1 | yes | `FAIL unregistered Lean source tools/Stray.lean (add it to claims/lean-sources.json and lakefile.toml)` |
| I3 | registered source dropped from the lakefile roots (B-02) | `lean_gate.py` | fail | 1 | yes | `FAIL lean/Acceptance.lean: lakefile root None != registered (TIAudit, Acceptance)` |
| T1 | recorded human-readable type edited, expression hash unchanged — Lean gate (B-03) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.Resolution.cert_TI09_nat: RECORDED TYPE TEXT differs from the elaborated statement` |
| T2 | recorded human-readable type edited, expression hash unchanged — certificate gate (B-03) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI09.centroid_not_peak: recorded type of RLT.TI.Resolution.cert_TI09_nat differs from its elaborat` |
| T3 | ℕ mirror and ℝ reading swapped in the registry (B-03) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI09.centroid_not_peak: RLT.TI.Resolution.cert_TI09_real is absent or not a current certificate_mi` |
| A1 | release acceptance with independent review pending (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED independent review is 'pending': release acceptance requires review_status 'approved' and a separately` |
| A2 | review_status set to approved without a review record (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED no review record at claims/reviews/RLT-TI-REVIEW-X.json` |
| A3 | reviewer is a proposer identity (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED reviewer 'Claude (self-review)' matches proposer identity 'Claude': review is not independent` |
| A4 | reviewed artifact changed after review (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED reviewed artifact claims/obligations.json changed since review (SHA-256 differs)` |
| A5 | review decision other than approved (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED review decision is 'changes_requested'` |
| A6 | probe fixture presented outside the probe harness (B-01) | `check_release.py` | fail | 1 | yes | `REFUSED review record is a probe fixture` |
| A7 | control: fixture review bound to current digests, fixtures allowed (B-01) | `check_release.py` | pass | 0 | yes | `Release acceptance passed: review RLT-TI-REVIEW-PROBE by PROBE-FIXTURE reviewer (probe fixture, 2026-11-27) bi` |

**34/34** probes produced the intended outcome.

## 6. Release acceptance refuses pending review

Clean checkout at `185a8c4`, after the technical suite passed:

```text
$ python3 scripts/check_release.py
REFUSED independent review is 'pending': release acceptance requires review_status 'approved' and a separately recorded independent review
Release acceptance refused (1 reason(s)); technical verification is reported separately by scripts/verify-audit.sh
release gate exit=1

$ bash scripts/verify-release.sh ../rlt
TECHNICAL VERIFICATION PASSED (independent review: pending)
== Release acceptance (independent review)
REFUSED independent review is 'pending': …
verify-release exit=1
```

Technical verification step 11 asserts the same refusal, and probes A1–A6 refuse each way a release could be faked or go stale. Probe A7 shows the gate can pass, using a fixture review in a throwaway copy only.

## 7. Technical verification from a clean checkout

Run on 2026-11-27, 15:04–16:03 UTC, in a new directory, from GitHub; log in `evidence/RLT-TI-001c-clean-run.txt`.

```sh
git clone --branch rlt-ti-001a https://github.com/thinkthoughts/rlt-ti     # HEAD 185a8c4b36882d58367520cc4f106182cf09fbae
git clone https://github.com/thinkthoughts/rlt && git -C rlt checkout 0ecc148e80b8f3f5086d25fabc297ffc228346f4
cp <locally supplied originals> rlt-ti/sources/                             # git status clean; 0 tracked PDFs
cd rlt-ti && lake exe cache get
bash scripts/verify-audit.sh ../rlt                                         # exit 0, 1,650 s
python3 scripts/check_release.py                                            # exit 1 (pending review)
bash scripts/verify-release.sh ../rlt                                       # technical pass, then release refused; exit 1, 1,666 s
```

Lean 4.34.1, Python 3.13.18, rustc 1.97.0. As in RLT-TI-001b, the Mathlib build files were unpacked from the session's local Mathlib cache; the project and its `.lake` were new.

| Step | Gate | Result |
|---|---|---|
| 1 | sources (`--require-local`) | both originals PASS; no tracked PDF or original |
| 2 | manifest | 9 packages at manifest revisions; Lean 4.34.1 |
| 3 | baseline `verify-lean.sh` (unchanged) | 10 theorems, axiom policy passed |
| 4 | audit axiom reports | 17 theorems passed |
| 5 | `lake build TIAudit` | completed |
| 6 | Lean gate | 5 registered sources; 63 theorems, 7 definitions; statements and recorded types match pins; review pending |
| 7 | RLT certificates at `0ecc148` | 4 ACCEPT; mirrors freshly elaborated and structurally equal; ℕ mirrors and ℝ readings confirmed; 4 tampered copies REJECT |
| 8 | finite checks, tests | 8 obligations; 5 tests OK |
| 9 | optimized-mode probe | intended guard failure |
| 10 | register | 16 obligations; Lean 15/16; RLT 4/16; finite 8/16; physical 0/16 |
| 11 | release-acceptance state | refuses while review pending (intended) |
| 12 | adversarial probes | **34/34** intended outcomes |

Final line: `TECHNICAL VERIFICATION PASSED (independent review: pending)`.

The commit adding this evidence changes only `evidence/` and this document (`git diff --stat 185a8c4 HEAD`).

## 8. Remaining before final acceptance

1. **Independent review.** A reviewer independent of the proposer identities inspects the pins, classifications, register and certificate readings. If approved, they set `review_status: "approved"` and `review_record`, record `claims/reviews/<id>.json` binding the 38 artifact digests (template in `docs/REVIEW-RECORD-TEMPLATE.json`), preferably in a signed commit, and run `bash scripts/verify-release.sh RLT_CHECKOUT`.
2. **Unchanged from RLT-TI-001b, beyond this branch's acceptance:** author decisions D-6, D-11 and D-15, and the open November definitions (S(t), S_crit, events); physical validation (attribution bench, timing reference); CI; redistribution terms for the original PDFs.

Not done here, as instructed: RLT-TI-002a implementation; changes to the RLT kernel, `rlt-diy` or the deployed website.

*Leading specifications admit trailing generalizations.*
