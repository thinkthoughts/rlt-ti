#!/usr/bin/env python3
"""RLT-TI-001b Lean acceptance gate (supersedes scripts/pin_statements.py).

For every Lean source in FILES this script elaborates a temporary copy with an
appended enumerator, which asks Lean itself for every non-internal declaration
the file adds to the environment (no regex), and reports for each one:
kind, pretty-printed type, raw type expression, raw value expression (defs) and
the axioms it depends on (`Lean.collectAxioms`).

It then fails closed unless, for every declaration:
  * the name lies in the `RLT.TI` namespace and is unique across all files;
  * the kind is `theorem` or `def` (no `axiom`, `opaque`, or other kinds);
  * the axioms are a subset of {propext, Classical.choice, Quot.sound}
    (this excludes `sorryAx`);
  * an approved pin exists in claims/approved-statements.json with identical
    SHA-256 of the raw type expression (and of the value, for definitions);
  * the approved pin carries a classification and status from the vocabulary;
and the approved file pins no declaration that has disappeared.

The approved file is an acceptance artifact. This script never writes it.
  python3 scripts/lean_gate.py --check
  python3 scripts/lean_gate.py --candidate   # writes .lake/candidate-statements.json
A reviewer compares the candidate with the approved file and copies entries
across by hand; classifications of existing entries are carried into the
candidate so that only new or changed declarations need review.
"""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPROVED = ROOT / "claims/approved-statements.json"
CANDIDATE = ROOT / ".lake/candidate-statements.json"
FILES = ["lean/TI.lean", "lean/Extensions.lean", "lean/Audit.lean", "lean/Resolution.lean"]
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
CLASSES = {"universal_theorem", "algebraic_identity", "closed_numeral_fact", "counterexample",
           "definedness_hazard", "definition", "certificate_mirror"}
STATUSES = {"current", "vacuous", "superseded"}

ENUMERATOR = r'''

namespace RLTTIGate
open Lean in
/-- Alpha-normal form: binder names replaced by `x`, metadata removed, so the hash
depends on the statement up to renaming of bound variables and nothing else. -/
partial def anon : Expr → Expr
  | .forallE _ t b bi => .forallE `x (anon t) (anon b) bi
  | .lam _ t b bi => .lam `x (anon t) (anon b) bi
  | .letE _ t v b nd => .letE `x (anon t) (anon v) (anon b) nd
  | .app f a => .app (anon f) (anon a)
  | .mdata _ e => anon e
  | .proj s i e => .proj s i (anon e)
  | e => e
end RLTTIGate

open Lean Elab Command in
#eval show CommandElabM Unit from do
  let env ← getEnv
  for (n, ci) in env.constants.map₂.toList do
    if n.isInternalDetail || (`RLTTIGate).isPrefixOf n then continue
    let kind := match ci with
      | .thmInfo _ => "theorem" | .defnInfo _ => "def" | .axiomInfo _ => "axiom"
      | .opaqueInfo _ => "opaque" | .inductInfo _ => "inductive" | .ctorInfo _ => "ctor"
      | .recInfo _ => "rec" | .quotInfo _ => "quot"
    let axs ← Lean.collectAxioms n
    let pp ← liftTermElabM (Lean.PrettyPrinter.ppExpr ci.type)
    let value := match ci with
      | .defnInfo d => toString (RLTTIGate.anon d.value)
      | _ => ""
    let j := Json.mkObj [("name", toJson n.toString), ("kind", toJson kind),
      ("type_pp", toJson (toString pp)), ("type_expr", toJson (toString (RLTTIGate.anon ci.type))),
      ("value_expr", toJson value), ("axioms", toJson (axs.map (·.toString)))]
    IO.println s!"TIGATE {j.compress}"
'''


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def enumerate_file(path):
    src = (ROOT / path).read_text()
    (ROOT / ".lake").mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".lean", dir=ROOT / ".lake", delete=False) as f:
        f.write(src + ENUMERATOR)
        tmp = Path(f.name)
    try:
        out = subprocess.run(["lake", "env", "lean", "-DwarningAsError=true", str(tmp)],
                             cwd=ROOT, capture_output=True, text=True)
    finally:
        tmp.unlink()
    if out.returncode != 0:
        raise SystemExit(f"FAIL elaboration of {path}:\n{out.stdout[-4000:]}{out.stderr[-2000:]}")
    decls = {}
    for line in out.stdout.splitlines():
        if line.startswith("TIGATE "):
            d = json.loads(line[len("TIGATE "):])
            d["file"] = path
            if d["name"] in decls:
                raise SystemExit(f"FAIL duplicate report for {d['name']}")
            decls[d["name"]] = d
    if not decls:
        raise SystemExit(f"FAIL no declarations enumerated in {path}")
    return decls


