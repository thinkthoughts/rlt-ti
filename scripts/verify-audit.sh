#!/usr/bin/env bash
# RLT-TI-001a audit verification. Runs the unchanged baseline acceptance script first,
# then the audit additions. Usage: bash scripts/verify-audit.sh [RLT_CHECKOUT]
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/verify-lean.sh
lake env lean -DwarningAsError=true lean/Audit.lean 2>&1 | tee .lake/ti-audit-axioms.log
python3 scripts/check_audit_axioms.py .lake/ti-audit-axioms.log
python3 scripts/pin_statements.py --check
python3 check.py
python3 -m unittest discover -s tests -v
if python3 -O -m unittest discover -s tests >/dev/null 2>&1; then
  echo "FAIL: tests passed with assertions disabled"; exit 1
else
  echo "PASS: tests refuse to pass under python -O"
fi
python3 scripts/check_sources.py
if [ "${1:-}" != "" ]; then
  for f in rlt/certificates/*.rlt; do
    (cd "$1" && target/release/rlt check "$OLDPWD/$f" >/dev/null) && echo "RLT ACCEPT $(basename "$f")"
  done
fi
