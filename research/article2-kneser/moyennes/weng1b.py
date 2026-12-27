#!/usr/bin/env python3
"""WENG1b : même calcul que WENG1, avec rotation du contour de Mellin (t = x·e^{iφ}) pour éviter la perte de précision.
Λ(s) = e^{iφs}·B(s), B(s) = ∫_1^∞(θ_L(xe^{iφ})-1)x^{s-1}dx + e^{-3iφ/2}∫_1^∞(θ_{L*}(xe^{-iφ})-1)x^{1/2-s}dx + e^{-3iφ/2}/(s-3/2) - 1/s.
φ = +(π/2-δ) pour Im s > 0, −(π/2-δ) pour Im s < 0. Les zéros de Λ sont ceux de B."""
import numpy as np, itertools, math, json, sys
NQ = int(sys.argv[1]) if len(sys.argv) > 1 else 2500; DEL = float(sys.argv[2]) if len(sys.argv) > 2 else 0.35
NCUT = 50.0; UMAX = math.log(60 / (math.pi * math.sin(DEL)))
def basis(r): return np.array([[1, 0, 0], [0, 1, 0], [.5, .5, r / 2]]) * (2 / r) ** (1 / 3)
def norms(B, N=NCUT):
    Bi = np.linalg.inv(B); k = int(math.ceil(math.sqrt(N) * np.abs(Bi).sum(0).max())) + 1
    g = np.array(list(itertools.product(range(-k, k + 1), repeat=3))); v = g @ B; n = (v * v).sum(1)
    n = n[(n > 1e-12) & (n <= N)]; u, c = np.unique(np.round(n, 11), return_counts=True); return u, c
xg, wg = np.polynomial.legendre.leggauss(NQ); U = UMAX / 2 * (xg + 1); WU = UMAX / 2 * wg; X = np.exp(U)
def th(nc, phi):
    u, c = nc; tau = X * np.exp(1j * phi); out = np.zeros(len(X), complex)
    for i in range(0, len(u), 200): out += (np.exp(-np.pi * np.outer(tau, u[i:i + 200])) * c[i:i + 200]).sum(1)
    return out
PHI = math.pi / 2 - DEL
def gpair(r):
    B = basis(r); a, b = norms(B), norms(np.linalg.inv(B).T)
    return {+1: (th(a, PHI), th(b, -PHI)), -1: (th(a, -PHI), th(b, PHI))}
def Bfun(s, gp, mass=1.0):
    s = np.atleast_1d(np.asarray(s, complex)); out = np.empty(len(s), complex)
    for sg in (+1, -1):
        m = (np.sign(s.imag) >= 0) if sg == 1 else (s.imag < 0)
        if not m.any(): continue
        g, h = gp[sg]; phi = sg * PHI; ss = s[m][:, None]
        a = (np.exp(ss * U) * g * WU).sum(1); b = (np.exp((.5 - ss + 1) * U) * h * WU).sum(1)   # x^{1/2-s}·dx = x^{3/2-s} du
        e = np.exp(-1.5j * phi); ss = ss[:, 0]
        out[m] = a + e * b + mass * (e / (ss - 1.5) - 1 / ss)
    return out
def family(lo, hi, K=40):
    x, w = np.polynomial.legendre.leggauss(K); L = (math.log(hi) - math.log(lo)) / 2; lr = math.log(lo) + L * (x + 1)
    acc = {+1: [0, 0], -1: [0, 0]}
    for li, wi in zip(lr, w):
        gp = gpair(math.exp(li))
        for k in (1, -1): acc[k][0] = acc[k][0] + wi * L * gp[k][0]; acc[k][1] = acc[k][1] + wi * L * gp[k][1]
    return {k: tuple(v) for k, v in acc.items()}, 2 * L
def winding(f, s0, s1, t0, t1, n=3000):
    e = np.linspace(0, 1, n, endpoint=False)
    z = np.concatenate([s0 + (s1 - s0) * e + 1j * t0, s1 + 1j * (t0 + (t1 - t0) * e), s1 - (s1 - s0) * e + 1j * t1, s0 + 1j * (t1 - (t1 - t0) * e)])
    v = f(z); d = np.diff(np.angle(np.append(v, v[0]))); d = (d + np.pi) % (2 * np.pi) - np.pi; return float(d.sum() / (2 * np.pi))
def regions(f, T1=40):
    D = .02; A = (-1.5, 3.0)
    o = {"total": winding(f, A[0], A[1], 1, T1), "gauche": winding(f, A[0], .75 - D, 1, T1), "bande": winding(f, .75 - D, .75 + D, 1, T1),
         "droite": winding(f, .75 + D, A[1], 1, T1), "rebelles(Re>3/2)": winding(f, 1.5, A[1], 1, T1), "miroir(Re<0)": winding(f, A[0], 0, 1, T1)}
    return {k: round(v, 3) for k, v in o.items()}
R = {"NQ": NQ, "delta": DEL}
z = np.array([.3 + 7.1j, 1.9 + 22.4j, -.4 + 33.3j, .75 + 12j, 1.2 + 39j])
def fe_err(f1, f2, m1=1, m2=1):   # |Λ1(s)/Λ2(3/2-s) - 1| ; Λ = e^{iφs}B
    r = f1(z) / f2(1.5 - z) * np.exp(1.5j * PHI); return float(np.max(np.abs(r - 1)))
FG, M = family(2 ** -.5, 2.0); F = lambda s: Bfun(s, FG, M)
R["W1_F"] = fe_err(F, F)
p1, p2 = gpair(1.0), gpair(2 ** .5); R["W1_r1_vs_sqrt2"] = fe_err(lambda s: Bfun(s, p1), lambda s: Bfun(s, p2))
FN, MN = family(.75, 1.3); Fn = lambda s: Bfun(s, FN, MN); R["temoin_negatif_W1"] = fe_err(Fn, Fn)
pa = gpair(2 ** .25); line = .75 + 1j * np.linspace(1, 40, 40000); rot = np.exp(1j * PHI * .75)
la = Bfun(line, pa) * rot; fl = F(line) * rot
R["W2_autodual_reel"] = float(np.median(np.abs(la.imag) / np.abs(la))); R["W2_F_reel"] = float(np.median(np.abs(fl.imag) / np.abs(fl)))
R["F_zeros_droite_signe"] = int(np.sum(np.diff(np.sign(fl.real)) != 0)); R["autodual_zeros_droite_signe"] = int(np.sum(np.diff(np.sign(la.real)) != 0))
R["F"] = regions(F); R["temoin_negatif"] = regions(Fn)
for k, r in (("0.85", .85), ("1", 1.0), ("2^(1/4)", 2 ** .25), ("sqrt2", 2 ** .5), ("1.7", 1.7)):
    gp = gpair(r); R["r=" + k] = regions(lambda s, gp=gp: Bfun(s, gp))
json.dump(R, open(f"RESULT_WENG1b_NQ{NQ}_d{DEL}.json", "w"), indent=1)
for k, v in R.items(): print(k, ":", v)