def collect():
    all_decls = {}
    for path in FILES:
        for name, d in enumerate_file(path).items():
            if name in all_decls:
                raise SystemExit(f"FAIL name {name} declared in both {all_decls[name]['file']} and {path}")
            all_decls[name] = d
    return all_decls


def pin_of(d):
    p = {"file": d["file"], "kind": d["kind"], "type": " ".join(d["type_pp"].split()),
         "type_expr_sha256": sha(d["type_expr"])}
    if d["kind"] == "def":
        p["value_expr_sha256"] = sha(d["value_expr"])
    return p


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--candidate", action="store_true")
    a = ap.parse_args()

    decls = collect()
    problems = []
    for n, d in decls.items():
        if not n.startswith("RLT.TI."):
            problems.append(f"{n}: outside the RLT.TI namespace")
        if d["kind"] not in ("theorem", "def"):
            problems.append(f"{n}: unapproved declaration kind {d['kind']}")
        extra = set(d["axioms"]) - ALLOWED_AXIOMS
        if extra:
            problems.append(f"{n}: unapproved axioms {sorted(extra)}")

    approved = json.loads(APPROVED.read_text()) if APPROVED.exists() else {"declarations": {}}
    pins = approved["declarations"]

    if a.candidate:
        cand = {}
        for n, d in sorted(decls.items()):
            p = pin_of(d)
            old = pins.get(n, {})
            same = old.get("type_expr_sha256") == p["type_expr_sha256"] and \
                old.get("value_expr_sha256") == p.get("value_expr_sha256")
            for k in ("class", "status", "superseded_by", "obligations", "note"):
                if k in old:
                    p[k] = old[k]
            p.setdefault("class", "UNCLASSIFIED")
            p.setdefault("status", "UNREVIEWED")
            p["review"] = "unchanged" if same else ("CHANGED" if old else "NEW")
            cand[n] = p
        CANDIDATE.write_text(json.dumps({"declarations": cand}, indent=1, ensure_ascii=False) + "\n")
        print(f"Wrote {len(cand)} candidate pins to {CANDIDATE.relative_to(ROOT)}; "
              f"{sum(p['review'] != 'unchanged' for p in cand.values())} need review")
        for p in problems:
            print("PROBLEM", p)
        return 1 if problems else 0

    for meta in ("review_status", "generated_with", "approved_by"):
        if meta not in approved:
            problems.append(f"approved file lacks metadata field {meta}")
    missing = sorted(set(pins) - set(decls))
    unpinned = sorted(set(decls) - set(pins))
    for n in missing:
        problems.append(f"{n}: pinned but no longer declared")
    for n in unpinned:
        problems.append(f"{n}: declared but not pinned (theorem coverage incomplete)")
    for n in sorted(set(pins) & set(decls)):
        p, cur = pins[n], pin_of(decls[n])
        if p.get("type_expr_sha256") != cur["type_expr_sha256"]:
            problems.append(f"{n}: STATEMENT CHANGED\n  approved: {p.get('type')}\n  current:  {cur['type']}")
        if cur["kind"] == "def" and p.get("value_expr_sha256") != cur.get("value_expr_sha256"):
            problems.append(f"{n}: DEFINITION BODY CHANGED")
        if p.get("file") != cur["file"] or p.get("kind") != cur["kind"]:
            problems.append(f"{n}: file or kind differs from approved pin")
        if p.get("class") not in CLASSES:
            problems.append(f"{n}: class {p.get('class')!r} not in vocabulary")
        if p.get("status") not in STATUSES:
            problems.append(f"{n}: status {p.get('status')!r} not in vocabulary")
        if p.get("status") == "superseded" and p.get("superseded_by") not in pins:
            problems.append(f"{n}: superseded_by must name a pinned declaration")
    if problems:
        for p in problems:
            print("FAIL", p)
        raise SystemExit(f"Lean gate failed: {len(problems)} problem(s)")
    kinds = {}
    for d in decls.values():
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    per_file = {f: sum(d["file"] == f for d in decls.values() if d["kind"] == "theorem") for f in FILES}
    print(f"Lean gate passed: {kinds.get('theorem', 0)} theorems, {kinds.get('def', 0)} definitions; "
          f"per file {per_file}; axioms within {sorted(ALLOWED_AXIOMS)}; "
          f"all statements match {APPROVED.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
