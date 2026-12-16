"""Verifier: the k=4, a=16 best config is (to 1e-10) a k=2 structure with period t=(1/2,0,1/2). Build that k=2
configuration exactly and compare energies (Poisson code, mpmath)."""
import sys, json, mpmath as mp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from v_energy import load, setup, m_poisson, R2_for, mcc
mp.mp.dps = 60; a = 16
Bf, P, q, d = load(sys.argv[1])
B, s = setup(Bf, P, q, d)
print("fractional points:", [[mp.nstr(x, 15) for x in p] for p in s])
print("p1 - t:", [mp.nstr(s[1][c] - [0.5, 0, 0.5][c], 5) for c in range(3)],
      " p2 - p3 - t:", [mp.nstr(s[2][c] - s[3][c] - [0.5, 0, 0.5][c], 5) for c in range(3)])
b1, b2, b3 = [B[r, :] for r in range(3)]
Bn = mp.matrix([[(b1[c] + b3[c]) / 2 for c in range(3)], [b2[c] for c in range(3)], [b3[c] for c in range(3)]])
xc = [sum(s[2][r] * B[r, c] for r in range(3)) for c in range(3)]
fr = mp.lu_solve(Bn.T, mp.matrix(xc))
s2 = [[mp.mpf(0)] * 3, [fr[i] for i in range(3)]]
R2 = R2_for(a, 60)
m2 = m_poisson(a, Bn, s2, R2)
m4 = m_poisson(a, B, s, R2)
Bm, sm = setup(mcc(), [[0, 0, 0]], 1, None); mM = m_poisson(a, Bm, sm, R2)
print(json.dumps(dict(det_new=mp.nstr(mp.det(Bn), 15), m_k4=mp.nstr(m4, 20), m_k2_reduced=mp.nstr(m2, 20),
      gap_rel_k4=mp.nstr(m4 / mM - 1, 15), gap_rel_k2_reduced=mp.nstr(m2 / mM - 1, 15))))
json.dump(dict(B=[[float(Bn[r, c]) for c in range(3)] for r in range(3)], P=[[0, 0, 0], [0, 0, 0]], q=1,
               d=[[0.0, 0.0, 0.0], [float(fr[i]) for i in range(3)]]), open(sys.argv[2], "w"))
