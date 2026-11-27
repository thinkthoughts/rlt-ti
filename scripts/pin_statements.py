#!/usr/bin/env python3
"""Pin elaborated Lean theorem statements (RLT-TI-001a audit repair for A-02).

The axiom checker confirms names and axioms only; it accepts any statement under a
registered name. This script appends `#check @Name` to a temporary copy of each
Lean source, elaborates it with `lake env lean`, and compares the printed type of
every registered theorem with `evidence/lean-statements.json`.

  python3 scripts/pin_statements.py --check   # fail closed on any difference
  python3 scripts/pin_statements.py --write   # regenerate the pin (review the diff)

The source files themselves are never modified.
"""
import argparse, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PIN = ROOT / "evidence/lean-statements.json"
FILES = ["lean/TI.lean", "lean/Extensions.lean", "lean/Audit.lean"]


def theorem_names(path):
    text = (ROOT / path).read_text()
    ns = re.search(r"^namespace (\S+)", text, re.M)
    if not ns:
        raise SystemExit(f"No namespace in {path}")
    names = re.findall(r"^theorem (\S+)", text, re.M)
    if len(names) != len(set(names)):
        raise SystemExit(f"Duplicate theorem names in {path}")
    return [f"{ns[1]}.{n}" for n in names]


def elaborate(path, names):
    src = (ROOT / path).read_text()
    probe = src + "\n" + "\n".join(
        f"set_option pp.fullNames true in\n#check @{n}" for n in names) + "\n"
    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=ROOT / ".lake", delete=False) as f:
        f.write(probe)
        tmp = Path(f.name)
    try:
        out = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(tmp)],
                             cwd=ROOT, capture_output=True, text=True)
    finally:
        tmp.unlink()
    if out.returncode != 0:
        raise SystemExit(f"Elaboration failed for {path}:\n{out.stdout}{out.stderr}")
    # Each #check prints "@Name : type" possibly across several lines, ending
    # before the next "@" report or an axiom report.
    text = out.stdout
    result = {}
    for n in names:
        m = re.search(rf"^@?{re.escape(n)} :(.*?)(?=^\S|\Z)", text, re.M | re.S)
        if not m:
            raise SystemExit(f"No #check output for {n}")
        stmt = " ".join(m[1].split())
        result[n] = {"file": path, "type": stmt,
                     "sha256": hashlib.sha256(stmt.encode()).hexdigest()}
    return result


def collect():
    pins = {}
    for path in FILES:
        pins.update(elaborate(path, theorem_names(path)))
    return pins


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    a = p.parse_args()
    current = collect()
    if a.write:
        PIN.write_text(json.dumps(current, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
        print(f"Wrote {len(current)} statement pins to {PIN.relative_to(ROOT)}")
        return
    expected = json.loads(PIN.read_text())
    missing, extra = set(expected) - set(current), set(current) - set(expected)
    changed = [n for n in set(expected) & set(current)
               if expected[n]["sha256"] != current[n]["sha256"]]
    if missing or extra or changed:
        for n in sorted(changed):
            print(f"CHANGED {n}\n  pinned:  {expected[n]['type']}\n  current: {current[n]['type']}")
        raise SystemExit(f"Statement pin mismatch: missing={sorted(missing)} extra={sorted(extra)} "
                         f"changed={len(changed)}")
    print(f"Statement pins passed for {len(current)} theorems")


if __name__ == "__main__":
    sys.exit(main())
