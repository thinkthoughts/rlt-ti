# RLT-TI-001a — candidate build infrastructure

Overlay this archive in the repository root; it does not overwrite the existing TI.lean or README. Use a review branch. Lean 4.34.1 and Mathlib commit d13f23b723b8a846827a245b89c10fc7d3f11612 (v4.34.1) are selected to match the existing RLT research toolchain.

With Elan installed:

```sh
lake update
lake exe cache get
bash scripts/verify-lean.sh
python3 check.py
python3 -m unittest discover -s tests -v
```

Commit the generated lake-manifest.json after checking the resolved revisions. Do not commit .lake/ (add it to your existing .gitignore). The initial CI resolution is provisional until that manifest is committed. CI checks the eight existing theorems plus two candidate algebraic extensions. The axiom checker fails on absent reports or any axiom beyond propext, Classical.choice and Quot.sound. Actions and Elan installer are version-tagged or upstream bootstrap references, not immutable supply-chain pins.

Status: candidate configuration and proofs only; Lean/Lake are unavailable in the packaging environment. No compilation or RLT certificate is claimed. TI-01 PLV integration, TI-08 jitter bounds and TI-14 absolute error inequality remain open; the extensions provide only algebraic identities. Do not merge until compilation, source correspondence and independent audit pass. The original PDF is not included.
