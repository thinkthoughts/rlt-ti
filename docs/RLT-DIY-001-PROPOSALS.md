# Proposed additions to RLT-DIY-001 (from the TI pilot)

Revision 0.1 — 2026-11-27, RLT-TI-001b. Proposals for `thinkthoughts/rlt-diy` (`methodology/DIY-001.md` at `c35127a7e173cbecd6490c8bba80800881e4a6b2`). The DIY repository is unchanged; each proposal cites the TI evidence that motivated it and the place it would extend.

Each proposal is written as a rule a project can adopt, with a test that shows the rule is enforced.

## P-1 Statement identity, not theorem-name identity
*Extends workflow step 6 (independent audit) and the integration contract.*

A checker that confirms a theorem *name* and its axioms accepts any statement under that name. Adopt: every proof artifact is accepted by the identity of its **statement** — an alpha-normalized hash of the elaborated type (and of the body, for definitions) — compared against an approved pin file. The approved file is an acceptance artifact edited only by a reviewer; tooling writes candidates, never approvals. Coverage is enumerated by the proof assistant itself, so a declaration form a text search misses (`lemma`, attributes, `_root_`) is still covered.
*Test:* a weakened statement under an unchanged name fails; a renamed bound variable passes. *Evidence:* TI audit A-02; probes L1, L2, L8.

## P-2 Classify every proposition
*Extends layer 3 (proved relationship).*

Label each formal statement as universal theorem, algebraic identity, closed numeral fact, counterexample, definedness hazard, definition or certificate mirror, and as current, superseded or vacuous. Retain superseded and vacuous baseline statements as records, each pointing to its replacement. Prove vacuity explicitly (statement ↔ True) when it is found.
*Evidence:* A-06, A-24; 10 of 27 audit-time statements were numeral facts or identities.

## P-3 Independent certificate-to-claim correspondence
*Extends the integration contract (RLT layer).*

A certificate from a second checker counts only when (a) the checker revision is pinned and the run fails closed without it; (b) certificate and goal bytes are pinned; (c) the checker's own report of the proved formula, axioms and verdict matches the registry; (d) a mirror statement in the primary proof assistant is structurally compared with the certificate's formula; (e) the step from the certified instance to the scientific claim is written as a reviewed `reading` and never inferred; and (f) a tampered copy is rejected in every run.
*Evidence:* RLT-TI-001b `rlt/certificates.json`; probes R1–R5.

## P-4 Versioned source specifications
*Extends workflow steps 1–2.*

Register each version of an author's specification separately (identity, digest, page convention, locators), keep a version-difference table that labels each change as refinement, retraction, new definition or open definition, and register obligations against the version(s) that state them. When versions disagree, record both (for example TI-15: the heart's field in the Environment node in April, in the human source in November) and leave reconciliation to the author.
*Evidence:* audit §1.4; TI-02, TI-12, TI-15.

## P-5 Source redistribution controls
*Extends workflow step 1.*

Keep originals out of version control by default with an any-case PDF ignore rule, and run a source gate that fails on any tracked PDF, any tracked file carrying a registered original's digest under any name, and any registered original that would not be ignored. Acceptance runs require local originals and verify them by size and digest. History rewriting is an owner decision recorded separately.
*Evidence:* A-01; probes S1–S4.

## P-6 Original measurement identity versus normalized representation
*Extends layer 4 (physical record).*

Store what arrived (received bytes, identity = digest of the bytes) separately from what was measured (canonical validated package, identity = digest of a canonical encoding), with every delivery recorded as an event. Retain rejected and malformed deliveries without requiring them to parse. Separate prevention of modification (interface and storage permissions) from tamper evidence (content addressing, hash-chained events, session commitments), and retain commitments independently of the store. Reference every registry and calibration record by version hash.
*Evidence:* RLT-TI-002a revision 0.2.

## P-7 Explicit undefined and unresolved outcomes
*Extends workflow step 3 (definedness).*

Model a quantity that can be undefined as option-valued (`none` distinct from 0) in both the formalization and the software, and prove the exact definedness condition. Proof assistants with total functions give undefined expressions a value (Lean: non-integrable integrals and division by zero give 0), so bounds proved for the total version can be satisfied by those values. Measurement outcomes such as source attribution include `unresolved` as a first-class result.
*Evidence:* A-07; Lean `plvOpt`, `plvWindowOpt`, `snetOpt`, `leadTimeOpt`.

## P-8 Verification gates that fail closed
*Extends workflow step 6.*

Each gate fails when its own mechanism is missing or disabled: an absent external checker, an absent source file, assertions disabled by optimization, an unpinned declaration, an unregistered certificate. A probe that checks a gate requires the **intended** failure message, never any nonzero exit, and includes a control probe that must pass. Probes run on a copy and leave the working tree unchanged.
*Evidence:* A-03; `scripts/check_optimized.py`; `scripts/probe_gates.py` (20 probes).

## P-9 Records generated from verification
*Extends the integration contract.*

Status in registers and READMEs is checked against the verification artifacts by a gate (Lean names, certificates, finite-check coverage, physical axis), so a status claim cannot drift from the evidence.
*Evidence:* A-21, A-22; `scripts/check_register.py`.

## Layer placement

| Belongs in | Content |
|---|---|
| `rlt-ti` | TI mathematics, pins, certificates, measurement specification and software |
| `rlt-diy` | P-1 … P-9 as methodology and templates (pin file, certificate registry, source gate, probe harness) |
| `rlt` | general proof infrastructure: an ordered-field sort, induction, finite sums (audit §6.3), each as a separately reviewed proposal |

## Additions from RLT-TI-001c

### P-10 Technical verification is separate from release acceptance
*Extends workflow step 6 and the integration contract.*

Technical gates may pass while review is pending; they report the review state without deciding it. A separate release gate requires an explicit approved status and a separately recorded independent review whose record binds the exact SHA-256 of every reviewed artifact, so any later change invalidates the release. The proposers' identities are recorded and excluded as reviewers, and tooling never writes a review. Probes confirm the refusals, with one fixture-based control in a throwaway copy.
*Evidence:* RLT-TI-001c B-01; `scripts/check_release.py`; probes A1–A7.

### P-11 Registered source inventory
*Extends P-1.*

The set of proof sources checked is itself registered and compared exactly with the files on disk (excluding dependencies and build output) and with the build configuration's roots. A new source file fails the gate until it is registered.
*Evidence:* B-02; probes I1–I3.

### P-12 Human-readable statements are verified, not trusted
*Extends P-1 and P-3.*

Recorded statement text must equal what the proof assistant prints for the pinned expression in the same run. Cross-checker correspondence uses freshly elaborated statements, never recorded text, and checks the number system of each mirror (ℕ instance) and reading (ℝ).
*Evidence:* B-03; probes T1–T3.
