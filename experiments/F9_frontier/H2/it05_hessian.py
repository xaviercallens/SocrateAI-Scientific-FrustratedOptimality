"""it5-it6: gradient (must vanish) and Hessian of T_a at mcc, FCC, BCC in Arb (Tier B), scale-free units
(divided by T_a(mcc) - 2). Negative control: for small a the Hessian at mcc must NOT be positive definite."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, fmpq
import arbtheta as T, hess as Hs
names = ["Bain", "x2-y2", "xy", "xz", "yz"]
out = {}
def report(lat, a):
    A, C = T.LAT[lat]
    g, H = Hs.T_grad_hess(arb(a), A, C)
    scale = T.theta_m1(arb(a), A, C) + T.theta_m1(arb(a), 2 / A, 4 / C)      # T_a(L) - 2
    gn = [x / scale for x in g]; Hn = [[x / scale for x in row] for row in H]
    gl = Hs.gershgorin_lower(Hn)
    offmax = max(float(abs(Hn[i][j]).upper()) for i in range(5) for j in range(5) if i != j)
    gmax = max(float(abs(x).upper()) for x in gn)
    diag = [float(Hn[i][i].mid()) for i in range(5)]
    pd = all(x > 0 for x in gl)
    notpd = any(Hn[i][i] < 0 for i in range(5))
    print(f"{lat} a={a}: |grad|/(T-2) <= {gmax:.2e}; diag Hess/(T-2) = " + ", ".join(f"{n}:{d:.6g}" for n, d in zip(names, diag))
          + f"; max|offdiag| <= {offmax:.1e}; PD certified: {pd}; not-PD certified: {notpd}")
    out[f"{lat}_{a}"] = {"grad_max": gmax, "diag": diag, "offdiag_max": offmax, "PD": bool(pd), "notPD": bool(notpd),
                         "gersh_lower": [float(x.lower()) for x in gl]}
    return gn, Hn, pd, notpd
for a in ("1.327", "3", "6", "9", "10", "10.7", "10.8", "12", "16", "24", "30"):
    gn, Hn, pd, notpd = report("mcc", a)
for a in ("1.327", "3", "6", "10.7", "12", "16", "24", "30"):
    report("FCC", a)
    report("BCC", a)
# control: gradient at a generic Bain point must NOT vanish (the gradient code can see a non-zero gradient)
A, C = T.bain(arb("1.1"))
g, H = Hs.T_grad_hess(arb(12), A, C)
print("control, Bain point c/a = 1.1, a = 12: gradient along Bain =", g[0].str(10), " non-zero certified:", bool(g[0] > 0 or g[0] < 0))
assert g[0] > 0 or g[0] < 0
# control: Bain derivative of T by finite differences of the certified theta (independent of hess.py)
def Tm2(a, u):
    A, C = T.bain(u); return T.theta_m1(arb(a), A, C) + T.theta_m1(arb(a), 2 / A, 4 / C)
# exp(t E1) scales x,y by e^{t/sqrt6}, z by e^{-2t/sqrt6}: c/a multiplied by e^{-3t/sqrt6}
h = arb(10) ** -25; s6 = arb(6).sqrt(); u0 = arb(2).root(4)
for a in ("6", "12"):
    f = lambda t: Tm2(a, u0 * (-3 * t / s6).exp())
    d2 = (f(h) - 2 * f(arb(0)) + f(-h)) / (h * h) / f(arb(0))
    g_, H_ = Hs.T_grad_hess(arb(a), *T.LAT["mcc"])
    print(f"control, a={a}: Bain second derivative/(T-2) by finite differences {d2.str(12)}  vs Hessian {(H_[0][0]/f(arb(0))).str(12)}")
# a_h: sign change of the Bain eigenvalue at mcc (the other diagonal entries are reported on the same grid)
lo, hi = fmpq(1), fmpq(12)
def bain_eig(a): 
    g, H = Hs.T_grad_hess(arb(a), *T.LAT["mcc"]); return H[0][0], H
assert bain_eig(lo)[0] < 0 and bain_eig(hi)[0] > 0
while hi - lo > fmpq(1, 10 ** 20):
    mid = (lo + hi) / 2; v = bain_eig(mid)[0]
    if v < 0: lo = mid
    elif v > 0: hi = mid
    else: break
print("a_h (a zero of the Bain eigenvalue at mcc) in [", arb(lo).str(25, radius=False), ",", arb(hi).str(25, radius=False), "]")
out["a_h"] = [str(lo), str(hi), arb(lo).str(25, radius=False)]
# PD on the whole interval [x0, 30]: by symmetry the Hessian is EXACTLY diagonal in the basis E1..E5 (RESULT.md, Lemma H:
# odd moments vanish and M(e1,e2,e3) = M(e2,e1,e3)); so positive definiteness <=> the 5 diagonal entries are > 0.
# First version (Gershgorin with interval a on the full matrix) was discarded: > 230 CPU s without finishing, because the
# exactly-cancelling off-diagonal entries get a radius comparable to the largest eigenvalue under interval evaluation.
def diag_cover(x0, x1):
    stack = [(x0, x1)]; n = 0; minratio = None
    while stack:
        u, v = stack.pop()
        ball = arb((u + v) / 2, (v - u) / 2)
        A, C = T.LAT["mcc"]
        m1 = Hs.Moments(ball, A, C); m2 = Hs.Moments(ball, 2 / A, 4 / C)
        CB = [Hs.conj(S) for S in Hs.BASIS]
        d = [m1.hess(Hs.BASIS[i], Hs.BASIS[i]) + m2.hess(CB[i], CB[i]) for i in range(5)]
        if all(x > 0 for x in d): n += 1
        else:
            assert v - u > fmpq(1, 10 ** 10), ("stall", u, v)
            m = (u + v) / 2; stack += [(u, m), (m, v)]
    return n
x0 = fmpq(107, 10)
n = diag_cover(x0, fmpq(30))
print(f"Hessian of T_a at mcc: all 5 diagonal entries > 0 for every a in [10.7, 30] (interval a): {n} pieces", flush=True)
out["pd_cover"] = {"from": str(x0), "to": "30", "pieces": n}
x1 = hi + fmpq(1, 10 ** 6)
n = diag_cover(x1, x0)
print(f"   and on [a_h + 1e-6, 10.7]: {n} pieces", flush=True)
out["pd_cover_low"] = {"from": str(x1), "to": str(x0), "pieces": n}
json.dump(out, open("it05_hessian.json", "w"), indent=1)
