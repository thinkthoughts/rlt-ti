# Lean layer

| File | Library | Content |
|---|---|---|
| `TI.lean` | `TI` | 8 baseline theorems (RLT-TI-001) |
| `Extensions.lean` | `TIAudit` | 2 baseline theorems |
| `Audit.lean` | `TIAudit` | 17 audit theorems, 1 definition (RLT-TI-001a) |
| `Resolution.lean` | `TIAudit` | 26 resolution theorems, 5 definitions (RLT-TI-001b) |

Toolchain: Lean 4.34.1; Mathlib `d13f23b723b8a846827a245b89c10fc7d3f11612` (`lake-manifest.json`).

`scripts/verify-lean.sh` is the unchanged baseline acceptance script. `scripts/lean_gate.py --check` enumerates every declaration through Lean itself, rejects `axiom`/`opaque` declarations, names outside `RLT.TI`, and axioms beyond `propext`, `Classical.choice`, `Quot.sound`, and compares each statement (alpha-normalized expression hash) and each definition body with `claims/approved-statements.json`. Changing a statement requires a reviewed edit of that file.

Baseline statements are retained unchanged. `margin_not_viability` is classified **vacuous** (proved equivalent to `True` in `Audit.lean`); `constant_phase_difference` and `interference_error_scaled` are **superseded** for their obligations. Each theorem is a statement about its mathematical model only.
