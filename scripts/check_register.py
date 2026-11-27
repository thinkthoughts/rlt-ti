#!/usr/bin/env python3
"""RLT-TI-001b: obligation register consistency gate (fails closed).

Checks claims/obligations.json against the other acceptance artifacts:
  * exactly TI-01 … TI-16, unique, each with all six status axes from the vocabulary;
  * Lean names listed for an obligation are exactly the approved pins that cite it;
  * RLT proof ids listed are exactly the registered certificates for it;
  * lean axis is passed_within_scope only with at least one current, non-hazard pin,
    and rlt axis only with at least one certificate;
  * finite_check is true exactly for the obligations check.py reports;
  * physical axis is never passed (no physical evidence register exists);
  * every source locator names a registered source (A or N).
"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
reg = json.loads((ROOT / "claims/obligations.json").read_text())
pins = json.loads((ROOT / "claims/approved-statements.json").read_text())["declarations"]
certs = json.loads((ROOT / "rlt/certificates.json").read_text())["certificates"]
m = re.search(r"PASS: finite exact checks ([\d,TI-]+);", (ROOT / "check.py").read_text())
finite = {f"TI-{x[-2:]}" for x in m.group(1).split(",")} if m else set()
P = []
ids = [o["id"] for o in reg["obligations"]]
if ids != [f"TI-{i:02d}" for i in range(1, 17)]:
    P.append(f"obligation ids are {ids}")
for o in reg["obligations"]:
    i = o["id"]
    for ax in reg["status_axes"]:
        v = o["status"].get(ax, {}).get("value")
        if v not in reg["status_values"]:
            P.append(f"{i}: {ax} status {v!r}")
    want = sorted(n for n, p in pins.items() if i in p["obligations"])
    if sorted(o["lean"]) != want:
        P.append(f"{i}: lean list {o['lean']} != pins citing it {want}")
    wantc = sorted(c["proof_id"] for c in certs if c["obligation"] == i)
    if sorted(o["rlt"]) != wantc:
        P.append(f"{i}: rlt list {o['rlt']} != certificates {wantc}")
    good = [n for n in o["lean"] if pins[n]["status"] == "current"
            and pins[n]["class"] not in ("definedness_hazard", "definition")]
    if o["status"]["lean"]["value"] == "passed_within_scope" and not good:
        P.append(f"{i}: lean passed without a current theorem")
    if good and o["status"]["lean"]["value"] in ("pending", "not_applicable"):
        P.append(f"{i}: lean axis {o['status']['lean']['value']} although theorems exist")
    if (o["status"]["rlt"]["value"] == "passed_within_scope") != bool(o["rlt"]):
        P.append(f"{i}: rlt axis inconsistent with certificates")
    if o["finite_check"] != (i in finite):
        P.append(f"{i}: finite_check {o['finite_check']} but check.py reports {sorted(finite)}")
    if o["status"]["physical"]["value"] == "passed_within_scope":
        P.append(f"{i}: physical axis passed without an evidence register")
    for loc in o["source_locators"]:
        if loc["source"] not in reg["sources"]:
            P.append(f"{i}: unknown source {loc['source']}")
for n, p in pins.items():
    for i in p["obligations"]:
        if i not in ids:
            P.append(f"{n}: cites unknown obligation {i}")
if P:
    print("\n".join("FAIL " + x for x in P)); sys.exit(1)
lean_ok = sum(o["status"]["lean"]["value"] == "passed_within_scope" for o in reg["obligations"])
rlt_ok = sum(bool(o["rlt"]) for o in reg["obligations"])
print(f"Register gate passed: 16 obligations; Lean within scope {lean_ok}/16; RLT instances {rlt_ok}/16; "
      f"finite checks {len(finite)}/16; physical 0/16")
