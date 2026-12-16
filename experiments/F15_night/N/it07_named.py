"""It07 (tier X): classic non-Bravais structures as competitors. Each structure: exact rational fractional points,
cell optimised at each a (search2.polish: first points fixed, d = 0; then a second polish with free offsets d).
Reported: relative gap m/m_mcc - 1 and the tropical descriptors (dmin2, qmin2)."""
import json, numpy as np
from nlib import *
from search2 import polish, descriptor
from classify import is_lattice
h = np.sqrt(3) / 2
HEX = lambda c: np.array([[1, 0, 0], [-0.5, h, 0], [0, 0, c]])
TET = lambda c: np.array([[1, 0, 0], [0, 1, 0], [0, 0, c]])
STRUCT = {
    "hcp (k=2)": (HEX(1.633), [[0, 0, 0], [1/3, 2/3, 1/2]]),
    "diamond (k=2)": (np.array([[0, .5, .5], [.5, 0, .5], [.5, .5, 0]]), [[0, 0, 0], [1/4, 1/4, 1/4]]),
    "simple hexagonal x2 / AA (k=2)": (HEX(2.0), [[0, 0, 0], [0, 0, 1/2]]),
    "dhcp ABAC (k=4)": (HEX(3.266), [[0, 0, 0], [1/3, 2/3, 1/4], [0, 0, 1/2], [2/3, 1/3, 3/4]]),
    "wurtzite (k=4)": (HEX(1.633), [[1/3, 2/3, 0], [2/3, 1/3, 1/2], [1/3, 2/3, 3/8], [2/3, 1/3, 7/8]]),
    "beta-tin (k=4, conventional)": (TET(0.55), [[0, 0, 0], [1/2, 1/2, 1/2], [0, 1/2, 1/4], [1/2, 0, 3/4]]),
    "A15 (k=8)": (TET(1.0), [[0, 0, 0], [1/2, 1/2, 1/2], [1/4, 0, 1/2], [3/4, 0, 1/2], [1/2, 1/4, 0], [1/2, 3/4, 0],
                             [0, 1/2, 1/4], [0, 1/2, 3/4]]),
    "sc with vacancy-free 2x1x1 shift (k=2)": (TET(1.0) @ np.diag([2, 1, 1]), [[0, 0, 0], [1/2, 1/2, 1/2]]),
    "hcp-like stacking of mcc square layers AB' (k=4)": (TET(2.0), [[0, 0, 0], [1/2, 1/2, 1/4], [0, 0, 1/2], [1/2, 0, 3/4]]),
    "ABC stacking of square layers, centred (k=3)": (TET(1.8), [[0, 0, 0], [1/3, 1/3, 1/3], [2/3, 2/3, 2/3]]),
}
out = {}
for name, (B0, s0) in STRUCT.items():
    s0 = np.array(s0, float); k = len(s0)
    row = {}
    for a in (16.0, 24.0, 40.0):
        mm = m_norm(LAT["mcc"], np.zeros((1, 3)), a)
        best = None
        for fix in (True, False):
            B, P, q, d, val = polish(B0.astype(float), s0, a, fix_d=fix)
            g = float(np.exp(val) / mm - 1)
            s = P / q + d
            if best is None or g < best[0]:
                best = (g, B, P, q, d, s)
        g, B, P, q, d, s = best
        desc = descriptor(B, s, a)
        row[str(a)] = dict(gap_rel=g, lattice=bool(is_lattice(s)), dmax=float(np.abs(d).max()), **desc,
                           B=B.tolist(), P=P.tolist(), q=int(q), d=d.tolist())
        print(f"{name:52s} a={a:4g} gap={g:.6g} lattice={row[str(a)]['lattice']} dmin2={desc['dmin2']:.5f} qmin2={desc['qmin2']:.5f} dmax={np.abs(d).max():.1e}", flush=True)
    out[name] = row
json.dump(out, open("it07_named.json", "w"), indent=1)
