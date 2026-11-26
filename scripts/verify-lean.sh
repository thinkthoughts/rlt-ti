#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .lake
lake build TI
{
  lake env lean -DwarningAsError=true lean/TI.lean
  lake env lean -DwarningAsError=true lean/Extensions.lean
} 2>&1 | tee .lake/ti-axioms.log
python3 scripts/check_axioms.py .lake/ti-axioms.log
