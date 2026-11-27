#!/usr/bin/env python3
"""RLT-TI-001b/001c adversarial probes of the acceptance gates.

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
ONLY = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
if RLT is None or not (RLT / "Cargo.toml").exists():
    raise SystemExit("FAIL usage: probe_gates.py RLT_CHECKOUT [--json OUT]")
PY = sys.executable
sys.path.insert(0, str(ROOT / "scripts"))
import check_release  # noqa: E402  (reviewed-artifact set for fixtures)
FIXTURE_ENV = ["env", "TI_RELEASE_ALLOW_FIXTURE=1"]


def make_review_fixture(d, reviewer="PROBE-FIXTURE reviewer", decision="approved", status="approved"):
    """Throwaway review record in a probe copy only; never written to the repository."""
    rid = "RLT-TI-REVIEW-PROBE"
    def setp(j):
        j["review_status"] = status
        j["review_record"] = rid
    edit_json(d, "claims/statement-pins.json", setp)
    arts = {p: check_release.sha_file(d / p) for p in check_release.reviewed_artifacts(d)}
    (d / "claims/reviews").mkdir(parents=True, exist_ok=True)
    (d / "claims/reviews" / f"{rid}.json").write_text(json.dumps({
        "review_id": rid, "reviewer": {"name": reviewer, "kind": "probe fixture"},
        "independence": "probe fixture", "date": "2026-11-27", "decision": decision,
        "scope": "probe fixture", "artifacts": arts}, indent=1) + "\n")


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
    ("L7", "pin file stripped of review metadata",
     lambda d: edit_json(d, "claims/statement-pins.json", lambda j: j.pop("review_status")),
     LEAN, False, r"pin file lacks metadata field review_status"),
    ("L8", "bound variables renamed only: expression hash unchanged, recorded text now stale (B-03)",
     lambda d: edit(d, "lean/TI.lean", "theorem margin_positive (s c : ℝ) : 0 < s-c ↔ c < s",
                    "theorem margin_positive (s' c' : ℝ) : 0 < s'-c' ↔ c' < s'"),
     LEAN, False, r"RLT\.TI\.margin_positive: RECORDED TYPE TEXT differs"),
    ("L9", "control: unmodified copy passes the Lean gate",
     lambda d: None, LEAN, True, r"Lean gate passed \(technical verification\)"),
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
     CERT, False, r"TI09\.centroid_not_peak: RLT goal and elaborated Lean mirror differ structurally"),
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
    ("I1", "unregistered Lean source added in lean/ (B-02)",
     lambda d: (d / "lean/Extra.lean").write_text("theorem RLT.TI.extra_probe : True := trivial\n"),
     LEAN, False, r"unregistered Lean source lean/Extra\.lean"),
    ("I2", "unregistered Lean source added outside lean/ (B-02)",
     lambda d: ((d / "tools").mkdir(), (d / "tools/Stray.lean").write_text("theorem stray2 : True := trivial\n")),
     LEAN, False, r"unregistered Lean source tools/Stray\.lean"),
    ("I3", "registered source dropped from the lakefile roots (B-02)",
     lambda d: edit(d, "lakefile.toml", '"Resolution", "Acceptance"]', '"Resolution"]'),
     LEAN, False, r"lean/Acceptance\.lean: lakefile root None"),
    ("T1", "recorded human-readable type edited, expression hash unchanged — Lean gate (B-03)",
     lambda d: edit_json(d, "claims/statement-pins.json",
                         lambda j: j["declarations"]["RLT.TI.Resolution.cert_TI09_nat"].__setitem__("type", "1 * 10 + 1 * 30 = 20 * (1 + 1) ∧ 20 ≠ 10")),
     LEAN, False, r"cert_TI09_nat: RECORDED TYPE TEXT differs from the elaborated statement"),
    ("T2", "recorded human-readable type edited, expression hash unchanged — certificate gate (B-03)",
     lambda d: edit_json(d, "claims/statement-pins.json",
                         lambda j: j["declarations"]["RLT.TI.Resolution.cert_TI09_nat"].__setitem__("type", "1 * 10 + 1 * 30 = 20 * (1 + 1) ∧ 20 ≠ 10")),
     CERT, False, r"recorded type of RLT\.TI\.Resolution\.cert_TI09_nat differs from its elaborated statement"),
    ("T3", "ℕ mirror and ℝ reading swapped in the registry (B-03)",
     lambda d: edit_json(d, "rlt/certificates.json", lambda j: j["certificates"][1].update(
         {"lean_mirror": "RLT.TI.Resolution.cert_TI09_real", "lean_real_reading": "RLT.TI.Resolution.cert_TI09_nat"})),
     CERT, False, r"cert_TI09_real is absent or not a current certificate_mirror pin"),
    ("A1", "release acceptance with independent review pending (B-01)",
     lambda d: None, [PY, "scripts/check_release.py"], False, r"REFUSED independent review is 'pending'"),
    ("A2", "review_status set to approved without a review record (B-01)",
     lambda d: edit_json(d, "claims/statement-pins.json", lambda j: j.update({"review_status": "approved", "review_record": "RLT-TI-REVIEW-X"})),
     [PY, "scripts/check_release.py"], False, r"REFUSED no review record at claims/reviews/RLT-TI-REVIEW-X\.json"),
    ("A3", "reviewer is a proposer identity (B-01)",
     lambda d: make_review_fixture(d, reviewer="Claude (self-review)"),
     FIXTURE_ENV + [PY, "scripts/check_release.py"], False, r"matches proposer identity 'Claude': review is not independent"),
    ("A4", "reviewed artifact changed after review (B-01)",
     lambda d: (make_review_fixture(d), edit_json(d, "claims/obligations.json", lambda j: j.__setitem__("schema", j["schema"] + " (edited)"))),
     FIXTURE_ENV + [PY, "scripts/check_release.py"], False, r"reviewed artifact claims/obligations\.json changed since review"),
    ("A5", "review decision other than approved (B-01)",
     lambda d: make_review_fixture(d, decision="changes_requested"),
     FIXTURE_ENV + [PY, "scripts/check_release.py"], False, r"review decision is 'changes_requested'"),
    ("A6", "probe fixture presented outside the probe harness (B-01)",
     lambda d: make_review_fixture(d),
     [PY, "scripts/check_release.py"], False, r"review record is a probe fixture"),
    ("A8", "qualified assessment decision presented as a release review (C-05)",
     lambda d: make_review_fixture(d, decision="ACCEPT WITH QUALIFICATIONS"),
     FIXTURE_ENV + [PY, "scripts/check_release.py"], False, r"review decision is 'ACCEPT WITH QUALIFICATIONS'"),
    ("A9", "pins point release review at the DeepSeek assessment record (C-05)",
     lambda d: edit_json(d, "claims/statement-pins.json", lambda j: j.update({"review_status": "approved", "review_record": "RLT-TI-ASSESS-001"})),
     [PY, "scripts/check_release.py"], False, r"REFUSED no review record at claims/reviews/RLT-TI-ASSESS-001\.json"),
    ("A7", "control: fixture review bound to current digests, fixtures allowed (B-01)",
     lambda d: make_review_fixture(d),
     FIXTURE_ENV + [PY, "scripts/check_release.py"], True, r"Release acceptance passed: review RLT-TI-REVIEW-PROBE"),
]


def main():
    results, bad = [], 0
    for pid, desc, mut, cmd, expect_pass, pattern in PROBES:
        if ONLY and pid not in ONLY:
            continue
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
            results.append({"id": pid, "mutation": desc, "command": next((c for c in cmd if c.endswith((".py", ".sh"))), cmd[0]),
                            "expected": "pass" if expect_pass else "fail", "exit": r.returncode,
                            "intended_outcome": ok, "evidence": shown[:300], "seconds": round(time.time() - t)})
            print(f"{'OK ' if ok else 'BAD'} {pid} exit={r.returncode} {desc}\n     {shown[:200]}")
        finally:
            shutil.rmtree(d, ignore_errors=True)
    if OUT:
        Path(OUT).write_text(json.dumps(results, indent=1, ensure_ascii=False) + "\n")
    print(f"Probes: {len(results) - bad}/{len(results)} produced the intended outcome")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
