#!/usr/bin/env python3
"""RLT-TI-001c Lean technical-verification gate.

  python3 scripts/lean_gate.py --check
  python3 scripts/lean_gate.py --candidate   # writes .lake/candidate-statements.json

Technical verification (this script) and release acceptance
(scripts/check_release.py) are separate. This gate passes with independent
review pending; it never decides review.

Fails closed unless:
  Source inventory (B-02)
  * claims/lean-sources.json lists exactly the *.lean files present in the working
    tree outside .lake/ and .git/;
  * the same list equals the root modules of every lean_lib in lakefile.toml,
    with matching library names (unsupported lean_lib keys such as `globs` fail);
  Declarations (A-02)
  * Lean itself enumerates every non-internal declaration each source adds;
  * names lie in `RLT.TI`, are unique across sources, are `theorem` or `def`;
  * axioms (Lean.collectAxioms) are within {propext, Classical.choice, Quot.sound};
  Pins
  * every declaration has a pin in claims/statement-pins.json and vice versa;
  * the alpha-normalized type hash (and body hash, for defs) equals the pin;
  * the pin's human-readable `type` equals the type Lean pretty-prints now (B-03);
  * class and status come from the vocabulary; superseded entries name a pin;
  * file metadata is present and review_status is `pending` or `approved`.

The pin file is a reviewed acceptance artifact: this script never writes it.
"""
import argparse, hashlib, json, subprocess, sys, tempfile, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / "claims/statement-pins.json"
INVENTORY = ROOT / "claims/lean-sources.json"
CANDIDATE = ROOT / ".lake/candidate-statements.json"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
CLASSES = {"universal_theorem", "algebraic_identity", "closed_numeral_fact", "counterexample",
           "definedness_hazard", "definition", "certificate_mirror", "certificate_reading"}
STATUSES = {"current", "vacuous", "superseded"}
REVIEW_STATUSES = {"pending", "approved"}
EXCLUDED_DIRS = {".lake", ".git"}

ENUMERATOR = r'''

namespace RLTTIGate
open Lean in
/-- Alpha-normal form: binder names replaced by `x`, metadata removed. -/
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


def norm(s):
    return " ".join(s.split())


def inventory_problems():
    """Return (registered paths, problems)."""
    inv = json.loads(INVENTORY.read_text())["sources"]
    paths = [e["path"] for e in inv]
    problems = []
    if len(paths) != len(set(paths)):
        problems.append("lean-sources.json lists a path twice")
    present = sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*.lean")
                     if not (set(p.relative_to(ROOT).parts) & EXCLUDED_DIRS))
    for p in sorted(set(present) - set(paths)):
        problems.append(f"unregistered Lean source {p} (add it to claims/lean-sources.json and lakefile.toml)")
    for p in sorted(set(paths) - set(present)):
        problems.append(f"registered Lean source {p} is missing")
    lake = tomllib.loads((ROOT / "lakefile.toml").read_text())
    roots = {}
    for lib in lake.get("lean_lib", []):
        unknown = set(lib) - {"name", "srcDir", "roots"}
        if unknown:
            problems.append(f"lean_lib {lib.get('name')}: unsupported keys {sorted(unknown)}")
        src = lib.get("srcDir", ".")
        for r in lib.get("roots", [lib["name"]]):
            roots[str(Path(src) / (r.replace(".", "/") + ".lean"))] = (lib["name"], r)
    for e in inv:
        if roots.get(e["path"]) != (e["library"], e["module"]):
            problems.append(f"{e['path']}: lakefile root {roots.get(e['path'])} != registered "
                            f"({e['library']}, {e['module']})")
    for p in sorted(set(roots) - set(paths)):
        problems.append(f"lakefile root {p} is not in claims/lean-sources.json")
    return paths, problems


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


def collect(paths):
    all_decls = {}
    for path in paths:
        for name, d in enumerate_file(path).items():
            if name in all_decls:
                raise SystemExit(f"FAIL name {name} declared in both {all_decls[name]['file']} and {path}")
            all_decls[name] = d
    return all_decls


def pin_of(d):
    p = {"file": d["file"], "kind": d["kind"], "type": norm(d["type_pp"]),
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

    paths, problems = inventory_problems()
    if problems:
        for p in problems:
            print("FAIL", p)
        raise SystemExit(f"Lean gate failed: source inventory ({len(problems)} problem(s))")

    decls = collect(paths)
    for n, d in decls.items():
        if not n.startswith("RLT.TI."):
            problems.append(f"{n}: outside the RLT.TI namespace")
        if d["kind"] not in ("theorem", "def"):
            problems.append(f"{n}: unapproved declaration kind {d['kind']}")
        extra = set(d["axioms"]) - ALLOWED_AXIOMS
        if extra:
            problems.append(f"{n}: unapproved axioms {sorted(extra)}")

    doc = json.loads(PINS.read_text())
    pins = doc["declarations"]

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

    for meta in ("review_status", "proposed_by", "generated_with", "review_record"):
        if meta not in doc:
            problems.append(f"pin file lacks metadata field {meta}")
    if doc.get("review_status") not in REVIEW_STATUSES:
        problems.append(f"pin file review_status {doc.get('review_status')!r} not in {sorted(REVIEW_STATUSES)}")
    for n in sorted(set(pins) - set(decls)):
        problems.append(f"{n}: pinned but no longer declared")
    for n in sorted(set(decls) - set(pins)):
        problems.append(f"{n}: declared but not pinned (theorem coverage incomplete)")
    for n in sorted(set(pins) & set(decls)):
        p, cur = pins[n], pin_of(decls[n])
        if p.get("type_expr_sha256") != cur["type_expr_sha256"]:
            problems.append(f"{n}: STATEMENT CHANGED\n  pinned:  {p.get('type')}\n  current: {cur['type']}")
        elif norm(p.get("type", "")) != cur["type"]:
            problems.append(f"{n}: RECORDED TYPE TEXT differs from the elaborated statement\n"
                            f"  recorded:   {p.get('type')}\n  elaborated: {cur['type']}")
        if cur["kind"] == "def" and p.get("value_expr_sha256") != cur.get("value_expr_sha256"):
            problems.append(f"{n}: DEFINITION BODY CHANGED")
        if p.get("file") != cur["file"] or p.get("kind") != cur["kind"]:
            problems.append(f"{n}: file or kind differs from pin")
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
    per_file = {f: sum(d["file"] == f for d in decls.values() if d["kind"] == "theorem") for f in paths}
    print(f"Lean gate passed (technical verification): {len(paths)} registered sources; "
          f"{kinds.get('theorem', 0)} theorems, {kinds.get('def', 0)} definitions; per file {per_file}; "
          f"axioms within {sorted(ALLOWED_AXIOMS)}; statements and recorded types match "
          f"{PINS.relative_to(ROOT)}; independent review: {doc['review_status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
