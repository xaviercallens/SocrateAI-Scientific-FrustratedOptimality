#!/usr/bin/env python3
"""L6 (PREREG.md + ADDENDUM_1.md) : loi de rarete, modele des phases aleatoires + Kac-Rice. numpy. Redige avec l'assistance d'une IA.
Usage : l6.py main OUT.json | l6.py k1 | l6.py k3 OUT.json"""
import sys, math, json, time
import numpy as np
PEX = 2000
KK = 65520/691
HS = [9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]   # 9 : hors L6, pour la piste suivante (deuxieme changement de signe)
W = {h: 1 - 24*h/KK for h in HS}
def primes_upto(n):
    s = np.ones(n+1, bool); s[:2] = False
    for i in range(2, int(n**0.5)+1):
        if s[i]: s[i*i::i] = False
    return np.nonzero(s)[0]
def tau_upto(N):
    c = [0]*(N+1); k = 0
    while k*(k+1)//2 <= N: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
    def sq(a):
        r = [0]*(N+1); nz = [(i, x) for i, x in enumerate(a) if x]
        for i, x in nz:
            for j, y in nz:
                if i+j > N: break
                r[i+j] += x*y
        return r
    for _ in range(3): c = sq(c)
    t = [0] + c[:N]; assert t[1:6] == [1, -24, 252, -1472, 4830]; return t
TAU = tau_upto(PEX)
PR_EX = [int(p) for p in primes_upto(PEX)]
def ab(p, sigma, X, full=True):
    """a_p = log du facteur eulerien de G en p pour la phase X, b_p = da/ds."""
    u = sigma - 11; L = math.log(p); v = p**(-u)*X
    a = -np.log(1 - v); b = -L*v/(1 - v)
    if full:
        y = p**(-sigma)*X; c2 = p**(11 - 2*sigma)*X*X; q = 1 - TAU[p]*y + c2
        a = a - np.log(1 - y) + np.log(q); b = b - L*y/(1 - y) + (L*TAU[p]*y - 2*L*c2)/q
    return a, b
def nK(p, mult=1):
    return mult*(256 if p <= 7 else 128 if p <= 50 else 64 if p <= 300 else 32)
def grid(XI, dxi):
    n = int(round(XI/dxi)); x1 = (np.arange(2*n) + 0.5 - n)*dxi; x2 = (np.arange(n) + 0.5)*dxi
    A, B = np.meshgrid(x1, x2, indexing="ij"); return A.ravel(), B.ravel()
def jets_exact(sigma, X1, X2, kmult=1, chunk=1024):
    """Jets (f, df/d eta, laplacien en eta) du produit des fonctions caracteristiques des p <= 2000 ; par blocs (cache)."""
    tabs = []
    for p in PR_EX:
        K = nK(p, kmult); X = np.exp(2j*np.pi*(np.arange(K) + 0.5)/K); a, b = ab(p, sigma, X)
        tabs.append((K, a.real.copy(), a.imag.copy(), b.real.copy(), b.imag.copy(), abs(b)**2))
    outs = [np.empty(X1.size, complex) for _ in range(4)]
    for i0 in range(0, X1.size, chunk):
        x1 = X1[i0:i0+chunk]; x2 = X2[i0:i0+chunk]; M = x1.size
        f0 = np.ones(M, complex); fa = np.zeros(M, complex); fb = np.zeros(M, complex); f2 = np.zeros(M, complex)
        for K, ar, ai, br, bi, b2 in tabs:
            E = np.exp(1j*(np.outer(x1, ar) + np.outer(x2, ai)))
            g0 = E.mean(1); ga = 1j*(E @ br)/K; gb = 1j*(E @ bi)/K; g2 = -(E @ b2)/K
            f2 = f2*g0 + f0*g2 + 2*(fa*ga + fb*gb); fa = fa*g0 + f0*ga; fb = fb*g0 + f0*gb; f0 = f0*g0
        for o, f in zip(outs, (f0, fa, fb, f2)): o[i0:i0+chunk] = f
    return tuple(outs)
CJ = [-1/4, -1/64, -1/576, -11/49152]   # log J0(x) = sum_k CJ[k-1] x^(2k) + O(x^10)
def tail_sums(u, P, cache={}):
    """S[k][j] = somme sur 2000 < p <= P de p^(-2ku) (log p)^j, k = 1..4, j = 0..2."""
    key = int(P)
    if key not in cache: 
        pr = primes_upto(key).astype(float); cache.clear(); cache[key] = pr[pr > PEX]
    pr = cache[key]; L = np.log(pr)
    return [[float(np.sum(pr**(-2*k*u)*L**j)) for j in range(3)] for k in range(1, 5)]
def with_tail(J, S, X1, X2):
    f0, fa, fb, f2 = J; r2 = X1*X1 + X2*X2
    T0 = sum(CJ[k-1]*r2**k*S[k-1][0] for k in range(1, 5))
    c1 = -2*sum(k*CJ[k-1]*r2**(k-1)*S[k-1][1] for k in range(1, 5)); Ta = c1*X1; Tb = c1*X2
    LT = sum(4*k*k*CJ[k-1]*r2**(k-1)*S[k-1][2] for k in range(1, 5))
    t0 = np.exp(T0); ta = Ta*t0; tb = Tb*t0; t2 = (LT + Ta*Ta + Tb*Tb)*t0
    return f0*t0, f2*t0 + f0*t2 + 2*(fa*ta + fb*tb)
