#!/usr/bin/env python3
"""RLT-TI-001c release-acceptance gate (B-01).

  python3 scripts/check_release.py

Technical verification (scripts/verify-audit.sh) shows that the artifacts are
internally consistent and machine-checked. Release acceptance additionally
requires a substantive, separately recorded independent review. This gate
passes only if all of the following hold:

  1. claims/statement-pins.json has review_status "approved" and review_record
     naming a review id;
  2. claims/reviews/<review id>.json exists, with decision "approved", a named
     reviewer, a reviewer kind, a date, a scope and an independence statement;
  3. the reviewer is none of the proposer identities listed in the pin file;
  4. the record's `artifacts` map binds exactly the reviewed artifact set
     (computed below) to SHA-256 digests, and every digest equals the file now:
     any change after review invalidates the release;
  5. the record is not a probe fixture (reviewer names starting with
     PROBE-FIXTURE are refused unless TI_RELEASE_ALLOW_FIXTURE=1, which only the
     probe harness sets in throwaway copies).

This script never creates, edits or approves a review record.
"""
import hashlib, json, os, sys
from pathlib import Path

FIXTURE_PREFIX = "PROBE-FIXTURE"


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def reviewed_artifacts(root):
    """Exact set of files an independent review must bind, relative to root."""
    root = Path(root)
    paths = set()
    inv = json.loads((root / "claims/lean-sources.json").read_text())
    paths |= {e["path"] for e in inv["sources"]}
    paths |= {"claims/lean-sources.json", "claims/statement-pins.json", "claims/obligations.json",
              "rlt/certificates.json", "lakefile.toml", "lake-manifest.json", "lean-toolchain",
              "sources/manifest.json", "sources/why-true-intelligence.json", "sources/SHA256SUMS",
              "check.py"}
    reg = json.loads((root / "rlt/certificates.json").read_text())
    for c in reg["certificates"]:
        paths |= {c["certificate"], c["goal_file"]}
    paths |= {str(p.relative_to(root)) for p in (root / "scripts").glob("*.py")}
    paths |= {str(p.relative_to(root)) for p in (root / "scripts").glob("*.sh")}
    paths |= {str(p.relative_to(root)) for p in (root / "tests").glob("*.py")}
    return sorted(paths)


def check(root):
    root = Path(root)
    problems = []
    pins = json.loads((root / "claims/statement-pins.json").read_text())
    status = pins.get("review_status")
    if status != "approved":
        return [f"independent review is {status!r}: release acceptance requires review_status 'approved' "
                f"and a separately recorded independent review"]
    rid = pins.get("review_record")
    if not rid:
        return ["review_status is 'approved' but review_record names no review record"]
    rec_path = root / "claims/reviews" / f"{rid}.json"
    if not rec_path.exists():
        return [f"no review record at claims/reviews/{rid}.json"]
    rec = json.loads(rec_path.read_text())
    if rec.get("review_id") != rid:
        problems.append(f"review record id {rec.get('review_id')!r} differs from review_record {rid!r}")
    if rec.get("decision") != "approved":
        problems.append(f"review decision is {rec.get('decision')!r}")
    reviewer = rec.get("reviewer") or {}
    name = (reviewer.get("name") or "").strip()
    for field in ("name", "kind"):
        if not (reviewer.get(field) or "").strip():
            problems.append(f"review record lacks reviewer.{field}")
    for field in ("date", "scope", "independence"):
        if not str(rec.get(field) or "").strip():
            problems.append(f"review record lacks {field}")
    for ident in pins.get("proposer_identities", []):
        if ident.lower() in name.lower():
            problems.append(f"reviewer {name!r} matches proposer identity {ident!r}: review is not independent")
    if name.startswith(FIXTURE_PREFIX) and os.environ.get("TI_RELEASE_ALLOW_FIXTURE") != "1":
        problems.append("review record is a probe fixture")
    bound = rec.get("artifacts") or {}
    required = reviewed_artifacts(root)
    for p in sorted(set(required) - set(bound)):
        problems.append(f"reviewed artifact {p} is not bound by the review record")
    for p in sorted(set(bound) - set(required)):
        problems.append(f"review record binds {p}, outside the reviewed artifact set")
    for p in sorted(set(required) & set(bound)):
        f = root / p
        if not f.exists():
            problems.append(f"reviewed artifact {p} is missing")
        elif sha_file(f) != bound[p]:
            problems.append(f"reviewed artifact {p} changed since review (SHA-256 differs)")
    return problems


def main():
    root = Path(__file__).resolve().parent.parent
    problems = check(root)
    if problems:
        for p in problems:
            print("REFUSED", p)
        print(f"Release acceptance refused ({len(problems)} reason(s)); technical verification is reported "
              f"separately by scripts/verify-audit.sh")
        return 1
    pins = json.loads((root / "claims/statement-pins.json").read_text())
    rec = json.loads((root / "claims/reviews" / f"{pins['review_record']}.json").read_text())
    print(f"Release acceptance passed: review {rec['review_id']} by {rec['reviewer']['name']} "
          f"({rec['reviewer']['kind']}, {rec['date']}) binds {len(rec['artifacts'])} artifacts at their current digests")
    return 0


if __name__ == "__main__":
    sys.exit(main())
