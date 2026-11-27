# rlt-ti
Independent verification of Carina Nicolosi's True Intelligence (TI) architecture — the first proposed pilot of RLT-FRO's Develop It Yourself (DIY) methodology. Independent research and a proposed collaboration; the TI architecture is the author's.

Milestone: **RLT-TI-001c** — acceptance corrections on branch `rlt-ti-001a`. Technical verification passes; release acceptance awaits independent review.

- [Audit RLT-TI-001a](docs/RLT-TI-001a-AUDIT.md) · [Resolution RLT-TI-001b](docs/RLT-TI-001b-RESOLUTION.md) · [Acceptance corrections RLT-TI-001c](docs/RLT-TI-001c-ACCEPTANCE.md)
- [Research specification RLT-TI-001](docs/RLT-TI-001.md) · [Measurement specification RLT-TI-002a (draft)](docs/RLT-TI-002a-SPEC.md)
- [Obligation register (16 obligations, six status axes)](claims/obligations.json)
- [Lean statement pins (review pending)](claims/statement-pins.json) · [Lean source inventory](claims/lean-sources.json) · [RLT certificate registry](rlt/certificates.json)
- [Source manifests](sources/) · [DIY methodology proposals](docs/RLT-DIY-001-PROPOSALS.md)

## Verified state

| Evidence | Count | Gate |
|---|---|---|
| Lean theorems (Lean 4.34.1, Mathlib `d13f23b`) | 63 (10 baseline, 17 audit, 26 resolution, 10 acceptance) and 7 definitions; axioms ⊆ {propext, Classical.choice, Quot.sound} | `scripts/verify-lean.sh`, `scripts/lean_gate.py` |
| RLT kernel certificates (rlt `0ecc148`) | 4 ℕ instances | `scripts/check_rlt_certs.py` |
| Finite exact checks | 8 obligations | `check.py` |
| Python regression tests | 5 | `tests/` |
| Physical evidence | none | — |

Every Lean statement is pinned and classified (universal theorem, algebraic identity, closed numeral fact, counterexample, definedness hazard, definition, certificate mirror; status current, superseded or vacuous). A finite check or a counterexample is evidence for the stated case only.

## Reproduce

Requires elan, Python 3.8+ (standard library), git, and Rust via rustup for RLT. Place the two original PDFs (see `sources/*.json`) in `sources/` locally; Git ignores every PDF and the source gate fails if one is tracked.

```sh
lake exe cache get
git clone https://github.com/thinkthoughts/rlt ../rlt && git -C ../rlt checkout 0ecc148e80b8f3f5086d25fabc297ffc228346f4
bash scripts/verify-audit.sh ../rlt     # technical verification
bash scripts/verify-release.sh ../rlt   # release acceptance: also requires an independent review record
```

[RLT](https://github.com/thinkthoughts/rlt) remains unchanged. No physical, wearable or clinical validation is claimed.
