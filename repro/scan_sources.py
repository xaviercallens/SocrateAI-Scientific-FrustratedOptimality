#!/usr/bin/env python3
"""scan_sources.py <module> ...: no `axiom`, `sorry`, `admit`, `native_decide`, `implemented_by`, `extern` or `unsafe`
outside comments and strings in the listed modules of lean/FrustratedOptimality/. Catches declarations that no
`#print axioms` asks about (LL-16 D3, mutant L1)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controls  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs = []
for m in sys.argv[1:]:
    path = os.path.join(ROOT, "lean", "FrustratedOptimality", m + ".lean")
    errs += controls.source_errors(m, open(path, encoding="utf-8").read())
for e in errs:
    print("FAIL", e)
print(f"scanned {len(sys.argv) - 1} modules: {'clean' if not errs else str(len(errs)) + ' forbidden token(s)'}")
sys.exit(1 if errs or len(sys.argv) < 2 else 0)
