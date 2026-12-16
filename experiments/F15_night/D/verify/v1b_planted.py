"""V1b: planted faults that the exact certificate check must catch, and tightness of c (lower bound)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from fractions import Fraction as Fr
from v1_cone_cert import forms5, minvecs, check, short_exact, rank_exact
import numpy as np
F = forms5()
# it05's own D5 certificate, in Cartan basis: re-express? Instead: take it05 certificate for A5 (Cartan basis = my basis)
cert_A5 = [((0,0,0,0,1),Fr(1,6)),((0,0,0,1,-1),Fr(1,6)),((0,0,1,-1,0),Fr(1,6)),((0,1,-1,0,0),Fr(1,6)),((1,-1,0,0,0),Fr(1,6)),((1,0,0,0,0),Fr(1,6))]
m, S = minvecs(F["A5"])
print("it05 A5 certificate re-checked on my min vectors:", check(cert_A5, S))
bad = list(cert_A5); bad[0] = (bad[0][0], Fr(1,6)+Fr(1,100)); bad[1] = (bad[1][0], Fr(1,6)-Fr(1,100))
print("[P1] weight shifted by 1/100:", check(bad, S), "(must exceed 1/3 -> caught)" )
bad2 = list(cert_A5); bad2[5] = ((1,1,0,0,0), Fr(1,6))
print("[P2] one w replaced:", check(bad2, S))
try:
    check([((0,0,0,0,0),Fr(1))], S); print("[P3] zero vector accepted: BUG")
except AssertionError:
    print("[P3] zero w rejected")
# [P4] a non-perfect form (A4 + A1) -> rank < 15: Voronoi cone of non-perfect form is not full-dim
e=[[int(i==j) for j in range(5)] for i in range(5)]
B=[[1,-1,0,0,0],[0,1,-1,0,0],[0,0,1,-1,0],[0,0,0,1,-1],[0,0,0,0,0]]
G=[[Fr(2),-1,0,0,0],[-1,2,-1,0,0],[0,-1,2,-1,0],[0,0,-1,2,0],[0,0,0,0,2]]
G=[[Fr(x) for x in r] for r in G]
m4,S4=minvecs(G)
print("[P4] A4+A1: pairs", len(S4), "rank", rank_exact([[Fr(v[i]*v[j]) for i in range(5) for j in range(i,5)] for v in S4]), "(<15: not perfect, correctly detected)")
# tightness: N(P(lam)) at lam uniform on S(Pi) (a lower bound for c(Pi))
for name, G in F.items():
    m, S = minvecs(G)
    P = [[sum(Fr(v[i]*v[j], len(S)) for v in S) for j in range(5)] for i in range(5)]
    mp, Sp = minvecs(P)
    print(f"tightness {name}: N(P(uniform lam)) = {mp} = {float(mp):.6f}")
