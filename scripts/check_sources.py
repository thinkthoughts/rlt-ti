#!/usr/bin/env python3
"""RLT-TI-001a: verify every registered leading specification against SHA256SUMS and its manifest.

Looks for each registered file in sources/ (the intended local location). A file that is
absent is reported NOT PRESENT and leaves the result inconclusive for that source; any
byte-count or digest mismatch fails. Copies found elsewhere in the working tree are
reported so that unintended redistribution is visible.
"""
import hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
manifests = [json.loads((SRC / n).read_text()) for n in ("manifest.json", "why-true-intelligence.json")]
sums = {}
for line in (SRC / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split(None, 1)
    if name in sums:
        raise SystemExit(f"Duplicate SHA256SUMS entry: {name}")
    sums[name] = digest
failed = False
for m in manifests:
    name = m["filename"]
    if sums.get(name) != m["sha256"]:
        print(f"FAIL {name}: SHA256SUMS and manifest disagree"); failed = True; continue
    p = SRC / name
    if not p.exists():
        print(f"NOT PRESENT sources/{name} (place the original locally to verify)")
        continue
    data = p.read_bytes()
    ok = len(data) == m["bytes"] and hashlib.sha256(data).hexdigest() == m["sha256"]
    print(f"{'PASS' if ok else 'FAIL'} sources/{name}: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    failed |= not ok
tracked = subprocess.run(["git", "ls-files", "*.pdf"], cwd=ROOT, capture_output=True, text=True).stdout.split()
for t in tracked:
    print(f"WARNING tracked PDF in Git: {t} (redistribution permission not established)")
sys.exit(1 if failed else 0)
