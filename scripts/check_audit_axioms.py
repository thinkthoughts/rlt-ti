"""RLT-TI-001a: fail closed on missing, duplicate or unapproved axiom reports for lean/Audit.lean.

Expected names are read from the `theorem` declarations in lean/Audit.lean itself, so
adding a theorem without a `#print axioms` report fails this check.
"""
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
allowed = {"propext", "Classical.choice", "Quot.sound"}
expected = set(re.findall(r"^theorem (\w+)", (ROOT / "lean/Audit.lean").read_text(), re.M))
text = Path(sys.argv[1]).read_text()
reports = {}
for m in re.finditer(r"'RLT\.TI\.Audit\.(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text):
    if m[1] in reports:
        raise SystemExit(f"Duplicate report: {m[1]}")
    reports[m[1]] = {a.strip() for a in (m[2] or '').split(',') if a.strip()}
if set(reports) != expected:
    raise SystemExit(f"Report mismatch: missing={expected-set(reports)}, extra={set(reports)-expected}")
for name, axioms in reports.items():
    if axioms - allowed:
        raise SystemExit(f"Unapproved axioms for {name}: {axioms-allowed}")
print(f"Audit axiom policy passed for {len(reports)} theorems")
