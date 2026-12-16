"""F13-T1: Arb evaluation (Tier B) of the centre constant of F12-H4 Lemma 6 at a dyadic a0 for given xi (no leaves).
If positive, Lemma 6 + Lemma 5 give V_a(L(S)) > V_a(mcc) for every a >= a0 and every S != 0 with max_k |X_k| <= xi,
X_k = t0 x_k(S), t0 = pi a0. Code copied from cert_near.py (centre lemma block), constants from arbcommon.py.
usage: centre_only.py a0 xi_num xi_den     (xi = xi_num / xi_den, exact rational)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq
from arbcommon import *
a0f = float(sys.argv[1]); assert a0f * 1024 == int(a0f * 1024)
a0 = arb(a0f); xi_ = arb(fmpq(int(sys.argv[2]), int(sys.argv[3])))
t0 = arb.pi() * a0
X, M = forms()
for i in range(5):
    assert absub(sum((X[k][i] for k in range(8)), arb(0))) < arb(10) ** -50
eps0, Tt0 = shell_constants(a0)
cl = Tt0 / (16 * t0)
nM = [[dot(M[k][i], M[k][i]).sqrt() for i in range(5)] for k in range(8)]
def phi(s): return ((s.exp() - 1 - s) / (s * s))
zmax = [xi_, 2 * xi_, xi_, xi_, xi_]
sig_c = ub((zmax[0] / P_ + (4 * zmax[1] ** 2 + 4 * zmax[2] ** 2 + 2 * SQ2 * (zmax[3] ** 2 + zmax[4] ** 2)).sqrt()) / t0)
ph_c = ub(phi(sig_c))
psimax = ub(ph_c / t0 * max(dot(nM[k], zmax) for k in range(8)) ** 2)
rhomax = (4 + SQ2) / (3 - 2 * SQ2)
kappaF = arb(3) / 2 / (3 - 2 * SQ2)
centre = HALF - (xi_ + psimax) / 6 - (ph_c * rhomax / t0) * (1 + xi_ + (xi_ + psimax) * (2 * xi_ + psimax) / 6) - 8 * cl * ph_c * kappaF
print(f"a0 = {a0f!r} xi = {sys.argv[2]}/{sys.argv[3]}: t0 = {t0.str(15)} eps(a0) <= {eps0.str(6)} Ttilde(a0) <= {Tt0.str(6)}")
print("centre lemma: sigma <=", sig_c.str(6), " phi <=", ph_c.str(8), " psi_max <=", psimax.str(6), " margin =", centre.str(10), " positive:", centre > 0)
print("CENTRE CERTIFICATE", "PASSED" if centre > 0 else "FAILED")
