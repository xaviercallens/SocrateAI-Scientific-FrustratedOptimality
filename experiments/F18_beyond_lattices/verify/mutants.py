"""F18 verifier: mutation tests. Each mutant plants a plausible error; the corresponding comparison must flag it.
Uses only the verifier's own modules (v1d, v2d, v4) plus the producer's JSON outputs (read-only, copied in memory).
Usage: python -I mutants.py <producer e1_results.json> <producer e3_results.json>
(run with the venv-arb python: M5 needs python-flint and mpmath).
"""
import sys, os, json, copy, itertools
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v1d, v2d

E1 = json.load(open(sys.argv[1]))
E3 = json.load(open(sys.argv[2]))
caught = {}

# M1: producer flips one H2 verdict (q = 12, first Euler-type class) -> my H2 comparison must count 1 mismatch.
e1m = copy.deepcopy(E1)
x = next(r for r in e1m["H2"] if r["q"] == 12 and r["euler"])
x["euler"] = False
mis = 0
for r in e1m["H2"]:
    if r["q"] != 12:
        continue
    eu, f, a = v1d.sw_verdict(tuple(r["R"]), 12)
    mis += (eu != r["euler"])
caught["M1 flipped H2 verdict (q=12)"] = mis == 1
print("M1 mismatches found:", mis)

# M2: H3 q = 13 D replaced by a 'review-style' wrong value 1/2(1 + 13^-s): D==producer must be False.
eu, f, a = v1d.sw_verdict((0, 1, 3, 9), 13)
D = v1d.D_of(a, 13)
wrong = {1: Fraction(1, 2), 13: Fraction(1, 2)}
caught["M2 wrong H3 D (q=13)"] = (D != wrong)
print("M2 own D", {k: str(v) for k, v in D.items()}, "planted", {k: str(v) for k, v in wrong.items()})

# M3: brute force that forgets the average over the k cosets (distances counted from the base point R[0] only):
# c must then be nonzero off the divisors of q for an Euler-type set, so the brute-force comparison flags it.
def brute_single_base(R, q, NM):
    pts = set(x + q * m for x in R for m in range(-(NM // q) - 2, (NM // q) + 3))
    a = [Fraction(0)] * (NM + 1)
    x = R[0]
    for n in range(1, NM + 1):
        a[n] += (x + n in pts) + (x - n in pts)
    c = [Fraction(0)] * (NM + 1)
    for n in range(1, NM + 1):
        c[n] = a[n] - sum(c[d] for d in v1d.PDIV(n))
    return c


bad = 0
for (q, R) in [(7, (0, 1, 3)), (13, (0, 1, 3, 9)), (12, (0, 1, 2, 5))]:
    eu, f, a = v1d.sw_verdict(R, q)
    c = brute_single_base(R, q, 300)
    off = any(c[n] != 0 for n in range(1, 301) if q % n)
    bad += (eu == off)
caught["M3 brute force without coset average"] = bad > 0
print("M3 disagreements flagged:", bad)

# M4: 2D, g without the unit average (g(y) = delta(y)): Pi2 vs criterion (ii) must disagree somewhere.
o = v2d.O("Z[omega]")
mu = (-3, -2)  # N = 7
M = 400
from math import isqrt
B = isqrt(2 * M) + 2
pts = [((a_, b_), o.N((a_, b_))) for a_ in range(-B, B + 1) for b_ in range(-B, B + 1) if 0 < o.N((a_, b_)) <= M]
s = [0] * (M + 1)
for _, n in pts:
    s[n] += 1
sinv = [Fraction(0)] * (M + 1)
sinv[1] = Fraction(1, s[1])
for n in range(2, M + 1):
    sinv[n] = -sum(s[d] * sinv[n // d] for d in range(2, n + 1) if n % d == 0) / s[1]
U = o.U
o.U = [(1, 0)]  # mutant: unit group forgotten in g (also in Pi2' -- fine, we only look at Pi2 vs (ii))
md, pi2p, res = v2d.analyse(o, mu, M, pts, sinv, [2, 3])
o.U = U
dis = sum(1 for v in res.values() if v[0] != v[1])
caught["M4 no unit average in g (Z[omega], N=7)"] = dis > 0
print("M4 Pi2 vs (ii) disagreements:", dis, "of", len(res))

# M5: wrong character in F (complex character mod 5 instead of the Legendre symbol): mpmath vs Arb must differ.
import flint, mpmath
from flint import acb
v4 = __import__("v4")
mpmath.mp.dps = 30
good = abs(complex(v4.F_mp(mpmath.mpc(1.01, 822.5))))
v4.CHI = flint.dirichlet_char(5, 2)
bad5 = v4.F_arb(acb(1.01, 822.5)).abs_upper()
caught["M5 wrong character in F"] = abs(float(bad5) - good) > 1e-6
print("M5 |F| mpmath(Legendre)", good, " Arb(mutant char)", bad5)

# M6: the pre-run E3 bug reported in ADDENDUM 1 (unit test 'gcd == (1,0)' instead of the canonical associate of 1,
# making Pi2' always false): comparing Pi2' per ideal with the H4(b) lists must flag it.
e3m = copy.deepcopy(E3)
for name in e3m["rings"]:
    for r in e3m["rings"][name]:
        r["pi2prime"] = False
lists = {"Z[i]": {2, 4, 5, 8, 10}, "Z[omega]": {3, 4, 7, 9, 12}}
flag = sum(1 for name in e3m["rings"] for r in e3m["rings"][name] if r["pi2prime"] != (r["N"] in lists[name]))
caught["M6 Pi2' always false"] = flag > 0
print("M6 ideals flagged:", flag)

print("MUTANTS:", caught, "all caught:", all(caught.values()))
