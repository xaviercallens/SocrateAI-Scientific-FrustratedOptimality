"""F32: exact shell coefficients a(n), n <= N, for seven charged orders; writes coef_<m>.json with [n, |a(n)|+1e-8] for a(n) != 0. numpy only. Producer: Claude."""
import sys, os, json, numpy as np
sys.path.insert(0, "/home/xavkal/SocrateAI-Scientific-FrustratedOptimality/experiments/F31_existence")
from bohr import coefs_general
N = 20000; D = os.path.dirname(os.path.abspath(__file__))
for m in ("nacl", "col", "pent2", "tri3", "pent", "cscl", "zns"):
    a = coefs_general(m, N); nz = [[int(n), float(abs(a[n])) + 1e-8] for n in range(1, N + 1) if abs(a[n]) > 1e-9]
    json.dump(nz, open(os.path.join(D, f"coef_{m}.json"), "w")); print(m, len(nz), nz[:3])
