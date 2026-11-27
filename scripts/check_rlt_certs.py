#!/usr/bin/env python3
"""RLT-TI-001b/001c: independent RLT certificate gate (fails closed).

  python3 scripts/check_rlt_certs.py RLT_CHECKOUT

Passes only if all of the following hold:
  1. RLT_CHECKOUT is a git checkout of thinkthoughts/rlt at exactly the pinned
     revision with a clean working tree (untracked build output aside).
  2. `cargo build --release --locked` succeeds there, so the checker binary is
     built from that revision.
  3. The files in rlt/certificates/ and rlt/goals/ are exactly the registered ones,
     each with its pinned SHA-256.
  4. Each certificate header (id, convention, goal, mode, axioms) equals its goal
     file and the registry.
  5. `rlt check` exits 0 with verdict ACCEPT, and reports the pinned written goal,
     checked goal, axiom-set digest, definitions digest and axioms used.
  6. Correspondence (B-03): the Lean mirror and real-valued reading named in the
     registry are elaborated afresh by Lean in this run. Their freshly elaborated
     types must hash to the pinned expression hashes and must equal the pins'
     recorded human-readable types; the mirror must be an ℕ statement
     (class certificate_mirror, no `Real` in its expression) and the reading a
     real-valued statement (class certificate_reading, `Real` present). The
     structural comparison with the RLT goal uses the freshly elaborated mirror
     type, never the recorded text.
  7. A tampered copy of every certificate is rejected by the kernel (exit 1).
"""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = json.loads((ROOT / "rlt/certificates.json").read_text())
PINS = json.loads((ROOT / "claims/statement-pins.json").read_text())["declarations"]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lean_gate  # noqa: E402  (fresh elaboration of the mirror declarations)


def fail(msg):
    raise SystemExit(f"FAIL {msg}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---- structural comparison of the shared formula fragment -------------------
TOK = re.compile(r"\s*(∀\s*\(\s*\w+\s*:\s*ℕ\s*\),|∀\w+\.|¬\(|≠|∧|<|=|\+|×|\*|\(|\)|\d+|[A-Za-z_]\w*)")


def tokens(s):
    s = s.strip()
    out, i = [], 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            fail(f"cannot tokenize formula at {s[i:]!r}")
        out.append(m.group(1).replace(" ", ""))
        i = m.end()
    return out


class Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self, x=None):
        tok = self.peek()
        if tok is None or (x is not None and tok != x):
            raise ValueError(f"expected {x}, got {tok}")
        self.i += 1
        return tok

    def formula(self):
        tok = self.peek()
        if tok and tok.startswith("∀"):
            self.eat()
            var = re.search(r"∀\(?(\w+)", tok).group(1)
            return ("forall", var, self.formula())
        parts = [self.atom()]
        while self.peek() == "∧":
            self.eat()
            parts.append(self.atom())
        flat = []
        for p in parts:
            flat.extend(p[1] if p[0] == "and" else [p])
        return ("and", tuple(flat)) if len(flat) > 1 else flat[0]

    def atom(self):
        if self.peek() == "¬(":
            self.eat()
            a = self.term(); self.eat("="); b = self.term(); self.eat(")")
            return ("ne", a, b)
        if self.peek() == "(":
            save = self.i
            try:
                self.eat("(")
                f = self.formula()
                self.eat(")")
                if self.peek() not in ("=", "≠", "<", "+", "×", "*"):
                    return f
            except ValueError:
                pass
            self.i = save
        a = self.term()
        rel = self.eat()
        if rel not in ("=", "≠", "<"):
            raise ValueError(f"relation expected, got {rel}")
        b = self.term()
        return ({"=": "eq", "≠": "ne", "<": "lt"}[rel], a, b)

    def term(self):
        x = self.prod()
        while self.peek() == "+":
            self.eat()
            x = ("+", x, self.prod())
        return x

    def prod(self):
        x = self.factor()
        while self.peek() in ("×", "*"):
            self.eat()
            x = ("*", x, self.factor())
        return x

    def factor(self):
        tok = self.eat()
        if tok == "(":
            x = self.term(); self.eat(")")
            return x
        if tok.isdigit():
            return ("num", int(tok))
        if re.fullmatch(r"[A-Za-z_]\w*", tok):
            return ("var", tok)
        raise ValueError(f"unexpected token {tok}")


