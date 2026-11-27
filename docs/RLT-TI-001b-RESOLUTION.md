# RLT-TI-001b — Audit Resolution and Verified Baseline

Revision 1.0 — 2026-11-27. Branch `rlt-ti-001a`, continued from `c3d52f1dcb40b6038ecbe57bec374e230de78cb7`; unmerged, pending independent acceptance review. Independent research by RLT-FRO under the Develop It Yourself methodology; the True Intelligence architecture is the work of **Carina Nicolosi, Harmonic Field Technologies LLC**. This is a proposed collaboration; no author approval is implied for any decision below.

Authorized by the project owner (RLT-TI-001b instructions): register TI-15 and TI-16; update the register and documentation to the verified status of all sixteen obligations; untrack the original PDFs on this branch (history unchanged; removal from main by the owner); harden `.gitignore` and verification; refine RLT-TI-002a without implementing it; propose DIY additions without modifying `rlt-diy`.

---

## 1. Verified baseline

### 1.1 Revisions

| Item | Revision |
|---|---|
| `thinkthoughts/rlt-ti` main | `6600f6a74c5aa818c0435cb1f7b92e82616661b0` (owner removed both PDFs: `c65886a`, `6600f6a`); unchanged by this work |
| Mathematical baseline | `9e85dc57e663f2d4c5c7d5bc6552471c5dae4967` |
| Audit commit (RLT-TI-001a) | `c3d52f1dcb40b6038ecbe57bec374e230de78cb7` |
| Owner commits on this branch | `60de62c` (delete `ssrn-6636339.pdf`), `a671fa2` (delete `1795609168026.pdf`) |
| Resolution commit (RLT-TI-001b) | `ffff21b48a5cf9263103951e3d049a03853e9a8d` (verified clean, §7); evidence recorded in the following commit |
| `thinkthoughts/rlt` (checker) | `0ecc148e80b8f3f5086d25fabc297ffc228346f4`, rustc 1.97.0; unchanged |
| `thinkthoughts/rlt-diy` | `c35127a7e173cbecd6490c8bba80800881e4a6b2`; unchanged |
| Lean / Mathlib | 4.34.1 (`5045d0056413`) / `d13f23b723b8a846827a245b89c10fc7d3f11612` |
| Sources | SSRN 6636339 `b9f90aab…f27dd609` (193,617 B); *Why True Intelligence* `9d6978c9…dedf38d0` (1,302,115 B) |

### 1.2 Counts

| Evidence | Count | Classification |
|---|---|---|
| Lean theorems | **53**: 8 `TI.lean` + 2 `Extensions.lean` (baseline) + 17 `Audit.lean` + 26 `Resolution.lean` | 30 universal theorems, 8 certificate mirrors, 6 counterexamples, 5 algebraic identities, 2 closed numeral facts, 2 definedness hazards |
| Lean definitions | **6** (body hashes pinned) | — |
| Statement status | 56 current, 2 superseded, 1 vacuous (of 59 pinned declarations) | `claims/approved-statements.json` |
| Axioms | every declaration ⊆ {propext, Classical.choice, Quot.sound} | computed by `Lean.collectAxioms` |
| RLT certificates | **4**, ACCEPT at the pinned revision, each with a tampered copy REJECTed | 3 closed instances, 1 universal in one variable |
| Finite exact checks | **8** obligations (TI-02, 03, 04, 05, 09, 12, 13, 14) | finite evidence only |
| Python regression tests | **5** | — |
| Adversarial gate probes | **20**, each with its intended outcome | §6 |
| Physical evidence | **none** | — |

### 1.3 Obligation status (16)

