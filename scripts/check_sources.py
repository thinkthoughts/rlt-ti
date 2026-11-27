#!/usr/bin/env python3
"""RLT-TI-001b: source identity and redistribution gate (fails closed).

  python3 scripts/check_sources.py [--require-local]

Fails when:
  * SHA256SUMS and a manifest disagree, or SHA256SUMS lists a duplicate;
  * a local copy in sources/ has the wrong size or digest;
  * --require-local is given and a registered original is absent from sources/;
  * any tracked file is a PDF (by extension, any case, or by %PDF- header), or has
    the SHA-256 of a registered original under any name (redistribution
    permission is not established);
  * a registered original placed at sources/<name> or at the repository root
    would not be ignored by Git.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "sources"
ap = argparse.ArgumentParser(); ap.add_argument("--require-local", action="store_true"); a = ap.parse_args()
manifests = [json.loads((SRC / n).read_text()) for n in ("manifest.json", "why-true-intelligence.json")]
sums = {}
problems = []
for line in (SRC / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split(None, 1)
    if name in sums:
        problems.append(f"duplicate SHA256SUMS entry {name}")
    sums[name] = digest
digests = {m["sha256"]: m["filename"] for m in manifests}
for m in manifests:
    name = m["filename"]
    if sums.get(name) != m["sha256"]:
        problems.append(f"{name}: SHA256SUMS and manifest disagree")
    p = SRC / name
    if not p.exists():
        msg = f"sources/{name} not present locally"
        (problems.append if a.require_local else print)(("" if a.require_local else "NOT PRESENT ") + msg)
    else:
        data = p.read_bytes()
        h = hashlib.sha256(data).hexdigest()
        if len(data) != m["bytes"] or h != m["sha256"]:
            problems.append(f"sources/{name}: {len(data)} bytes, sha256 {h} (expected {m['bytes']}, {m['sha256']})")
        else:
            print(f"PASS sources/{name}: {len(data)} bytes, sha256 {h}")
    for cand in (f"sources/{name}", name):
        ig = subprocess.run(["git", "check-ignore", "-q", "--no-index", cand], cwd=ROOT)
        if ig.returncode != 0:
            problems.append(f"{cand} would not be ignored by Git")
tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True).stdout.split(b"\0")
for t in filter(None, tracked):
    path = ROOT / t.decode()
    if not path.is_file():
        continue
    head = path.open("rb").read(5)
    if t.lower().endswith(b".pdf") or head == b"%PDF-":
        problems.append(f"tracked PDF {t.decode()} (redistribution permission not established)")
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    if h in digests:
        problems.append(f"tracked file {t.decode()} has the digest of registered original {digests[h]}")
if problems:
    for p in problems:
        print("FAIL", p)
    raise SystemExit(f"Source gate failed: {len(problems)} problem(s)")
print(f"Source gate passed: {len(manifests)} registered originals verified; no tracked PDF or original")
