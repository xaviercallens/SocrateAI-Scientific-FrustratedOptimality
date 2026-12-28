"""F49 E1 (prereg/F49, predictions P1): the majorant M, its root sigma*, and the dominance threshold, in Arb.

Independent of the run H101 of the Ramanujan repository (rational intervals, another code): here python-flint.
Exit code 1 if a check fails or a control does not fail.
Run: <python-flint>/python3 -I E1/majorant.py   (from experiments/F49_z6_temoin)"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flint import acb, arb  # noqa: E402
import z6lib as z  # noqa: E402

z.set_prec(200)
ok = True


def A(fr: Fraction) -> arb:
    return arb(fr.numerator) / arb(fr.denominator)


def show(name: str, good: bool) -> None:
    global ok
    ok &= good
    print(("ok    " if good else "WRONG ") + name)


m346, m348 = z.M(A(Fraction(346, 100))), z.M(A(Fraction(348, 100)))
print("M(3.46) =", m346.str(15), "  M(3.48) =", m348.str(15))
show("P1a: M(3.48) < 4 < M(3.46)", bool(m348 < 4) and bool(m346 > 4))
# controls that must fail
show("K1 fails: M(3.44) < 4", not bool(z.M(A(Fraction(344, 100))) < 4))
show("K2 fails: M(3.50) > 4", not bool(z.M(A(Fraction(350, 100))) > 4))
show("K3 fails: M(3.48) < 4 with (1 - 2^(2-sigma)) to the first power", not bool(z.M(A(Fraction(348, 100)), 1) < 4))

# sigma*: bisection on rationals, each step decided by a strict Arb inequality (undecided -> stop)
lo, hi = Fraction(346, 100), Fraction(348, 100)
steps = 0
while hi - lo > Fraction(1, 10 ** 12):
    mid = (lo + hi) / 2
    v = z.M(A(mid))
    if bool(v > 4):
        lo = mid
    elif bool(v < 4):
        hi = mid
    else:
        break
    steps += 1
print("sigma* in [%.13f, %.13f]  (%d bisection steps; M(lo) > 4 > M(hi) certified at the two ends)" % (float(lo), float(hi), steps))
show("P1b: sigma* enclosed to 1e-12", hi - lo <= Fraction(1, 10 ** 12) and bool(z.M(A(lo)) > 4) and bool(z.M(A(hi)) < 4))

# the product form of M against its closed form, at sigma = 5 and at 3.48 (assembly check: a missing factor is seen)
for sg in (Fraction(5), Fraction(348, 100)):
    s = A(sg)
    f2 = lambda x: (1 - 2 * x) * (1 - 4 * x) / ((1 - 8 * x) * (1 - x))  # noqa: E731
    prod = f2(arb(2) ** (-s))
    PB = 200000
    sieve = bytearray([1]) * (PB + 1)
    tail_exp = arb(0)
    for p in range(2, PB + 1):
        if sieve[p]:
            for q in range(p * p, PB + 1, p):
                sieve[q] = 0
            if p % 4 == 3:
                y = arb(p) ** (-s)
                prod *= (1 - y) * (1 + p * p * y) / ((1 + y) * (1 - p * p * y))
    # factors beyond PB: g_p(y) - 1 = 2(p^2-1) y / ((1+y)(1-p^2 y)) with y = p^-s and p^2 y <= 1/2 there, so
    # 1 <= g_p <= 1 + 4 p^(2-s) <= exp(4 p^(2-s)); and sum_{n > PB} n^(2-s) <= PB^(3-s)/(s-3)
    tail_exp = 4 * arb(PB) ** (3 - s) / (s - 3)
    upper = prod * tail_exp.exp()
    closed = z.M(s)
    print("sigma = %s: product over p < %d = %s, times tail bound = %s, closed form = %s" % (sg, PB, prod.str(10), upper.str(10), closed.str(10)))
    show("assembly at sigma = %s: product <= closed form <= product * tail bound" % sg, bool(prod < closed) and bool(closed < upper))

# Taylor coefficients of f_2 and g_p (exact rationals): positivity and closed forms, first 40
def series_quot(num: list[Fraction], den: list[Fraction], n: int) -> list[Fraction]:
    out: list[Fraction] = []
    for k in range(n):
        c = (num[k] if k < len(num) else Fraction(0)) - sum(den[j] * out[k - j] for j in range(1, min(k, len(den) - 1) + 1))
        out.append(c / den[0])
    return out


f2c = series_quot([Fraction(1), Fraction(-6), Fraction(8)], [Fraction(1), Fraction(-9), Fraction(8)], 40)
show("f_2: coefficients are 1, then 3(8^n - 1)/7 > 0 (first 40)",
     f2c[0] == 1 and all(f2c[n] == Fraction(3 * (8 ** n - 1), 7) and f2c[n] > 0 for n in range(1, 40)))
good = True
for p in (3, 7, 11, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83, 103, 107, 127, 131, 139, 151, 163, 167, 179, 191, 199):
    P2 = p * p
    g = series_quot([Fraction(1), Fraction(P2 - 1), Fraction(-P2)], [Fraction(1), Fraction(1 - P2), Fraction(-P2)], 40)
    good &= g[0] == 1 and all(g[n] == Fraction(2 * (P2 - 1) * (P2 ** n - (-1) ** n), P2 + 1) and g[n] > 0 for n in range(1, 40))
show("g_p: coefficients are 1, then 2(p^2-1)(p^(2n) - (-1)^n)/(p^2+1) > 0 (24 primes 3 mod 4 below 200, first 40)", good)

# Q against F: F = -16 (1-2^(3-s)) L(s) zeta(s-2) (1 - Q/4), at a complex point
s0 = acb(arb("3.7"), arb("11.3"))
lhs = z.F(s0)
rhs = -16 * (1 - acb(2) ** (3 - s0)) * s0.dirichlet_l(z.CHI) * (s0 - 2).zeta() * (1 - z.Q(s0) / 4)
show("F = -16 (1 - 2^(3-s)) L(s) zeta(s-2) (1 - Q/4) at 3.7 + 11.3 i", bool(abs(lhs - rhs) < arb(10) ** -40))
# F against the direct sum of (-1)^n r6(n) n^-s at s = 9 (n <= 400, tail bound (5 pi^2/2) N^(3-s)/(s-3)).
# Until the cross-family reading (V2_agy/, 27 Dec 2026) the constant here was 2 pi^2 = 19.73921, which is not a bound
# term by term: r6(n)/n^2 = 21.0059 at n = 171275. 5 pi^2/2 = 24.674011 is proved (see cert_check_g.rs); rounded up.
co = z.r6(400)
direct = sum(arb((-1) ** n * co[n]) / arb(n) ** 9 for n in range(1, 401))
tail = arb("24.67402") * arb(400) ** (-6) / 6
show("F(9) equals the direct sum of (-1)^n r6(n) n^-9 to within the tail bound", bool(abs(z.F(acb(9)).real - direct) < tail))
show("r6(1..6) = 12, 60, 160, 252, 312, 544", co[1:7] == [12, 60, 160, 252, 312, 544])

# dominance threshold: sum_{n >= 2} r6(n) n^-sigma = 12, i.e. 16 zeta(sigma-2) L(sigma) - 4 zeta(sigma) L(sigma-2) = 24
def dom(fr: Fraction) -> arb:
    s = acb(A(fr))
    return (16 * (s - 2).zeta() * s.dirichlet_l(z.CHI) - 4 * s.zeta() * (s - 2).dirichlet_l(z.CHI)).real - 24


lo, hi = Fraction(32, 10), Fraction(6)
while hi - lo > Fraction(1, 10 ** 9):
    mid = (lo + hi) / 2
    v = dom(mid)
    if bool(v > 0):
        lo = mid
    elif bool(v < 0):
        hi = mid
    else:
        break
print("dominance threshold sigma_dom in [%.10f, %.10f]" % (float(lo), float(hi)))
show("sigma_dom enclosed to 1e-9", hi - lo <= Fraction(1, 10 ** 9))
print("E1:", "ALL OK" if ok else "FAILED")
sys.exit(0 if ok else 1)