| ID | Title | Source | Lean | RLT | Finite | Software | Physical |
|---|---|---|---|---|---|---|---|
| TI-01 | PLV boundedness | A | within scope | unsupported | — | pending (002c) | pending |
| TI-02 | Convex aggregation | A; N leaves S(t) undefined | within scope | instance | yes | n/a until S defined | pending |
| TI-03 | Sync vs reciprocal coupling | A, N | within scope | unsupported | yes | n/a | pending |
| TI-04 | Threshold margin | A, N | within scope | unsupported | yes | n/a | pending |
| TI-05 | Viability correspondence | A, N | within scope (baseline vacuous, retained) | unsupported | yes | n/a | pending |
| TI-06 | Corrective-energy scaling | A (hypothesis) | n/a | unsupported | — | n/a | pending |
| TI-07 | Twin divergence | A | within scope | unsupported | — | n/a | pending |
| TI-08 | Clock precision | A, N | within scope | unsupported | — | pending (002b) | pending |
| TI-09 | Spectral centroid | A | within scope | instance | yes | n/a | pending |
| TI-10 | Definedness | A | within scope (PLV, window PLV, S_net, lead time) | unsupported | — | pending (002c) | n/a |
| TI-11 | Network synchronization | A, N | within scope | unsupported | — | n/a | pending |
| TI-12 | Lead time (two definitions) | A, N | within scope | instance | yes | n/a | pending |
| TI-13 | Controlled interference | extension; N gate | within scope | instance (∀h) | yes | n/a | pending (004) |
| TI-14 | Error sensitivity | extension | within scope | unsupported | yes | n/a | pending |
| **TI-15** | Node assignment and source attribution before pairwise synchronization | A §12 vs N pp.1, 4 | within scope | unsupported | — | pending (002c) | pending (004) |
| **TI-16** | Pair-specific rhythm comparison | A §§6, 15; N pp.1–3 | within scope | unsupported | — | pending (002c) | pending |

"Within scope" means: proved for the mathematical model and premises recorded in `claims/obligations.json`. The register is validated by `scripts/check_register.py` against the pins, certificates and `check.py`.

---

## 2. Authorized decisions

**TI-15 registered.** Origin: audit A-16. Both source positions are preserved verbatim in the register without reconciliation: April places "externally measurable biomagnetic fields generated by cardiac activity" in the Environment domain (A §12, printed p.7); November assigns the heart's field to the human source, states that one magnetometer records the sum of heart, device and ambient fields, and makes attribution the gate (N printed pp.1, 4).

**TI-16 registered.** Origin: A-17 and A-15. Candidate observables stay distinct: 1:1 PLV, frequency mismatch, harmonic p:q locking, magnitude-squared coherence (with segment count as part of its definition), lag and event-timing intervals. No universal synchronization measure is selected; the choice is decision D-15 for the author.

**Register and documentation.** `claims/obligations.json` (schema v2) carries, per obligation: origin, source locators (source, printed page, PDF page), original claim, checked proposition, added premises, Lean names, RLT proof ids, finite-check flag, six status axes with scope, findings, open items and next milestone. `README.md`, `lean/README.md` and `LEAN-SETUP.md` now state the verified counts, the absence of CI, and the evidence boundaries.

**PDFs untracked.** The owner deleted both root PDFs on main (`c65886a`, `6600f6a`) and on this branch (`60de62c`, `a671fa2`); the resolution commit was replayed onto `a671fa2`, so its own index removal coincides with the owner's. History is unchanged — earlier commits (`936c83b` onward) still contain the files, as authorized. Local copies, manifests, digests and locators are retained.

**Recommitment prevented.** `.gitignore` ignores `*.[pP][dD][fF]` everywhere. `scripts/check_sources.py` fails on any tracked PDF (by extension, any case, or `%PDF-` header), on any tracked file whose digest equals a registered original under any name, and on any registered original that would not be ignored; with `--require-local` it also fails when an original is absent.

---

## 3. Verification hardening