def at_point(F, X1, X2, z, dxi):
    return 2*float(np.real(np.sum(F*np.exp(-1j*(X1*z[0] + X2*z[1])))))*dxi*dxi/(2*np.pi)**2
def in_rect(F, X1, X2, R, dxi):
    (a1, b1), (a2, b2) = R
    k1 = (np.exp(-1j*X1*a1) - np.exp(-1j*X1*b1))/(1j*X1); k2 = (np.exp(-1j*X2*a2) - np.exp(-1j*X2*b2))/(1j*X2)
    return 2*float(np.real(np.sum(F*k1*k2)))*dxi*dxi/(2*np.pi)**2
def density_zeros(g0, g2, X1, X2, h, dxi):
    lw = math.log(abs(W[h])); d = 0.0; m = 0.0
    for k in range(3):   # branches k = 0, 1, 2 et, par symetrie, -1, -2, -3
        z = (lw, math.pi*(2*k + 1)); d += 2*at_point(-g2, X1, X2, z, dxi); m += 2*at_point(g0, X1, X2, z, dxi)
    return d, m
PLIST = [2000, 6325, 10**4, 89443, 10**5, 632456, 10**6, 3162278, 10**7, 10**8]
def run_main(out, sigmas, XI=20.0, dxi=0.125, kmult=1, plist=PLIST):
    X1, X2 = grid(XI, dxi); res = {"XI": XI, "dxi": dxi, "kmult": kmult, "P": plist, "sigma": [], "D": [], "mut": [], "border": [], "big": []}
    t0 = time.time(); rho = np.sqrt(X1*X1 + X2*X2)
    for s in sigmas:
        J = jets_exact(s, X1, X2, kmult); rowD = []; rowM = []
        for P in sorted(plist, reverse=True):
            S = tail_sums(s - 11, P) if P > PEX else [[0.0]*3]*4
            g0, g2 = with_tail(J, S, X1, X2); dd = {}; mm = {}
            for h in HS: dd[h], mm[h] = density_zeros(g0, g2, X1, X2, h, dxi)
            rowD.append(dd); rowM.append(mm)
            if P == 6325:
                res["border"].append(float(np.max(abs(g2[rho > 0.9*XI]))/np.max(abs(g2))))
                res["big"].append(in_rect(g0, X1, X2, ((-20, 20), (-20, 20)), dxi))
        res["sigma"].append(s); res["D"].append(rowD[::-1]); res["mut"].append(rowM[::-1])
        print(f"sigma {s:.3f} fait, {time.time()-t0:.0f} s, D(h=10, P=6325) = {res['D'][-1][1][10]:.4e}", file=sys.stderr, flush=True)
        json.dump(res, open(out, "w"))
def run_k1(sigma=11.52, P=6325, n=10**6, seed=20261227):
    XI, dxi = 20.0, 0.125; X1, X2 = grid(XI, dxi); J = jets_exact(sigma, X1, X2); g0, g2 = with_tail(J, tail_sums(sigma - 11, P), X1, X2)
    RS = [((-0.5, 0.5), (-0.5, 0.5)), ((0.0, 2.0), (1.5, 4.5)), ((-2.0, -0.5), (-1.0, 1.0))]
    rng = np.random.default_rng(seed); pr = [int(p) for p in primes_upto(P)]; cnt = [0]*3; sm = [0.0]*3; tot2 = 0.0; ch = 5000
    for _ in range(n//ch):
        Lam = np.zeros(ch, complex); Lp = np.zeros(ch, complex)
        for i0 in range(0, len(pr), 64):
            for p in pr[i0:i0+64]:
                X = np.exp(2j*np.pi*rng.random(ch)); a, b = ab(p, sigma, X, full=(p <= PEX)); Lam += a; Lp += b
        q = abs(Lp)**2; tot2 += float(q.sum())
        for i, ((a1, b1), (a2, b2)) in enumerate(RS):
            m = (Lam.real >= a1) & (Lam.real < b1) & (Lam.imag >= a2) & (Lam.imag < b2); cnt[i] += int(m.sum()); sm[i] += float(q[m].sum())
    ok = True
    print(f"K1 : sigma = {sigma}, P = {P}, {n} tirages ; E|Lambda'|^2 = {tot2/n:.4f}")
    for i, R in enumerate(RS):
        pf = in_rect(g0, X1, X2, R, dxi); qf = in_rect(-g2, X1, X2, R, dxi); pm = cnt[i]/n; qm = sm[i]/n
        e1 = abs(pf/pm - 1); e2 = abs(qf/qm - 1); ok &= e1 < 0.05 and e2 < 0.05
        print(f"  rectangle {R} : probabilite Fourier {pf:.6f} / tirage {pm:.6f} (ecart {e1:.2%}) ; E[|Lambda'|^2 ; R] Fourier {qf:.5f} / tirage {qm:.5f} (ecart {e2:.2%})")
    print("K1 :", "PASS" if ok else "FAIL"); return ok
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "main":
        run_main(sys.argv[2], [round(11.50 + 0.01*i, 2) for i in range(51)] + [round(12.05 + 0.05*i, 2) for i in range(8)])
    elif mode == "k3":
        run_main(sys.argv[2], [round(11.52 + 0.04*i, 2) for i in range(13)], dxi=0.0625, kmult=2, plist=[6325, 89443, 632456])
    elif mode == "k1":
        sys.exit(0 if run_k1() else 1)
