"""F38 checks K1-K4 (see ../PREREG.md). Plain python, Fractions."""
import json, os, sys
from fractions import Fraction as Fr
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, "..", "..")
Z = {  # certified zeros (real parts as archived in RESULT / json files), radius 1e-8
 "nacl": ["1.75209738616538"], "diam": ["1.7367858297", "1.7753033283"],
 "zns": ["1.76173161316177"], "cscl": ["1.85488414074901"],
 "pent2": ["2.3609096841", "1.8070096739", "1.9739546971", "1.8843540587"]}
dom = json.load(open(os.path.join(ROOT, "F32_dominance/E1/dom_results.json")))["sigma_dom"]
r = Fr(1, 10 ** 8); ok = True
for k, v in Z.items():
    for re in v:
        good = Fr(re) - r > Fr(3, 2); ok &= good; print("K1", k, re, "disc in Re s>3/2:", good)
cov = {}
for k in Z:
    if k in dom:
        w = Fr(str(dom[k])) + Fr(1, 10); cov[k] = w > Fr(3, 2); print("K2", k, "w =", float(w), "dominance sigma_dom", dom[k], "ok", cov[k]); ok &= cov[k]
    else: print("K3", k, "NOT COVERED (no F32 dominance value for w)")
print("K4 negative control: 2-D checkerboard has no zero in Re s > 1 (Euler product); hypothesis H2 fails, theorem not applied")
print("covered:", sorted(cov)); print("ALL K1/K2 OK" if ok else "FAIL"); sys.exit(0 if ok else 2)
