"""Numbers quoted in the section "Physical reading" of the programme paper (v3.8).

[B] = Arb enclosure (python-flint), tail of L(Delta,s) by Deligne: |tau(n)| <= 2 n^6.
[X] = floating point, no certificate.
Run:  taskset -c 2,3 nice -n 19 <python with python-flint> -I check.py > output.txt
Written by the article writer; NOT checked by a second agent.
"""
import cmath
import math

from flint import arb, ctx

ctx.prec = 200
N = 3000


def tau_list(n_max: int) -> list[int]:
    """tau(0..n_max) from q prod (1-q^n)^24 = q (Jacobi cube)^8, exact integers."""
    size = n_max + 1
    cube = [0] * size
    k = 0
    while k * (k + 1) // 2 < size:
        cube[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1)
        k += 1

    def mul(a: list[int], b: list[int]) -> list[int]:
        out = [0] * size
        sparse = [(i, y) for i, y in enumerate(b) if y]
        for i, x in enumerate(a):
            if x:
                for j, y in sparse:
                    if i + j >= size:
                        break
                    out[i + j] += x * y
        return out

    p = mul(cube, cube)
    p = mul(p, p)
    p = mul(p, p)
    return [0] + p[:n_max]


TAU = tau_list(N)
C = arb(65520) / 691


def ell(s: arb) -> arb:
    """L(Delta, s), s real > 7: partial sum plus a rigorous tail ball."""
    tail = (2 * arb(N) ** (7 - s) / (s - 7)).abs_upper()
    return sum((arb(TAU[n]) * arb(n) ** (-s) for n in range(1, N + 1)), arb(0)) + arb(0, tail)


def big_z(s: arb) -> arb:
    return C * (s.zeta() * (s - 11).zeta() - ell(s))


def twisted(s: arb) -> arb:
    """sum (-1)^{v_2(n)} a(n) n^{-s}: replace 2^{-s} by -2^{-s} in the Euler factors at 2."""
    y, q = arb(2) ** (-s), arb(2) ** 11
    eis = s.zeta() * (s - 11).zeta() * (1 - y) * (1 - q * y) / ((1 + y) * (1 + q * y))
    cusp = ell(s) * (1 + 24 * y + q * y * y) / (1 - 24 * y + q * y * y)
    return C * (eis - cusp)


def sigma11(n: int) -> int:
    return sum(d ** 11 for d in range(1, n + 1) if n % d == 0)


A = [0, 0] + [65520 * (sigma11(n) - TAU[n]) // 691 for n in range(2, 1501)]
assert A[2:5] == [196560, 16773120, 398034000]


def level(n: int, b: str) -> arb:
    return arb(A[n]) * arb(n) ** (-arb(b)) / big_z(arb(b))


print("[B] p_2(beta), probability of the lowest level E = log 2; p_3, p_4; 2 p_2 - 1")
for b in ("12.384", "12.385", "12.926", "13.411", "13.412"):
    p2 = level(2, b)
    print(f"  beta={b}: p2={p2.str(12)} p3={level(3, b).str(8)} p4={level(4, b).str(8)} 2p2-1={(2*p2-1).str(8)}")

print("[B] weight of the levels with v_2(n) odd, P_odd = (1 - twisted/Z)/2")
for b in ("12.9263417004", "12.9263417005", "13", "13.411"):
    s = arb(b)
    print(f"  beta={b}: P_odd - 1/2 = {(-twisted(s) / big_z(s) / 2).str(10)}")

s = arb(25) / 2
cas = -arb.pi() ** (-s) * s.gamma() * arb(2) ** (-s) * big_z(s) / 2
print("[B] Casimir energy of the unit-volume Leech torus (hbar = c = 1):", cas.str(14))

b0, h = arb("12.3840149464501"), arb(10) ** -20
mean = (-(big_z(b0 + h) - big_z(b0 - h)) / (2 * h * big_z(b0))).mid()
ml = arb.pi() / (2 * (mean - arb(2).log()))
print("[X] at the beta of the M3 zero: mean energy", mean.str(8, radius=False),
      "; Margolus-Levitin minimum time", ml.str(6, radius=False))


def trunc_zero(z: complex, m: int) -> complex:
    for _ in range(100):
        terms = [(math.log(n), A[n] * cmath.exp(-z * math.log(n))) for n in range(2, m + 1)]
        z -= sum(t for _, t in terms) / -sum(x * t for x, t in terms)
    return z


print("[X] zero of the series truncated at n <= N, Newton from 12.69635+875.01124i")
for m in (20, 50, 300, 1500):
    print("  N =", m, trunc_zero(12.69635 + 875.01124j, m))


def bct(g: float, r: int = 6) -> list[float]:
    """Squared norms of the nonzero vectors of the body-centred tetragonal lattice, c/a = g, covolume 1."""
    a = (2 / g) ** (1 / 3)
    rng = range(-r, r + 1)
    return sorted((u * a / 2) ** 2 + (v * a / 2) ** 2 + (w * g * a / 2) ** 2
                  for u in rng for v in rng for w in rng
                  if u % 2 == v % 2 == w % 2 and (u, v, w) != (0, 0, 0))


BCC, MCC, FCC = bct(1.0), bct(2 ** 0.25), bct(math.sqrt(2))


def th(sq: list[float], a: float) -> float:
    return math.fsum(math.exp(-math.pi * a * q) for q in sq)


def gain(a: float) -> float:
    """Energy per particle of BCC (= FCC) minus m.c.c. for f_a, in units of the first amplitude."""
    return (th(BCC, a) + th(FCC, a) - 2 * th(MCC, a)) / 2


best = max((gain(10.75 + 0.005 * i), 10.75 + 0.005 * i) for i in range(400))
print("[X] f_a at density one: largest energy gain of m.c.c. per particle", best, "; at a = 16:", gain(16.0))
