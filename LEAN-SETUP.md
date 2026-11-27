# Lean setup

Lean 4.34.1 and Mathlib commit `d13f23b723b8a846827a245b89c10fc7d3f11612` (tag v4.34.1); transitive dependencies are pinned by the committed `lake-manifest.json`, and `scripts/check_manifest.py` confirms every checkout matches it.

```sh
lake exe cache get          # prebuilt Mathlib from cache.mathlib.org (trusted download)
bash scripts/verify-lean.sh # baseline: 10 theorems, axiom policy
lake build TIAudit          # Extensions, Audit, Resolution, Acceptance
python3 scripts/lean_gate.py --check
```

Technical verification: `bash scripts/verify-audit.sh RLT_CHECKOUT`; release acceptance: `bash scripts/verify-release.sh RLT_CHECKOUT` (see README). Continuous integration is currently absent: acceptance runs are reproduced locally and recorded under `evidence/`. Building Mathlib from source instead of the cache removes the cache from the trusted base at a large CPU cost.

Do not commit `.lake/`. Original PDFs stay outside Git.
