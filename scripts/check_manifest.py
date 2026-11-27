#!/usr/bin/env python3
"""RLT-TI-001b: every Lake dependency checkout equals its lake-manifest.json revision,
and the active toolchain equals lean-toolchain (fails closed)."""
import json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
m = json.loads((ROOT / "lake-manifest.json").read_text())
bad = []
for p in m["packages"]:
    d = ROOT / m["packagesDir"] / p["name"]
    r = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True)
    if r.returncode != 0 or r.stdout.strip() != p["rev"]:
        bad.append(f"{p['name']}: checkout {r.stdout.strip() or 'absent'} != manifest {p['rev']}")
want = (ROOT / "lean-toolchain").read_text().strip().split(":")[-1].lstrip("v")
ver = subprocess.run(["lake", "env", "lean", "--version"], cwd=ROOT, capture_output=True, text=True).stdout
if f"version {want}," not in ver:
    bad.append(f"Lean {ver.strip()} != lean-toolchain {want}")
if bad:
    print("\n".join("FAIL " + b for b in bad)); sys.exit(1)
print(f"Manifest gate passed: {len(m['packages'])} packages at manifest revisions; Lean {want}")
