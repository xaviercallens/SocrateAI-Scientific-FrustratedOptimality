#!/usr/bin/env python3
"""WENG1 : moyenne de Λ_r sur la zone stable de BCT(r). Flottant double (palier X)."""
import numpy as np, itertools, math, json, sys
from scipy.special import loggamma
NQ = int(sys.argv[1]) if len(sys.argv) > 1 else 600
def basis(r):
    B = np.array([[1, 0, 0], [0, 1, 0], [.5, .5, r / 2]]); return B * (2 / r) ** (1 / 3)
def norms(B, N=17.0):
    Bi = np.linalg.inv(B); k = int(math.ceil(math.sqrt(N) * np.abs(Bi).sum(0).max())) + 1
    g = np.array(list(itertools.product(range(-k, k + 1), repeat=3))); v = g @ B; n = (v * v).sum(1)
    return n[(n > 1e-12) & (n <= N)]
xg, wg = np.polynomial.legendre.leggauss(NQ); U = 1.6 * (xg + 1); WU = 1.6 * wg; T_ = np.exp(U)   # t in [1, e^3.2]
def theta_m1(n): return np.exp(-np.pi * np.outer(T_, n)).sum(1)
def gpair(r):
    B = basis(r); return theta_m1(norms(B)), theta_m1(norms(np.linalg.inv(B).T))
def Lam(s, g, h, mass=1.0):
    s = np.atleast_1d(s)[:, None]
    a = (np.exp(s * U) * g * WU).sum(1); b = (np.exp((1.5 - s) * U) * h * WU).sum(1)
    s = s[:, 0]; return a + b - mass * (1 / s + 1 / (1.5 - s))
def family(lo, hi, K=48):
    x, w = np.polynomial.legendre.leggauss(K); L = (np.log(hi) - np.log(lo)) / 2; lr = np.log(lo) + L * (x + 1)
    G = 0; H = 0
    for li, wi in zip(lr, w):
        g, h = gpair(math.exp(li)); G = G + wi * L * g; H = H + wi * L * h
    return G, H, 2 * L
def count(f, s0, s1, t0, t1, n=4000):
    e = [np.linspace(0, 1, n, endpoint=False)]
    z = np.concatenate([s0 + (s1 - s0) * e[0] + 1j * t0, s1 + 1j * (t0 + (t1 - t0) * e[0]), s1 - (s1 - s0) * e[0] + 1j * t1, s0 + 1j * (t1 - (t1 - t0) * e[0])])
    v = f(z); ph = np.unwrap(np.angle(v)); ph = np.append(ph, ph[0] + (np.angle(v[0]) - ph[0]))
    w = (ph[-1] - ph[0] + (np.angle(f(np.array([z[0]]))[0]) - np.angle(v[-1]) + np.pi) % (2 * np.pi) - np.pi) / (2 * np.pi)
    dph = np.diff(np.angle(np.append(v, v[0]))); dph = (dph + np.pi) % (2 * np.pi) - np.pi
    return dph.sum() / (2 * np.pi)
def regions(f):
    d = 0.02; A = (-1.5, 3.0)
    out = {"total": count(f, A[0], A[1], 1, 40), "gauche": count(f, A[0], .75 - d, 1, 40), "bande": count(f, .75 - d, .75 + d, 1, 40),
           "droite": count(f, .75 + d, A[1], 1, 40), "rebelles_droite(Re>3/2)": count(f, 1.5, A[1], 1, 40), "rebelles_gauche(Re<0)": count(f, A[0], 0.0, 1, 40)}
    return {k: round(float(v), 3) for k, v in out.items()}
R = {"NQ": NQ}
G, H, M = family(2 ** -.5, 2.0); F = lambda s: Lam(s, G, H, M)
z = np.array([.3 + 7.1j, 1.9 + 22.4j, -.4 + 33.3j, .75 + 12j, 1.2 + 39j])
R["W1_F"] = float(np.max(np.abs(F(z) - F(1.5 - z)) / np.abs(F(z))))
g1, h1 = gpair(1.0); g2, h2 = gpair(2 ** .5); R["W1_r1_vs_sqrt2"] = float(np.max(np.abs(Lam(z, g1, h1) - Lam(1.5 - z, g2, h2)) / np.abs(Lam(z, g1, h1))))
Gn, Hn, Mn = family(.75, 1.3); Fn = lambda s: Lam(s, Gn, Hn, Mn); R["temoin_negatif_W1"] = float(np.max(np.abs(Fn(z) - Fn(1.5 - z)) / np.abs(Fn(z))))
ga, ha = gpair(2 ** .25); line = .75 + 1j * np.linspace(1, 40, 20000)
la = Lam(line, ga, ha); fl = F(line)
R["W2_autodual_reel"] = float(np.max(np.abs(la.imag) / np.abs(la))); R["W2_F_reel"] = float(np.max(np.abs(fl.imag) / np.abs(fl)))
R["F_zeros_sur_droite_par_signe"] = int(np.sum(np.diff(np.sign(fl.real)) != 0)); R["autodual_zeros_sur_droite_par_signe"] = int(np.sum(np.diff(np.sign(la.real)) != 0))
R["F"] = regions(F); R["temoin_negatif"] = regions(Fn)
for k, r in (("0.85", .85), ("1", 1.0), ("2^(1/4)", 2 ** .25), ("sqrt2", 2 ** .5), ("1.7", 1.7)):
    g, h = gpair(r); R["r=" + k] = regions(lambda s, g=g, h=h: Lam(s, g, h))
json.dump(R, open(f"RESULT_WENG1_NQ{NQ}.json", "w"), indent=1)
for k, v in R.items(): print(k, ":", v)
