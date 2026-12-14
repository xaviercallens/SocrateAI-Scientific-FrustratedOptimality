"""F6x (exploratoire, Tier C) : estimation de sup Re(rho) de Z(s) = sum a(n) n^-s par le tore de Kronecker.

Bohr/Kronecker : les log p sont indépendants sur Q, donc {(p^{-it})_p : t} est dense dans le tore ; l'adhérence de
{Z(sigma+it)} est l'image de H(sigma, theta) = sum_n a(n) n^-sigma exp(i sum_p v_p(n) theta_p). On minimise
|H_N| (n <= N) sur theta et on compare au reste exact R_N(sigma) = sum_{n>N} a(n) n^-sigma (a(n) >= 0).
Le minimum trouvé est un MAJORANT du vrai minimum ; si min_trouvé <= R_N, un zéro est plausible à cette abscisse.
Ne certifie rien.
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "F1_leech_zeros")); os.chdir(HERE)
import numpy as np
from scipy.optimize import least_squares
from mpmath import mp, mpf, zeta
import leech_zeta as L
mp.dps = 30
N = 400
TAU = L.tau_list(N)
a = [0]*(N+1)
for n in range(1, N+1): a[n] = 65520*(L.sigma(n, 11) - TAU[n])//691
assert a[2] == 196560 and a[3] == 16773120 and min(a) >= 0
primes = [p for p in range(2, N+1) if all(p % q for q in range(2, int(p**0.5)+1))]
V = np.zeros((N+1, len(primes)))
for n in range(2, N+1):
    m = n
    for k, p in enumerate(primes):
        while m % p == 0: V[n, k] += 1; m //= p
A = np.array([float(x) for x in a])
ns = np.arange(N+1, dtype=float)
def tail(sig):   # reste exact R_N(sigma), via Z(sigma) = sum_n a(n) n^-sigma (réel, positif)
    s = mpf(sig)
    Z = mpf(65520)/691*(zeta(s)*zeta(s-11) - sum(TAU2[n]*mpf(n)**(-s) for n in range(1, NT+1)))
    return float(Z - sum(mpf(a[n])*mpf(n)**(-s) for n in range(2, N+1)))
NT = 1500
TAU2 = L.tau_list(NT)
def resid(theta, w):
    ph = V @ theta
    h = (w * np.exp(1j*ph)).sum()
    return np.array([h.real, h.imag])
def best(sig, starts, rng):
    w = np.zeros(N+1); w[2:] = A[2:] * ns[2:]**(-sig)
    bestv = np.inf; bt = None
    for _ in range(starts):
        th0 = rng.uniform(0, 2*np.pi, len(primes))
        r = least_squares(resid, th0, args=(w,), method="lm" if False else "trf", xtol=1e-14, ftol=1e-14, gtol=1e-14, max_nfev=300)
        v = float(np.hypot(*r.fun))
        if v < bestv: bestv, bt = v, r.x
    return bestv
rng = np.random.default_rng(20261214)
out = []
print("sigma    min trouvé       reste R_N       min <= R_N ?")
for sig in (12.696, 12.70, 12.80, 12.90, 13.00, 13.10, 13.20, 13.30, 13.40):
    t0 = time.time(); m = best(sig, 200, rng); R = tail(sig)
    ok = m <= R
    print(f"{sig:6.3f}  {m:.4e}   {R:.4e}   {'oui' if ok else 'non'}   ({time.time()-t0:.0f}s)", flush=True)
    out.append({"sigma": sig, "min_found": m, "tail": R, "plausible": bool(ok)})
json.dump({"N": N, "starts": 200, "seed": 20261214, "rows": out}, open("kronecker_torus_output.json", "w"), indent=1)
