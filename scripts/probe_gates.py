#!/usr/bin/env python3
"""RLT-TI-001b adversarial probes of the acceptance gates.

  python3 scripts/probe_gates.py RLT_CHECKOUT [--json OUT]

Each probe copies the repository (without .lake, which is symlinked) into a
temporary directory, applies one mutation, runs one gate, and requires the
*intended* outcome: a nonzero exit together with a specific message, or, for
control probes, a pass. The working repository is never modified.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RLT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
OUT = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
if RLT is None or not (RLT / "Cargo.toml").exists():
    raise SystemExit("FAIL usage: probe_gates.py RLT_CHECKOUT [--json OUT]")
PY = sys.executable


def copy_repo():
    d = Path(tempfile.mkdtemp(prefix="tiprobe-"))
    for item in ROOT.iterdir():
        if item.name in (".lake", ".git"):
            continue
        (shutil.copytree if item.is_dir() else shutil.copy2)(item, d / item.name)
    os.symlink(ROOT / ".lake", d / ".lake")
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    subprocess.run(["git", "add", "-A"], cwd=d, check=True)
    return d


def edit(d, rel, old, new):
    p = d / rel
    s = p.read_text()
    if old not in s:
        raise SystemExit(f"probe setup: {old!r} not found in {rel}")
    p.write_text(s.replace(old, new, 1))


def edit_json(d, rel, fn):
    p = d / rel
    j = json.loads(p.read_text())
    fn(j)
    p.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")


LEAN = [PY, "scripts/lean_gate.py", "--check"]
CERT = [PY, "scripts/check_rlt_certs.py", str(RLT)]
SRC = [PY, "scripts/check_sources.py", "--require-local"]

PROBES = [
    # id, description, mutation(d), command, expect_pass, expected message regex
    ("L1", "baseline statement weakened (margin_positive → `0 < s-c ∨ True`)",
     lambda d: edit(d, "lean/TI.lean", "theorem margin_positive (s c : ℝ) : 0 < s-c ↔ c < s := by\n  exact sub_pos",
                    "theorem margin_positive (s c : ℝ) : 0 < s-c ∨ True := Or.inr trivial"),
     LEAN, False, r"RLT\.TI\.margin_positive: STATEMENT CHANGED"),
    ("L2", "unpinned `lemma` added (declaration keyword invisible to a `^theorem` regex)",
     lambda d: edit(d, "lean/TI.lean", "#print axioms convex_bound", "lemma extra_fact : (1 : ℝ) = 1 := rfl\n#print axioms convex_bound"),
     LEAN, False, r"RLT\.TI\.extra_fact: declared but not pinned"),
    ("L3", "`axiom` declared inside the namespace",
     lambda d: edit(d, "lean/Resolution.lean", "end RLT.TI.Resolution", "axiom cheat : (0 : ℝ) = 1\nend RLT.TI.Resolution"),
     LEAN, False, r"cheat: unapproved declaration kind axiom"),
    ("L4", "theorem outside the RLT.TI namespace (`_root_`)",
     lambda d: edit(d, "lean/Resolution.lean", "end RLT.TI.Resolution", "theorem _root_.stray : True := trivial\nend RLT.TI.Resolution"),
     LEAN, False, r"stray: outside the RLT\.TI namespace"),
    ("L5", "definition body changed while all proofs still compile (leadTimeOpt adds `+ 0`)",
     lambda d: edit(d, "lean/Resolution.lean", "| some e, some a => some (e - a)", "| some e, some a => some (e - a + 0)"),
     LEAN, False, r"RLT\.TI\.Resolution\.leadTimeOpt: DEFINITION BODY CHANGED"),
    ("L6", "`sorry` in a pinned theorem",
     lambda d: edit(d, "lean/Resolution.lean", "theorem cert_TI12_real : (0 : ℝ) < min 7 5 - 3 := by norm_num",
                    "theorem cert_TI12_real : (0 : ℝ) < min 7 5 - 3 := by sorry"),
     LEAN, False, r"FAIL elaboration of lean/Resolution\.lean"),
    ("L7", "approved pin file stripped of review metadata",
     lambda d: edit_json(d, "claims/approved-statements.json", lambda j: j.pop("review_status")),
     LEAN, False, r"approved file lacks metadata field review_status"),
    ("L8", "control: bound variables renamed only (alpha-equivalent statement)",
     lambda d: edit(d, "lean/TI.lean", "theorem margin_positive (s c : ℝ) : 0 < s-c ↔ c < s",
                    "theorem margin_positive (s' c' : ℝ) : 0 < s'-c' ↔ c' < s'"),
     LEAN, True, r"Lean gate passed"),
    ("R1", "pinned RLT revision differs from the checkout",
     lambda d: edit_json(d, "rlt/certificates.json", lambda j: j.__setitem__("rlt_revision", "0" * 40)),
     CERT, False, r"RLT revision .* differs from pinned 0{40}"),
    ("R2", "certificate bytes altered (comment appended)",
     lambda d: (d / "rlt/certificates/TI001a.TI02.zero_weight_masking.rlt").open("a").write("; edited\n"),
     CERT, False, r"TI02\.zero_weight_masking: certificate SHA-256 differs from pin"),
    ("R3", "unregistered certificate present",
     lambda d: shutil.copy(d / "rlt/certificates/TI001a.TI02.zero_weight_masking.rlt", d / "rlt/certificates/extra.rlt"),
     CERT, False, r"certificate files differ from registry"),
    ("R4", "Lean mirror swapped to a different formula (TI-09 → TI-02 mirror)",
     lambda d: edit_json(d, "rlt/certificates.json",
                         lambda j: j["certificates"][1].__setitem__("lean_mirror", "RLT.TI.Resolution.cert_TI02_nat")),
     CERT, False, r"TI09\.centroid_not_peak: RLT goal and Lean mirror differ structurally"),
    ("R5", "checker missing (no RLT checkout argument)",
     lambda d: None, [PY, "scripts/check_rlt_certs.py"], False, r"the checker is required"),
    ("S1", "registered original tracked under an innocuous name",
     lambda d: (shutil.copy(d / "sources/ssrn-6636339.pdf", d / "notes.bin"),
                subprocess.run(["git", "add", "-f", "notes.bin"], cwd=d, check=True)),
     SRC, False, r"tracked file notes\.bin has the digest of registered original ssrn-6636339\.pdf"),
    ("S2", "upper-case PDF force-added",
     lambda d: ((d / "Copy.PDF").write_bytes(b"%PDF-1.4 test"),
                subprocess.run(["git", "add", "-f", "Copy.PDF"], cwd=d, check=True)),
     SRC, False, r"tracked PDF Copy\.PDF"),
    ("S3", "local original absent under --require-local",
     lambda d: (d / "sources/1795609168026.pdf").unlink(),
     SRC, False, r"sources/1795609168026\.pdf not present locally"),
    ("S4", "local original altered by one byte",
     lambda d: (d / "sources/ssrn-6636339.pdf").write_bytes((ROOT / "sources/ssrn-6636339.pdf").read_bytes()[:-1] + b"\0"),
     SRC, False, r"sources/ssrn-6636339\.pdf: 193617 bytes, sha256 .* \(expected"),
    ("O1", "fail-closed guard removed from check.py",
     lambda d: edit(d, "check.py", "    if not __debug__: raise RuntimeError", "    if False: raise RuntimeError"),
     [PY, "scripts/check_optimized.py"], False, r"FAIL unittest passed under python -O"),
    ("G1", "register lists a theorem the pins do not attribute to it",
     lambda d: edit_json(d, "claims/obligations.json",
                         lambda j: j["obligations"][5]["lean"].append("RLT.TI.convex_bound")),
     [PY, "scripts/check_register.py"], False, r"TI-06: lean list"),
    ("G2", "register claims physical validation",
     lambda d: edit_json(d, "claims/obligations.json",
                         lambda j: j["obligations"][0]["status"]["physical"].__setitem__("value", "passed_within_scope")),
     [PY, "scripts/check_register.py"], False, r"TI-01: physical axis passed without an evidence register"),
]


def main():
    results, bad = [], 0
    for pid, desc, mut, cmd, expect_pass, pattern in PROBES:
        d = copy_repo()
        try:
            for src in ("sources/ssrn-6636339.pdf", "sources/1795609168026.pdf"):
                if (ROOT / src).exists() and not (d / src).exists():
                    shutil.copy2(ROOT / src, d / src)
            mut(d)
            t = time.time()
            r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
            out = r.stdout + r.stderr
            ok_exit = (r.returncode == 0) == expect_pass
            ok_msg = re.search(pattern, out) is not None
            ok = ok_exit and ok_msg
            bad += not ok
            line = out.strip().splitlines()
            shown = next((l for l in line if re.search(pattern, l)), line[-1] if line else "")
            results.append({"id": pid, "mutation": desc, "command": " ".join(Path(c).name if c == PY else c for c in cmd[:2]),
                            "expected": "pass" if expect_pass else "fail", "exit": r.returncode,
                            "intended_outcome": ok, "evidence": shown[:300], "seconds": round(time.time() - t)})
            print(f"{'OK ' if ok else 'BAD'} {pid} exit={r.returncode} {desc}\n     {shown[:200]}")
        finally:
            shutil.rmtree(d, ignore_errors=True)
    if OUT:
        Path(OUT).write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print(f"Probes: {len(PROBES) - bad}/{len(PROBES)} produced the intended outcome")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
