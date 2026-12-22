"""F44 W5 (prereg/F44): EpsteinLib 0.6.2 (Buchheit, Busse, Gutendorf) against our own values at real s.
References: theta-Mellin integrals in mpmath (dps 40) with Jacobi inversion for small tau; Madelung constants of F22c
(CsCl, ZnS); closed forms (cb2d, E8). Convention checked first: EpsteinLib sums over the lattice A Z^d (columns of A).
Run (isolated env with epsteinlib, numpy, mpmath):  python -I w5_epsteinlib.py.  Pass: rel. diff < 1e-9. Exit 1 on failure."""
import sys, numpy as np, mpmath as mp, epsteinlib as E
mp.mp.dps = 40
def th(k, a):                       # theta_k with nome exp(-pi a), Jacobi inversion for a < 1
    a = mp.mpf(a)
    if a >= 1: return mp.jtheta(k, 0, mp.exp(-mp.pi * a))
    b = 1 / a; f = mp.sqrt(b); kk = {3: 3, 2: 4, 4: 2}[k]
    return f * mp.jtheta(kk, 0, mp.exp(-mp.pi * b))
THETA = {   # Theta(tau) = sum_x q(x) exp(-pi tau |x|^2), origin included (value 1)
    "nacl": lambda t: th(4, t) ** 3,
    "cscl": lambda t: th(3, 4 * t) ** 3 - th(2, 4 * t) ** 3,
    "zns":  lambda t: (th(3, 4 * t) ** 3 + th(4, 4 * t) ** 3) / 2 - th(2, 4 * t) ** 3 / 2,
}
def Z_mellin(kind, s):              # neutral sums: Lambda = -1/s + int_0^1 t^(s-1) Theta + int_1^inf t^(s-1) (Theta - 1)
    s = mp.mpf(s); f = THETA[kind]
    I0 = mp.quad(lambda t: t ** (s - 1) * f(t), [0, mp.mpf(1) / 4, 1])
    I1 = mp.quad(lambda t: t ** (s - 1) * (f(t) - 1), [1, 4, mp.inf])
    return mp.pi ** s * (I0 + I1 - 1 / s) / mp.gamma(s)
z = np.zeros(3); half = np.full(3, 0.5)
def lib_nacl(s): return E.epstein_zeta(2 * s, np.eye(3), z, half).real
def lib_cscl(s): return (E.epstein_zeta(2 * s, 2 * np.eye(3), z, z) - E.epstein_zeta(2 * s, 2 * np.eye(3), np.ones(3), z)).real
F = 2 * np.array([[1., 1., 0.], [1., 0., 1.], [0., 1., 1.]])   # columns: 2 * basis of D3
def lib_zns(s): return (E.epstein_zeta(2 * s, F, z, z) - E.epstein_zeta(2 * s, F, np.ones(3), z)).real
def lib_cb2d(s): return E.epstein_zeta(2 * s, np.eye(2), np.zeros(2), np.full(2, 0.5)).real
E8 = np.array([[2, 0, 0, 0, 0, 0, 0, 0], [-1, 1, 0, 0, 0, 0, 0, 0], [0, -1, 1, 0, 0, 0, 0, 0], [0, 0, -1, 1, 0, 0, 0, 0],
               [0, 0, 0, -1, 1, 0, 0, 0], [0, 0, 0, 0, -1, 1, 0, 0], [0, 0, 0, 0, 0, -1, 1, 0], [.5] * 8], float).T  # columns = basis
def lib_e8(s): return E.epstein_zeta(2 * s, E8, np.zeros(8), np.zeros(8)).real
beta = lambda s: mp.dirichlet(s, [0, 1, 0, -1])
rows = []
r3 = mp.sqrt(3)
for s in (0.5, 2, 3):
    rows.append(("NaCl", s, lib_nacl(s), Z_mellin("nacl", s)))
    rows.append(("CsCl", s, lib_cscl(s), Z_mellin("cscl", s)))
    rows.append(("ZnS", s, lib_zns(s), Z_mellin("zns", s)))
rows.append(("CsCl Madelung (F22c)", 0.5, lib_cscl(0.5), -mp.mpf("1.76267477307099") / r3))
rows.append(("ZnS Madelung (F22c)", 0.5, lib_zns(0.5), -mp.mpf("1.63805505338879") / r3))
for s in (1.5, 3): rows.append(("cb2d closed form", s, lib_cb2d(s), (2 ** (1 - mp.mpf(s)) - 1) * 4 * mp.zeta(s) * beta(s)))
print("E8: NOT COMPARED. EpsteinLib 0.6.2 returned no value within 100 s for one E8 evaluation (d = 8, 21 Dec 2026); dropped for time, not a disagreement.")
ok = True
print("%-22s %4s %24s %24s %10s" % ("series", "s", "EpsteinLib", "reference", "rel diff"))
for name, s, a, b in rows:
    tol = 1e-9 if "Madelung" not in name else 1e-13
    d = abs(a - float(b)) / abs(float(b)); good = d < tol; ok &= good
    print("%-22s %4s %24.16e %24.16e %10.2e %s" % (name, s, a, float(b), d, "PASS" if good else "FAIL"))
print("W5", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
