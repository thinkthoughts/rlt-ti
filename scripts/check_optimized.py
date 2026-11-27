#!/usr/bin/env python3
"""RLT-TI-001b: confirm the finite checks refuse to run with assertions disabled.

Accepts only the intended failures, never an arbitrary nonzero exit:
  * `python3 -O -m unittest discover -s tests` exits nonzero, reports exactly one
    error, raised by test_finite_checks with the guard's RuntimeError message,
    and the other four tests pass;
  * `python3 -O check.py` exits with the entry-point message "Do not use python -O";
  * the same suite without -O passes all five tests (control).
"""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
GUARD = "RuntimeError: assertions disabled (python -O); finite checks not executed"


def run(args):
    return subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True, text=True)


def fail(msg):
    raise SystemExit(f"FAIL {msg}")


r = run(["-O", "-m", "unittest", "discover", "-s", "tests", "-v"])
out = r.stdout + r.stderr
if r.returncode == 0:
    fail("unittest passed under python -O")
if "FAILED (errors=1)" not in out or "Ran 5 tests" not in out:
    fail(f"unexpected -O summary:\n{out[-1500:]}")
if not re.search(r"ERROR: test_finite_checks \(test_checks\.Checks\.test_finite_checks\)", out):
    fail("the -O error is not raised by test_finite_checks")
if out.count(GUARD) != 1:
    fail("the -O error is not the intended guard RuntimeError")
if len(re.findall(r"\.\.\. ok$", out, re.M)) != 4:
    fail("expected the four other tests to pass under -O")

r = run(["-O", "check.py"])
if r.returncode == 0 or "Do not use python -O" not in r.stderr:
    fail(f"check.py under -O: exit {r.returncode}, stderr {r.stderr!r}")

r = run(["-m", "unittest", "discover", "-s", "tests"])
if r.returncode != 0 or "Ran 5 tests" not in r.stderr or "OK" not in r.stderr:
    fail("control run without -O did not pass 5 tests")
print("PASS optimized-mode probe: unittest -O fails with exactly the guard error in test_finite_checks "
      "(4 other tests ok); check.py -O refused at entry; control run 5/5 ok")
