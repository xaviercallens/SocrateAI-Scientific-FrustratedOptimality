"""Arb certificate of the near zone (Tier B): re-checks every leaf of near_bb.py and the exact coverage of the root box.
usage: cert_near.py near.txt   (F13-T1 copy: a0 may be any dyadic number with <= 10 fractional bits)
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq
from arbcommon import *

lines = open(sys.argv[1]).read().split("\n")
hd = lines[0].split(); d = {hd[i]: float(hd[i + 1]) for i in range(0, len(hd), 2)}
lo, hi, code = [], [], []
for ln in lines[1:]:
    if not ln: continue
    p = ln.split(); v = [float.fromhex(x) for x in p[:10]]
    lo.append(tuple(v[:5])); hi.append(tuple(v[5:])); code.append(int(p[10]))
assert len(lo) == int(d["total"])
a0 = arb(d["a0"]); Zt, Zp, xi = d["Zt"], d["Zp"], arb(fmpq(int(round(d["xi"] * 1000)), 1000))
assert d["a0"] * 1024 == int(d["a0"] * 1024) and int(d["open"]) == 0   # F13-T1: dyadic a0 allowed (exact in Arb)
t0 = arb.pi() * a0
X, M = forms()
# structural checks: the 8 forms sum to zero; entries of X are 0, +-1, +-sqrt2
for i in range(5):
    assert absub(sum((X[k][i] for k in range(8)), arb(0))) < arb(10) ** -50
eps0, Tt0 = shell_constants(a0)
cl = Tt0 / (16 * t0)
print("t0 =", t0.str(20), " eps(a0) <=", eps0.str(8), " Ttilde(a0) <=", Tt0.str(8))
nM = [[dot(M[k][i], M[k][i]).sqrt() for i in range(5)] for k in range(8)]
aX = [[abs(X[k][i]) for i in range(5)] for k in range(8)]

def phi(s): return ((s.exp() - 1 - s) / (s * s))

def box_consts(l, h):
    am = [max(abs(l[i]), abs(h[i])) for i in range(5)]
    am = [arb(x) for x in am]
    perp2 = 4 * am[1] ** 2 + 4 * am[2] ** 2 + 2 * SQ2 * (am[3] ** 2 + am[4] ** 2)
    sig = ub((am[0] / P_ + perp2.sqrt()) / t0)
    ph = ub(phi(sig))
    fro2 = 3 * am[0] ** 2 / (2 * P_ ** 2) + perp2
    return ph, ub(1 + cl * ph * fro2)

def check_leaf(l, h, cd):
    c = [(arb(float(l[i])) + arb(float(h[i]))) / 2 for i in range(5)]
    dl = [(arb(float(h[i])) - arb(float(l[i]))) / 2 for i in range(5)]
    Xc = [dot(X[k], c) for k in range(8)]
    Xr = [dot(aX[k], dl) for k in range(8)]
    if cd == 1:
        return all(abs(Xc[k]) + Xr[k] <= xi for k in range(8))
    ph, rhs = box_consts(l, h)
    q = ph / t0
    cM = [tuple(sum((c[i] * M[k][i][j] for i in range(5)), arb(0)) for j in range(3)) for k in range(8)]
    rM = [dot(nM[k], dl) for k in range(8)]
    if cd == 2:
        w = [(Xc[k] - q * dot(cM[k], cM[k])).exp() / 8 for k in range(8)]
        LB = sum(w, arb(0))
        for i in range(5):
            g = sum((w[k] * (X[k][i] - 2 * q * dot(cM[k], M[k][i])) for k in range(8)), arb(0))
            LB -= abs(g) * dl[i]
        LB -= q * sum((w[k] * rM[k] ** 2 for k in range(8)), arb(0))
        return LB > rhs
    if cd == 3:
        LB0 = sum(((Xc[k] - Xr[k] - q * (dot(cM[k], cM[k]).sqrt() + rM[k]) ** 2).exp() for k in range(8)), arb(0)) / 8
        return LB0 > rhs
    return False

ts = time.time(); bad = 0
for n in range(len(lo)):
    if not check_leaf(lo[n], hi[n], int(code[n])): bad += 1
print(f"leaves re-checked with Arb: {len(lo)}, failures: {bad}, {time.time() - ts:.0f}s")

# exact coverage of the root box by the bisection tree (split = first coordinate of maximal width)
leafset = {(tuple(lo[n]), tuple(hi[n])) for n in range(len(lo))}
assert len(leafset) == len(lo)
root = ((-Zt, 0.0, -Zp, 0.0, 0.0), (Zt, Zp, Zp, Zp, Zp))
stack, used = [root], 0
while stack:
    l, h = stack.pop()
    if (l, h) in leafset: used += 1; continue
    wd = [h[i] - l[i] for i in range(5)]; j = wd.index(max(wd)); mid = (l[j] + h[j]) / 2
    assert l[j] < mid < h[j] and wd[j] > 1e-9, "coverage failure"
    stack.append((l, h[:j] + (mid,) + h[j + 1:])); stack.append((l[:j] + (mid,) + l[j + 1:], h))
print("coverage: root box", root, "is exactly the union of", used, "leaves (all leaves used:", used == len(lo), ")")

# centre lemma constants (see RESULT.md, Lemma 4)
xi_ = xi
zmax = [xi_, 2 * xi_, xi_, xi_, xi_]                      # |tau|,|alpha|,|beta|,|gamma| <= xi, |d| <= 2 xi on {max|X_k| <= xi}
sig_c = ub((zmax[0] / P_ + (4 * zmax[1] ** 2 + 4 * zmax[2] ** 2 + 2 * SQ2 * (zmax[3] ** 2 + zmax[4] ** 2)).sqrt()) / t0)
ph_c = ub(phi(sig_c))
psimax = ub(ph_c / t0 * max(dot(nM[k], zmax) for k in range(8)) ** 2)
rhomax = (4 + SQ2) / (3 - 2 * SQ2)                        # max of Q2/Q1 (Bain direction)
kappaF = arb(3) / 2 / (3 - 2 * SQ2)                       # ||t0 S||_F^2 <= kappaF * sum_k X_k^2
centre = HALF - (xi_ + psimax) / 6 - (ph_c * rhomax / t0) * (1 + xi_ + (xi_ + psimax) * (2 * xi_ + psimax) / 6) - 8 * cl * ph_c * kappaF
print("centre lemma: sigma <=", sig_c.str(6), " phi <=", ph_c.str(8), " psi_max <=", psimax.str(6), " margin =", centre.str(10), " positive:", centre > 0)
ok = (bad == 0) and (used == len(lo)) and bool(centre > 0)
print("NEAR CERTIFICATE", "PASSED" if ok else "FAILED", f"for a0 = {d['a0']!r}, zone |tau| <= {Zt}, |d|,|alpha|,|beta|,|gamma| <= {Zp}")