| Requirement | Implementation | Evidence |
|---|---|---|
| Full acceptance requires independent RLT verification at an identified revision; fails closed | `scripts/verify-audit.sh RLT_CHECKOUT` (argument mandatory) → `scripts/check_rlt_certs.py`: pinned revision, clean tree, `cargo build --release --locked` | probes R1, R5 |
| Certificate identities, goals and results pinned; certificates correspond to the registered instances | `rlt/certificates.json`: certificate and goal SHA-256, header fields, written and checked goal, axiom-set and definitions digests, axioms used, verdict; Lean mirror compared structurally with RLT's checked formula; real-valued reading as a separate pinned theorem; tamper probe on every run | probes R2, R3, R4 |
| `-O` probe confirms the intended guard failure | `scripts/check_optimized.py`: exactly one error, in `test_finite_checks`, carrying the guard's message; four other tests ok; `check.py -O` refused at entry; control run 5/5 | probe O1 |
| Tracked unauthorized PDFs fail verification | `scripts/check_sources.py` | probes S1, S2 |
| Statement pinning reviewed | `scripts/lean_gate.py` replaces `pin_statements.py`: coverage enumerated by Lean (`lemma`, attributes and `_root_` included); fully qualified names, unique across files; `axiom`/`opaque` and out-of-namespace declarations rejected; alpha-normalized expression hashes (binder names and metadata removed, so pins are stable across runs and blind to renaming only); definition bodies pinned; the approved file is never written by tooling (`--candidate` writes `.lake/candidate-statements.json`) | probes L1–L8 |
| Approved pins preserved as reviewed acceptance artifacts | `claims/approved-statements.json` with `review_status`, `approved_by`, `generated_with`; gate fails without them | probe L7 |
| Original baseline retained; superseded and vacuous classified | all 10 baseline theorems unchanged and pinned; `margin_not_viability` vacuous → `Audit.sync_margin_positive_outside_safe_set`; `constant_phase_difference` superseded → `Audit.uncoupled_full_lock`; `interference_error_scaled` superseded → `Audit.interference_error_bound` | pins |
| Definedness hazards addressed | option-valued `plvOpt`, `plvWindowOpt`, `snetOpt`, `leadTimeOpt` with exact `none` characterizations; continuous phases yield defined window PLV; hazards kept as classified records | `Resolution.lean` §1 |
| Evidence classes distinguished | pin classes (universal theorem, algebraic identity, closed numeral fact, counterexample, definedness hazard, definition, certificate mirror); finite checks flagged per obligation; RLT `scope` per certificate; physical axis never passed without an evidence register | `check_register.py`, probe G2 |
| Dependencies reproducible | `scripts/check_manifest.py`: every Lake package at its manifest revision; Lean equals `lean-toolchain` | gate step 2 |
| Extension modules importable (A-25) | `lean_lib TIAudit` (Extensions, Audit, Resolution) | `lake build TIAudit` |

---

## 4. Scientific extensions (formalized in `lean/Resolution.lean`)

**TI-15 — source identity versus sensor identity.** `mixed_channel_self_lock`: a channel registered to the environment node that carries the cardiac source plus an ambient source of weight 0 has phasor-normalized PLV exactly 1 against the cardiac channel, for every ambient phase sequence. Node role (sensor identity) therefore leaves source identity open; pairwise synchronization between node channels compares sources only after attribution. Mixed observations are modelled linearly as readings = A·sources (linear superposition, N p.1).

**TI-16 — mismatch, window and 1:1 PLV.** For a phase difference advancing by δ per sample over n samples (constant frequency mismatch):
- `plv_linear_mismatch`: PLV = |e^{inδ} − 1| / (n·|e^{iδ} − 1|) exactly (when e^{iδ} ≠ 1);
- `plv_linear_mismatch_le`: PLV ≤ 2 / (n·|e^{iδ} − 1|), so it decays as 1/n with window length;
- `plv_linear_mismatch_whole_cycles`: PLV = 0 over a whole number of mismatch cycles;
- `harmonic_lock`: rhythms with p·ω₁ = q·ω₂ have p:q PLV exactly 1 — the same pair can show 1:1 PLV 0 and p:q PLV 1.
With `msc_single_segment_is_one` (audit), these show that the observable must be specified per pair.

**A-14 — identifiability.**
- `attribution_identifiable_iff`: linear attribution is identifiable exactly when the observation map has trivial kernel.
- `rank_deficient_nonidentifiable`: each nonzero kernel direction yields two distinct source configurations with identical readings (the heart-locked current and passive sum results are instances).
- `reference_resolves_iff`: adding a reference measurement B makes attribution identifiable exactly when ker A ∩ ker B = 0; `reference_separates`: a reference that sees a direction A misses separates the two configurations.
- `excitation_design_identifies`: samples with (cardiac reference, device current) = (0,0), (0,1), (1,0) determine (β, k, b); `excitation_two_currents_identify_k`: two samples at equal cardiac value and distinct currents determine k.

