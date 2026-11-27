#!/usr/bin/env bash
# RLT-TI-001c release acceptance: full technical verification, then the
# independent-review gate, which must pass. Usage: bash scripts/verify-release.sh RLT_CHECKOUT
set -euo pipefail
cd "$(dirname "$0")/.."
bash scripts/verify-audit.sh "$@"
echo; echo "== Release acceptance (independent review)"
python3 scripts/check_release.py
echo "RELEASE ACCEPTANCE PASSED"
