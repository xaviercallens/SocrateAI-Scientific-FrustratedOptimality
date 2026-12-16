"""Second, independent computation of the numbers quoted in the section "Physical reading" (v3.8).

Written by the referee, without using check.py: tau(n) comes from the sigma formula
756 tau = 65 sigma_11 + 691 sigma_5 - 252*691 (sigma_5 * sigma_5), zeros and thresholds from mpmath.
Everything here is floating point [X] (40 digits, no certificate).
Run:  taskset -c 2,3 nice -n 19 <python with mpmath> -I referee_check.py > referee_output.txt   (about 2 min)
"""
import cmath
import itertools
import math

from mpmath import diff, exp, findroot, gamma, log, mp, mpc, mpf, nstr, pi, power, sqrt, zeta

mp.dps = 40
M = 4000


def sigma_list(k: int, m: int) -> list[int]:
    out = [0] * (m + 1)
    for d in range(1, m + 1):
        p = d ** k
        for j in range(d, m + 1, d):
            out[j] += p
    return out


S5, S11 = sigma_list(5, M), sigma_list(11, M)
W = 240
big = sum(S5[i] << (W * i) for i in range(1, M + 1))
square, mask = big * big, (1 << W) - 1
CONV = [(square >> (W * n)) & mask for n in range(M + 1)]
TAU = [0] + [(65 * S11[n] + 691 * S5[n] - 252 * 691 * CONV[n]) // 756 for n in range(1, M + 1)]
A = [0] + [(260 * (S11[n] - S5[n]) + 65520 * CONV[n]) // 3 for n in range(1, M + 1)]
assert TAU[1:7] == [1, -24, 252, -1472, 4830, -6048]
assert A[1:5] == [0, 196560, 16773120, 398034000]
assert all(691 * A[n] == 65520 * (S11[n] - TAU[n]) for n in range(1, M + 1))
C = mpf(65520) / 691


def big_l(s):
    return sum(TAU[n] * power(n, -s) for n in range(1, M + 1))


def big_z(s):
    return C * (zeta(s) * zeta(s - 11) - big_l(s))


def pop(n: int, b):
    return A[n] * power(n, -b) / big_z(b)


for b in ("12.384", "12.385", "12.926", "13.411", "13.412"):
    print(f"beta={b}: p2,p3,p4 =", [nstr(pop(n, mpf(b)), 11) for n in (2, 3, 4)])
b_half = findroot(lambda b: pop(2, b) - mpf(1) / 2, 13.41)
print("p2 = 1/2 at beta =", nstr(b_half, 12))


def twisted(s):
    """Sum of (-1)^{v_2(n)} a(n) n^{-s}."""
    y = power(2, -s)
    return C * (zeta(s) * zeta(s - 11) * (1 - y) * (1 - 2048 * y) / ((1 + y) * (1 + 2048 * y))
                - big_l(s) * (1 + 24 * y + 2048 * y * y) / (1 - 24 * y + 2048 * y * y))


star = findroot(twisted, (mpf("12.9263"), mpf("12.9264")))
print("population of odd v_2 equals 1/2 at beta =", nstr(star, 20), "; 1 - 12/beta =", nstr(1 - 12 / star, 6))

z0 = findroot(big_z, mpc("12.384015", "23.32996"))
mean = -diff(big_z, z0.real) / big_z(z0.real)
print("first zero", nstr(z0, 14), "|Z'| =", nstr(abs(diff(big_z, z0)), 7), "mean energy", nstr(mean, 8),
      "Margolus-Levitin", nstr(pi / 2 / (mean - log(2)), 6))
print("rightmost listed zero", nstr(findroot(big_z, mpc("12.69635", "875.01124")), 12))
h = mpf(25) / 2
print("Casimir, Leech torus", nstr(-pi ** (-h) * gamma(h) * power(2, -h) * big_z(h) / 2, 15))


def truncated_zero(z: complex, m: int) -> complex:
    terms = [(math.log(n), float(A[n])) for n in range(2, m + 1)]
    for _ in range(60):
        v = [(x, c * cmath.exp(-z * x)) for x, c in terms]
        z += sum(t for _, t in v) / sum(x * t for x, t in v)
    return z


for name, start in (("rightmost", 12.69635 + 875.01124j), ("first", 12.384015 + 23.32996j)):
    for m in (50, 300, 3000):
        print(f"{name} zero, levels n <= {m}:", truncated_zero(start, m))

# Energy relations restricted to the prime 2 (direction 2).
# (a) only log 2^k = k log 2 kept, all other levels independent: a zero needs min_z |sum_k p(2^k) z^k| <= the rest.
# (b) E(2n) = E(n) + log 2 for every n, odd parts independent: blocks m * 2^k with a common |z| = 1.
powers = [2 ** k for k in range(1, 12)]
a_thr = findroot(lambda b: sum((1 - (-1) ** k) * pop(2 ** k, b) for k in range(1, 12)) - 1, 13.34)
b_thr = findroot(lambda b: 2 * sum(pop(n, b) for n in powers) - 1, 12.93)
for label, v in (("(a)", a_thr), ("(b), value at common phase z = 1", b_thr)):
    print("threshold", label, nstr(v, 10), "share of the gap", nstr((b_half - v) / (b_half - star), 5))


def block_ratio(b: float, theta: float) -> float:
    """|block of m = 1| / sum of |blocks of odd m >= 3|, truncated at n <= M."""
    z, first, rest = cmath.exp(1j * theta), 0.0, 0.0
    for m in range(1, M + 1, 2):
        total, n, w = 0j, m, 1 + 0j
        while n <= M:
            total += A[n] * n ** -b * w
            n, w = 2 * n, w * z
        if m == 1:
            first = abs(total)
        else:
            rest += abs(total)
    return first / rest


grid = [block_ratio(float(b_thr), math.pi * k / 24) for k in range(25)]
print("(b) block ratio on 25 phases: minimum at index", grid.index(min(grid)), "; increasing:",
      all(x < y for x, y in zip(grid, grid[1:])))

mp.dps = 50


def theta(g, a, r: int = 5):
    t = mpf(0)
    for x in itertools.product(range(-r, r + 1), repeat=3):
        q = sum(g[i][j] * x[i] * x[j] for i in range(3) for j in range(3))
        if any(x) and q < 6:
            t += exp(-pi * a * q)
    return t


r2, half = sqrt(mpf(2)), mpf(1) / 2
u, v = (1 + r2) / 2, (r2 - 1) / 2
MCC = [[u, -half, half], [-half, u, v], [half, v, u]]
f = power(2, mpf(1) / 3)
FCC = [[f if i == j else f / 2 for j in range(3)] for i in range(3)]
c = power(16, -mpf(1) / 3)
BCC = [[3 * c if i == j else -c for j in range(3)] for i in range(3)]
for s in ("10.9", "11.0", "11.015", "11.03", "11.2", "12", "16"):
    a = mpf(s)
    print("gain of m.c.c. over FCC = BCC per particle, a =", s, ":",
          nstr((theta(FCC, a) + theta(BCC, a)) / 2 - theta(MCC, a), 8))
print("4.0033e-20 eV in kelvin:", 4.0033e-20 / 8.617333e-5)