**Unresolved experimental assumptions (preserved).** Linear superposition with time-invariant coefficients over the excitation interval; invariance of cardiac gain and ambient field across excitation conditions; exact knowledge of the injected current; physical availability of samples at a fixed cardiac reference value; three-axis coupling, geometry and motion dependence; reference-sensor placement that actually sees the missing direction; noise and conditioning, which identifiability alone leaves open (TI-14 bounds only the two-sample case).

---

## 5. Resolution of the 28 audit findings

Acceptance status values: **Resolved** (ready for acceptance review) · **Resolved within scope** (mathematics done; stated physical or modelling assumptions remain) · **Deferred — owner** · **Deferred — author** · **Open — physical**.

| ID | Sev. | Resolution or deferral | Supporting evidence | Remaining assumptions | Acceptance status | Responsible milestone |
|---|---|---|---|---|---|---|
| A-01 | High | Owner removed both PDFs from main and branch; any-case ignore rule; source gate fails on tracked PDFs or originals under any name | owner commits `c65886a`/`6600f6a` (main), `60de62c`/`a671fa2` (branch); `.gitignore`; `check_sources.py`; probes S1–S4 | Files remain in history before the deletions (no rewrite, as authorized); redistribution terms with SSRN and the author unconfirmed | Resolved | Owner (redistribution terms) |
| A-02 | High | Lean gate: Lean-enumerated coverage, alpha-normalized statement and body hashes, reviewed approved file | `lean_gate.py`; `claims/approved-statements.json`; probes L1–L8 | Review of each pinned statement's fidelity to its source remains human judgment | Resolved | RLT-TI-001b review |
| A-03 | Medium | Guard in `checks()`; probe requires the exact guard error | `check_optimized.py`; probe O1 | — | Resolved | — |
| A-04 | Medium | Sampled and window bounds; option-valued versions | `plvDisc_bounds`, `plv_window_le_one`, `plvOpt_bounds` | Phase extraction unformalized | Resolved within scope | RLT-TI-002c |
| A-05 | Medium | Masking counterexample, positive-weight characterization, RLT instance; per-pair reporting recommended in register | `zero_weight_masks`, `full_sync_of_pos_weights`, `TI001a.TI02…` | Weight choice belongs to the undefined S(t) | Resolved within scope | RLT-TI-006 |
| A-06 | Medium | Baseline vacuous statement retained and classified; model-connected replacement | `margin_not_viability_is_trivial`, `sync_margin_positive_outside_safe_set`; pin status `vacuous` | — | Resolved | — |
| A-07 | Medium | Option-valued PLV, window PLV, S_net, lead time with exact definedness theorems | `Resolution.lean` §1 | f_c, λ_u, coherence and Hilbert-phase definedness open | Resolved within scope | RLT-TI-002c |
| A-08 | Medium | Full bound proved | `interference_error_bound` | Exact inputs, invariant intercept | Resolved within scope | RLT-TI-003/004 |
| A-09 | Medium | Uncoupled full lock proved; baseline identity superseded | `uncoupled_full_lock` | Coupling is experimental | Resolved within scope | RLT-TI-006 |
| A-10 | Medium | Offset invariance proved; independent timing reference required in 002a/b spec | `plvDisc_offset_invariant`; spec §9 | Delay/drift calibration procedure (D-7, D-8) | Resolved within scope | RLT-TI-002b |
| A-11 | Low | S_crit ∈ (0,1] recorded as TI-04 premise | `margin_vacuous_below_range`; register | Preregistration | Resolved | RLT-TI-006 |
| A-12 | Low | Counterexample in Lean | `divergence_decreases` | Empirical tendency untested | Resolved within scope | Author review |
| A-13 | Low | Average bound; S_net undefined for N < 2 | `average_bounds`, `snetOpt_none_iff` | Normalizer = 1/#pairs unproved; system phase undefined | Resolved within scope | RLT-TI-006 |
| A-14 | High | Identifiability characterized; rank deficiency, reference measurements and excitation designs proved | `Resolution.lean` §3 | §4 assumptions | Resolved within scope; **Open — physical** | RLT-TI-003/004 |
| A-15 | Medium | Single-segment MSC degeneracy; coherence kept as distinct candidate under TI-16 | `msc_single_segment_is_one`; TI-16 | Segment count and window as part of the definition (D-15) | Resolved within scope | RLT-TI-006 |
| A-16 | High | TI-15 registered with both versions preserved; mixed-source theorem | `mixed_channel_self_lock`; register TI-15 | Mixing coefficients and geometry | Resolved within scope; **Open — physical** | RLT-TI-004 |
| A-17 | High | TI-16 registered; mismatch-window formula, decay, whole-cycle zero, harmonic lock | `plv_linear_mismatch*`, `harmonic_lock` | Per-pair measure choice | Resolved within scope; **Deferred — author** (D-15) | RLT-TI-006 |
| A-18 | Medium | Recorded in TI-09 open items | register TI-09 | Unit normalization of mean PSD; estimator choice | **Deferred — author** | RLT-TI-006 |
| A-19 | Medium | Domain M_s > 0 recorded as TI-06 premise | register TI-06 | Burden measure, units, constant | **Deferred — author** | RLT-TI-006 |
| A-20 | Medium | November lead time with censoring (`none`); both definitions registered separately | `leadTimeOpt_*`; register TI-12 | Preregistration, false alarms, trial statistics | Resolved within scope | RLT-TI-006 |
| A-21 | Medium | Register, README, lean/README, LEAN-SETUP updated; CI absence stated; register gate | `check_register.py`; probes G1, G2 | — | Resolved | — |
| A-22 | Medium | Register schema v2 with integration-contract fields and November locators | `claims/obligations.json` | — | Resolved | — |
| A-23 | Low | November registered; companions listed as unregistered | `sources/why-true-intelligence.json` | Three companion documents unsupplied | Resolved; companions **Deferred — author** | On supply |
| A-24 | Low | Website wording left unchanged (deployed website out of scope); suggested wording in audit | audit A-24 | — | **Deferred — owner** | Website update |
| A-25 | Low | `lean_lib TIAudit` | `lakefile.toml`; `lake build TIAudit` | — | Resolved | — |
| A-26 | Low | Manifest gate; Mathlib cache trust documented | `check_manifest.py`; `LEAN-SETUP.md` | `cache.mathlib.org` trusted; no source build | Resolved within scope | Optional source build |
| A-27 | Medium | Recorded as a claim outside formalization (TI-07 open items) | register TI-07 | — | **Deferred — author** | Author review |
| A-28 | Low | Finite checks recorded as finite evidence per obligation; literal-arithmetic assertions documented | register `finite_check`; this table | Assertions themselves unchanged | Resolved | — |

