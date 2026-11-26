# Candidate Lean layer — not yet checked

Run from a configured Mathlib project with a pinned Lean toolchain and Mathlib commit:

    lake env lean /absolute/path/to/lean/TI.lean

Record the exact toolchain, Mathlib commit, command, output, exit code, and axiom reports before marking any obligation kernel-checked. No toolchain pin is guessed here; use the installed project's verified compatible pair and commit its lockfile. The file contains eight candidate statements; TI-03 and TI-05 are only algebraic/abstract subclaims, not full physical or continuous-time results. TI-01 remains pending. TI-09 is a discrete example only. TI-13 proves the coupling formula, not yet the full error bound. No RLT certificates are included. Do not merge before review.
