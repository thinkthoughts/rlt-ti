#!/usr/bin/env bash
# RLT-TI-001b full acceptance suite. Fails closed at the first failing gate.
#   bash scripts/verify-audit.sh RLT_CHECKOUT
# RLT_CHECKOUT: a clean checkout of thinkthoughts/rlt at the revision pinned in
# rlt/certificates.json. Independent RLT verification is required, never optional.
# Original PDFs must be present locally in sources/ (never tracked).
set -euo pipefail
cd "$(dirname "$0")/.."
if [ $# -ne 1 ]; then
  echo "FAIL usage: scripts/verify-audit.sh RLT_CHECKOUT (independent RLT verification is required)"; exit 1
fi
RLT="$(cd "$1" && pwd)"
step() { echo; echo "== $*"; }
step "1. Source identity and redistribution";   python3 scripts/check_sources.py --require-local
step "2. Toolchain and dependency manifest";     python3 scripts/check_manifest.py
step "3. Baseline acceptance (unchanged script)"; bash scripts/verify-lean.sh
step "4. Audit axiom reports"
lake env lean -DwarningAsError=true lean/Audit.lean > .lake/ti-audit-axioms.log 2>&1
python3 scripts/check_audit_axioms.py .lake/ti-audit-axioms.log
step "5. Library build (TIAudit)";               lake build TIAudit 2>&1 | tail -1
step "6. Lean statement gate";                   python3 scripts/lean_gate.py --check
step "7. Independent RLT certificates";          python3 scripts/check_rlt_certs.py "$RLT"
step "8. Finite checks and regression tests"
python3 check.py --source sources/ssrn-6636339.pdf
python3 -m unittest discover -s tests -v
step "9. Optimized-mode probe";                  python3 scripts/check_optimized.py
step "10. Obligation register";                  python3 scripts/check_register.py
step "11. Adversarial gate probes";              python3 scripts/probe_gates.py "$RLT" --json .lake/probe-results.json
echo; echo "ACCEPTANCE SUITE PASSED"