Tally: **10 Resolved** (A-01, A-02, A-03, A-06, A-11, A-21, A-22, A-23, A-25, A-28); **14 Resolved within scope** (A-04, A-05, A-07, A-08, A-09, A-10, A-12, A-13, A-14, A-15, A-16, A-17, A-20, A-26), of which A-14 and A-16 remain open for physical validation and A-17's measure choice rests with the author; **4 Deferred** (A-18, A-19, A-27 to the author; A-24 to the owner).

---

## 6. Adversarial probe results

`python3 scripts/probe_gates.py RLT_CHECKOUT` — each probe mutates a copy of the repository and requires the intended exit and message. Full results: `evidence/RLT-TI-001b-probes.json`.

| Probe | Mutation | Gate | Expected | Exit | Intended outcome | Message |
|---|---|---|---|---|---|---|
| L1 | baseline statement weakened (margin_positive → `0 < s-c ∨ True`) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.margin_positive: STATEMENT CHANGED` |
| L2 | unpinned `lemma` added (declaration keyword invisible to a `^theorem` regex) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.extra_fact: declared but not pinned (theorem coverage incomplete)` |
| L3 | `axiom` declared inside the namespace | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.Resolution.cheat: unapproved declaration kind axiom` |
| L4 | theorem outside the RLT.TI namespace (`_root_`) | `lean_gate.py` | fail | 1 | yes | `FAIL stray: outside the RLT.TI namespace` |
| L5 | definition body changed while all proofs still compile (leadTimeOpt adds `+ 0`) | `lean_gate.py` | fail | 1 | yes | `FAIL RLT.TI.Resolution.leadTimeOpt: DEFINITION BODY CHANGED` |
| L6 | `sorry` in a pinned theorem | `lean_gate.py` | fail | 1 | yes | `FAIL elaboration of lean/Resolution.lean:` |
| L7 | approved pin file stripped of review metadata | `lean_gate.py` | fail | 1 | yes | `FAIL approved file lacks metadata field review_status` |
| L8 | control: bound variables renamed only (alpha-equivalent statement) | `lean_gate.py` | pass | 0 | yes | `Lean gate passed: 53 theorems, 6 definitions; per file {'lean/TI.lean': 8, 'lean/Extensions.lean': 2, 'lean/Au` |
| R1 | pinned RLT revision differs from the checkout | `check_rlt_certs.py` | fail | 1 | yes | `FAIL RLT revision 0ecc148e80b8f3f5086d25fabc297ffc228346f4 differs from pinned 0000000000000000000000000000000` |
| R2 | certificate bytes altered (comment appended) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI02.zero_weight_masking: certificate SHA-256 differs from pin` |
| R3 | unregistered certificate present | `check_rlt_certs.py` | fail | 1 | yes | `FAIL certificate files differ from registry: extra={'rlt/certificates/extra.rlt'} missing=set()` |
| R4 | Lean mirror swapped to a different formula (TI-09 → TI-02 mirror) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL TI001a.TI09.centroid_not_peak: RLT goal and Lean mirror differ structurally` |
| R5 | checker missing (no RLT checkout argument) | `check_rlt_certs.py` | fail | 1 | yes | `FAIL usage: check_rlt_certs.py RLT_CHECKOUT (the checker is required)` |
| S1 | registered original tracked under an innocuous name | `check_sources.py` | fail | 1 | yes | `FAIL tracked file notes.bin has the digest of registered original ssrn-6636339.pdf` |
| S2 | upper-case PDF force-added | `check_sources.py` | fail | 1 | yes | `FAIL tracked PDF Copy.PDF (redistribution permission not established)` |
| S3 | local original absent under --require-local | `check_sources.py` | fail | 1 | yes | `FAIL sources/1795609168026.pdf not present locally` |
| S4 | local original altered by one byte | `check_sources.py` | fail | 1 | yes | `FAIL sources/ssrn-6636339.pdf: 193617 bytes, sha256 545c449c2b2a01b42eddef91dbdc9e3f0c027ae75655b3ccc6ed951932` |
| O1 | fail-closed guard removed from check.py | `check_optimized.py` | fail | 1 | yes | `FAIL unittest passed under python -O` |
| G1 | register lists a theorem the pins do not attribute to it | `check_register.py` | fail | 1 | yes | `FAIL TI-06: lean list ['RLT.TI.convex_bound'] != pins citing it []` |
| G2 | register claims physical validation | `check_register.py` | fail | 1 | yes | `FAIL TI-01: physical axis passed without an evidence register` |

20/20 probes produced the intended outcome (identical outcomes in the development run and the clean run, §7).

---

## 7. Clean-checkout reproduction

Run on 2026-11-27 (10:22–10:36 UTC) in a new directory, from GitHub, with no reused `.lake` or build output. Full log: `evidence/RLT-TI-001b-clean-run.txt`; probe results: `evidence/RLT-TI-001b-probes.json`.

```sh
git clone --branch rlt-ti-001a https://github.com/thinkthoughts/rlt-ti      # HEAD ffff21b48a5cf9263103951e3d049a03853e9a8d
git clone https://github.com/thinkthoughts/rlt && git -C rlt checkout 0ecc148e80b8f3f5086d25fabc297ffc228346f4
cp <locally supplied originals> rlt-ti/sources/                              # git status clean; 0 tracked PDFs
cd rlt-ti && lake exe cache get
bash scripts/verify-audit.sh ../rlt                                          # exit 0, 704 s
```

Toolchain: Lean 4.34.1, Python 3.13.18, rustc 1.97.0 (RLT `rust-toolchain.toml`). The Mathlib `.olean` files were unpacked from the local Mathlib cache, which holds the artifacts downloaded from `cache.mathlib.org` earlier in this session; the project and its `.lake` directory were new.

| Step | Gate | Result |
|---|---|---|
| 1 | `check_sources.py --require-local` | both originals PASS (size, SHA-256); no tracked PDF or original |
| 2 | `check_manifest.py` | 9 packages at manifest revisions; Lean 4.34.1 |
| 3 | `verify-lean.sh` (unchanged baseline) | `Axiom policy passed for 10 theorems` |
| 4 | `check_audit_axioms.py` | `Audit axiom policy passed for 17 theorems` |
| 5 | `lake build TIAudit` | build completed (8,927 jobs) |
| 6 | `lean_gate.py --check` | 53 theorems, 6 definitions; per file 8 / 2 / 17 / 26; axioms within the three standard; all statements match approved pins |
| 7 | `check_rlt_certs.py ../rlt` | 4 certificates ACCEPT at `0ecc148`; mirrors structurally equal; 4 tampered copies REJECT |
| 8 | `check.py --source …`, unittest | source PASS; finite checks PASS (8 obligations); 5 tests OK |
| 9 | `check_optimized.py` | intended guard failure under `-O`; control 5/5 |
| 10 | `check_register.py` | 16 obligations; Lean within scope 15/16; RLT instances 4/16; finite 8/16; physical 0/16 |
| 11 | `probe_gates.py` | **20/20** intended outcomes |

Final line: `ACCEPTANCE SUITE PASSED`.

The commit that adds this evidence changes only `evidence/` and this document; every verified file is byte-identical to `ffff21b` (check with `git diff --stat ffff21b HEAD`).

---

## 8. RLT-TI-002a specification refinement

Revision 0.2 of `docs/RLT-TI-002a-SPEC.md` separates received bytes (`received_id`), ingest events (hash-chained, one per delivery), parse outcomes, canonical validated packages (`package_id`) and derived records; retains rejected and malformed deliveries without requiring canonicalization; distinguishes `duplicate_delivery`, `duplicate_package` and `conflict`; separates prevention of modification from tamper evidence; adds session commitments retained outside the store; requires explicit registry and calibration version hashes in every dependent record; and traces all eleven source-defined fields through every layer. D-6 (vector encoding) and D-11 (hold limit) are provisional engineering proposals pending author review. No measurement software was written.

## 9. Develop It Yourself

`docs/RLT-DIY-001-PROPOSALS.md` proposes P-1 … P-9 as additions to RLT-DIY-001: statement identity versus theorem-name identity; proposition classification; independent certificate-to-claim correspondence; versioned source specifications; source redistribution controls; original measurement identity versus normalized representation; explicit undefined and unresolved outcomes; fail-closed gates with intended-failure probes; records validated against verification. `thinkthoughts/rlt-diy` is unchanged.

## 10. Remaining blockers and readiness

Blockers for merging (outside this branch's authority):
1. **Independent reviewer:** confirm `claims/approved-statements.json` (statement fidelity and classifications) and `rlt/certificates.json` (readings), and set `review_status` / `approved_by`.

Items that do not block acceptance of this branch but block later milestones: author decisions D-6, D-11, D-15 and the open November definitions (S(t), S_crit, events); physical validation (attribution bench, timing reference); CI.

**Readiness:** the branch is **ready for independent acceptance review**: the full suite passes from a clean checkout with locally supplied PDFs (§7), every finding has a recorded resolution or deferral, and every gate fails closed under its probe.

*Leading specifications admit trailing generalizations.*