def parse(s):
    p = Parser(tokens(s))
    f = p.formula()
    if p.peek() is not None:
        fail(f"trailing tokens in {s!r}")
    return f


# ---- gate -------------------------------------------------------------------
def main():
    if len(sys.argv) != 2:
        fail("usage: check_rlt_certs.py RLT_CHECKOUT (the checker is required)")
    rlt = Path(sys.argv[1]).resolve()
    if not (rlt / "Cargo.toml").exists():
        fail(f"no RLT checkout at {rlt}")
    rev = subprocess.run(["git", "-C", str(rlt), "rev-parse", "HEAD"], capture_output=True, text=True)
    if rev.returncode != 0 or rev.stdout.strip() != REG["rlt_revision"]:
        fail(f"RLT revision {rev.stdout.strip() or '?'} differs from pinned {REG['rlt_revision']}")
    dirty = subprocess.run(["git", "-C", str(rlt), "status", "--porcelain", "--untracked-files=no"],
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        fail(f"RLT checkout has modified tracked files:\n{dirty}")
    b = subprocess.run(["cargo", "build", "--release", "--locked", "-q"], cwd=rlt, capture_output=True, text=True)
    if b.returncode != 0:
        fail(f"cargo build failed:\n{b.stderr[-2000:]}")
    exe = rlt / "target/release/rlt"
    if not exe.exists():
        fail("RLT binary missing after build")

    entries = REG["certificates"]
    global FRESH
    mirror_files = sorted({PINS[n]["file"] for e in entries for n in (e["lean_mirror"], e["lean_real_reading"]) if n in PINS})
    FRESH = {}
    for f in mirror_files:
        FRESH.update(lean_gate.enumerate_file(f))
    reg_certs = {e["certificate"] for e in entries}
    reg_goals = {e["goal_file"] for e in entries}
    on_disk_c = {str(p.relative_to(ROOT)) for p in (ROOT / "rlt/certificates").glob("*")}
    on_disk_g = {str(p.relative_to(ROOT)) for p in (ROOT / "rlt/goals").glob("*")}
    if on_disk_c != reg_certs:
        fail(f"certificate files differ from registry: extra={on_disk_c - reg_certs} missing={reg_certs - on_disk_c}")
    if on_disk_g != reg_goals:
        fail(f"goal files differ from registry: extra={on_disk_g - reg_goals} missing={reg_goals - on_disk_g}")

    for e in entries:
        cert, goal = ROOT / e["certificate"], ROOT / e["goal_file"]
        if sha(cert) != e["certificate_sha256"]:
            fail(f"{e['proof_id']}: certificate SHA-256 differs from pin")
        if sha(goal) != e["goal_file_sha256"]:
            fail(f"{e['proof_id']}: goal file SHA-256 differs from pin")
        ct, gt = cert.read_text(), goal.read_text()
        for field in ("id", "convention", "goal", "mode", "axioms"):
            pat = rf'\({field} ("[^"]*"|[^)\s]+)\)'
            cv, gv = re.search(pat, ct), re.search(pat, gt)
            if not cv or not gv or cv.group(1) != gv.group(1):
                fail(f"{e['proof_id']}: header field {field} differs between certificate and goal file")
        expect = {"id": e["proof_id"], "convention": e["convention"], "goal": f'"{e["written_goal"]}"',
                  "mode": e["mode"], "axioms": e["axiom_set"]}
        for field, v in expect.items():
            if re.search(rf'\({field} ("[^"]*"|[^)\s]+)\)', ct).group(1) != v:
                fail(f"{e['proof_id']}: header field {field} differs from registry")

        out = subprocess.run([str(exe), "check", str(cert)], cwd=rlt, capture_output=True, text=True)
        text = out.stdout
        lines = {m.group(1): m.group(2).strip() for m in re.finditer(r"^(\S[^\n]*?)\s{2,}(.*)$", text, re.M)}
        if out.returncode != 0 or not lines.get("verdict", "").startswith("ACCEPT"):
            fail(f"{e['proof_id']}: RLT verdict {lines.get('verdict')!r} exit {out.returncode}")
        checks = {
            "proof id": e["proof_id"],
            "written goal": f'"{e["written_goal"]}"',
            "checked goal": e["checked_goal"],
            "proved": e["checked_goal"],
            "axioms used": ", ".join(e["axioms_used"]),
        }
        for k, v in checks.items():
            if lines.get(k) != v:
                fail(f"{e['proof_id']}: RLT reports {k} = {lines.get(k)!r}, pinned {v!r}")
        if f"sha256        {e['axiom_set_sha256']}" not in text:
            fail(f"{e['proof_id']}: axiom-set digest differs from pin")
        if e["definitions_sha256"] and f"sha256 {e['definitions_sha256']}" not in text:
            fail(f"{e['proof_id']}: definitions digest differs from pin")
        if not e["definitions_sha256"] and "\ndefinitions " in text:
            fail(f"{e['proof_id']}: unexpected definitions in use")

        for name, cls in ((e["lean_mirror"], "certificate_mirror"), (e["lean_real_reading"], "certificate_reading")):
            p = PINS.get(name)
            if not p or p.get("class") != cls or p.get("status") != "current":
                fail(f"{e['proof_id']}: {name} is absent or not a current {cls} pin")
            fresh = FRESH.get(name)
            if fresh is None:
                fail(f"{e['proof_id']}: {name} was not elaborated from {p['file']}")
            if lean_gate.sha(fresh["type_expr"]) != p["type_expr_sha256"]:
                fail(f"{e['proof_id']}: {name} elaborated expression differs from its pinned hash")
            if lean_gate.norm(p["type"]) != lean_gate.norm(fresh["type_pp"]):
                fail(f"{e['proof_id']}: recorded type of {name} differs from its elaborated statement\n"
                     f"  recorded:   {p['type']}\n  elaborated: {lean_gate.norm(fresh['type_pp'])}")
            has_real = "Real" in fresh["type_expr"]
            if cls == "certificate_mirror" and (has_real or "Nat" not in fresh["type_expr"]):
                fail(f"{e['proof_id']}: mirror {name} is not a natural-number statement")
            if cls == "certificate_reading" and not has_real:
                fail(f"{e['proof_id']}: reading {name} is not a real-valued statement")
        rlt_form = e["written_goal"] if e["convention"] == "NAT-DEF" else e["checked_goal"]
        lean_form = lean_gate.norm(FRESH[e["lean_mirror"]]["type_pp"])
        try:
            a, b2 = parse(rlt_form), parse(lean_form)
        except ValueError as err:
            fail(f"{e['proof_id']}: correspondence parse error: {err}")
        if a != b2:
            fail(f"{e['proof_id']}: RLT goal and elaborated Lean mirror differ structurally\n  RLT:  {a}\n  Lean: {b2}")

        tampered = re.sub(r"\(inst (\w+) \(x (\d+)\)", lambda m: f"(inst {m.group(1)} (x {int(m.group(2)) + 1})", ct, count=1)
        if tampered == ct:
            fail(f"{e['proof_id']}: tamper probe found no instantiation step to alter")
        with tempfile.NamedTemporaryFile("w", suffix=".rlt", delete=False) as f:
            f.write(tampered)
        tp = subprocess.run([str(exe), "check", f.name], cwd=rlt, capture_output=True, text=True)
        Path(f.name).unlink()
        if tp.returncode != 1 or "REJECT" not in tp.stdout:
            fail(f"{e['proof_id']}: tampered copy was not rejected (exit {tp.returncode})")
        print(f"RLT ACCEPT {e['proof_id']} [{e['obligation']}, {e['scope']}]; mirror {e['lean_mirror']} "
              f"(freshly elaborated) structurally equal; reading {e['lean_real_reading']} real-valued; tampered copy REJECT")
    print(f"RLT certificate gate passed: {len(entries)} certificates at rlt {REG['rlt_revision'][:12]}")


if __name__ == "__main__":
    main()
