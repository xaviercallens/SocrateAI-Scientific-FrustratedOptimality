#!/usr/bin/env python3
"""check_axioms.py <file.lean> <output of lean on it>: every `#print axioms` of the file must have been answered, with
no axiom outside propext, Classical.choice, Quot.sound."""
import re, sys

ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
asked = re.findall(r"^#print axioms (\S+)", open(sys.argv[1], encoding="utf-8").read(), re.M)
out = open(sys.argv[2], encoding="utf-8").read()
found = {n: set(re.split(r"[,\s]+", a.strip())) for n, a in re.findall(r"'(\S+)' depends on axioms: \[([^\]]*)\]", out)}
found.update({n: set() for n in re.findall(r"'(\S+)' does not depend on any axioms", out)})
bad = 0
for name in asked:
    full = "FrustratedOptimality." + name
    ok = full in found and found[full] <= ALLOWED
    bad += not ok
    print("PASS" if ok else "FAIL", full, sorted(found[full]) if full in found else "no answer from Lean")
print(f"{len(asked) - bad}/{len(asked)} theorems use only the three standard axioms")
sys.exit(1 if bad or not asked else 0)
