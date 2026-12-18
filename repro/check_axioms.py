#!/usr/bin/env python3
"""check_axioms.py <file.lean> <output of lean on it>: every `#print axioms` of the file must have been answered once,
with no axiom outside propext, Classical.choice, Quot.sound, and `sorryAx` must not appear anywhere in the output.
(LL-16 D3: the earlier version let a second clean line overwrite a line with sorryAx.)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controls  # noqa: E402

asked = re.findall(r"^#print axioms (\S+)", open(sys.argv[1], encoding="utf-8").read(), re.M)
out = open(sys.argv[2], encoding="utf-8").read()
errs = controls.axioms_errors(asked, out)
for e in errs:
    print("FAIL", e)
print(f"{len(asked)} theorems asked; {'all use only the three standard axioms' if not errs else str(len(errs)) + ' problem(s)'}")
sys.exit(1 if errs else 0)
