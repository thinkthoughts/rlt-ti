"""Fail closed on missing, unexpected, or unapproved axiom reports."""
import re
import sys
from pathlib import Path
expected = {"convex_bound", "signed_weight_counterexample", "constant_phase_difference", "margin_positive", "margin_not_viability", "centroid_not_peak", "lead_time_positive", "interference_unique", "interference_error_scaled", "relative_phase_error"}
allowed = {"propext", "Classical.choice", "Quot.sound"}
text = Path(sys.argv[1]).read_text()
reports = {}
for m in re.finditer(r"'RLT\.TI\.(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text):
    name = m[1]
    if name in reports:
        raise SystemExit(f"Duplicate report: {name}")
    reports[name] = {a.strip() for a in (m[2] or '').split(',') if a.strip()}
if set(reports) != expected:
    raise SystemExit(f"Report mismatch: missing={expected-set(reports)}, extra={set(reports)-expected}")
for name, axioms in reports.items():
    if axioms - allowed:
        raise SystemExit(f"Unapproved axioms for {name}: {axioms-allowed}")
print(f"Axiom policy passed for {len(reports)} theorems")
