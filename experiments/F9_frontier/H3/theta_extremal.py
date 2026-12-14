"""Exact extremal theta series (ranks 24, 48, 72) and normalised coefficients b(n) = a(n) / (c_k n^(k-1)).
theta = E_4^(3m) + sum_{i=1..m} x_i E_4^(3(m-i)) Delta^i with a(1) = ... = a(m) = 0 (integers, exact).
c_k = -2k/B_k (Eisenstein constant), so b(n) = sigma_{k-1}(n)/n^(k-1) + (cusp part)/(c_k n^(k-1)).
Run: python -I theta_extremal.py   (writes theta_b_{rank}.json; floats are Tier X exports of exact rationals)
"""
import json, sys
from fractions import Fraction
from flint import fmpz_poly, fmpq
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50000


def sigma_list(j, n):
    s = [0] * (n + 1)
    for d in range(1, n + 1):
        dj = d ** j
        for m in range(d, n + 1, d):
            s[m] += dj
    return s


def delta_poly(n):   # Delta as a q-series, coefficient list index = power of q
    c = [0] * (n + 1)
    m = 0
    while m * (m + 1) // 2 <= n:
        c[m * (m + 1) // 2] = (-1) ** m * (2 * m + 1)
        m += 1
    P = fmpz_poly(c)
    for _ in range(3):
        P = P.mul_low(P, n + 1)
    return fmpz_poly([0] + [int(x) for x in P.coeffs()][:n])


def powl(P, e, n):
    R = fmpz_poly([1])
    for _ in range(e):
        R = R.mul_low(P, n + 1)
    return R


def bern(n):
    """Bernoulli numbers by the standard recurrence sum_{j<=m} C(m+1,j) B_j = 0 (exact)."""
    from math import comb
    Bs = [Fraction(1)]
    for m in range(1, n + 1):
        Bs.append(-sum(comb(m + 1, j) * Bs[j] for j in range(m)) / (m + 1))
    return Bs[n]


assert bern(12) == Fraction(-691, 2730)
s3 = sigma_list(3, N)
E4 = fmpz_poly([1] + [240 * s3[m] for m in range(1, N + 1)])
D = delta_poly(N)
KNOWN = {1: {2: 196560, 3: 16773120}, 2: {3: 52416000, 4: 39007332000}, 3: {4: 6218175600}}
for m in (1, 2, 3):
    k = 12 * m
    basis = [powl(E4, 3 * (m - i), N).mul_low(powl(D, i, N), N + 1) for i in range(m + 1)]
    th = basis[0]
    xs = []
    for i in range(1, m + 1):          # basis[i] = q^i + ..., kill a(i) in turn
        x = -int(th[i])
        xs.append(x)
        th = th + x * basis[i]
    a = [int(th[n]) for n in range(N + 1)]
    assert a[0] == 1 and all(a[n] == 0 for n in range(1, m + 1)) and all(v >= 0 for v in a)
    for n, v in KNOWN[m].items():
        assert a[n] == v, (m, n, a[n])
    Bk = bern(k)
    ck = Fraction(-2 * k) / Bk
    sg = sigma_list(k - 1, 60)
    # cusp part must be small against the Eisenstein part: |a(n)/(c sigma(n)) - 1| at n = 50
    r50 = float(Fraction(a[50]) / (ck * sg[50]) - 1)
    b = [0.0] + [float(Fraction(a[n]) / (ck * n ** (k - 1))) for n in range(1, N + 1)]
    print(f"rank {2*k}: x = {xs}; a(m+1..m+3) = {a[m+1:m+4]}; c_k = {ck}; a(50)/(c sigma(50)) - 1 = {r50:.3e}; b(m+1..m+4) = {b[m+1:m+5]}")
    json.dump({"rank": 2 * k, "k": k, "m": m, "N": N, "x": [str(v) for v in xs], "a_first": [str(v) for v in a[:12]], "ck": str(ck), "b": b},
              open(f"theta_b_{2*k}.json", "w"))
