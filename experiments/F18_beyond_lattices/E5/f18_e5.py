"""F18b (PREREG addendum of 2026-12-18, round b): certified zero-free half-plane for the q = 5 function
   F(s) = (1 + 3*5^-s) zeta(s)/2 + L(s, chi)/2,  chi = the quadratic character mod 5.

For Re s = sigma > 1:  L/zeta = (1 - w) * prod_{p inert} (1 - p^-s)/(1 + p^-s),  w = 5^-s  (inert: p = 2, 3 mod 5).
F(s) = 0  <=>  [prod_inert (1 - p^-s)/(1 + p^-s)] * (1 - w)/(1 + 3w) = -1.
|arg((1 - z)/(1 + z))| <= 2 arctan|z|,  |arg(1 - w)| <= arcsin|w|,  |arg(1 + 3w)| <= arcsin(3|w|).  Hence a zero needs
  A(sigma) := 2 * sum_{p inert} arctan(p^-sigma) + arcsin(5^-sigma) + arcsin(3 * 5^-sigma) >= pi;   A is decreasing.
sum_{p inert} 2 arctan(p^-a) = 2 Pin(a) + sum_{p inert} r(p^-a),  r(x) = 2 arctan x - 2x in [-(2/3) x^3, 0],
Pin(a) = sum_{p inert} p^-a = ( P(a) - 5^-a - Pchi(a) ) / 2,
P(a)    = sum_{k<=K} mu(k)/k log zeta(k a) + E,
Pchi(a) = sum_{k<=K, k odd} mu(k)/k log L(k a, chi) + sum_{k<=K, k even} mu(k)/k log( zeta(k a) (1 - 5^-(k a)) ) + E',
|E|, |E'| <= 6 * 2^-(K+1)  (a >= 1, K = 200; |log L(x, chi)| <= log zeta(x) <= 3 * 2^-x for x >= 2).
Remainder: exact for inert p <= N; for p > N it lies in [-(2/3) N^(1-3a)/(3a-1), 0].
Usage: python3 -I f18_e5.py <out.json> [--dry]      (--dry: controls C1, C2, C4 and A(3) only; no value in the metric range)
"""
import sys, json, time
import flint
from flint import arb, acb, ctx, fmpq
ctx.prec = 160
t0 = time.time(); OUT = sys.argv[1]; DRY = "--dry" in sys.argv
N = 100000; K = 200
CHI = flint.dirichlet_char(5, 4)
sieve = bytearray([1]) * (N + 1); sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]: sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
INERT = [i for i in range(2, N + 1) if sieve[i] and i % 5 in (2, 3)]
def mobius(n):
    m = 1; d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0: return 0
            m = -m
        d += 1
    return -m if n > 1 else m
MU = [0] + [mobius(k) for k in range(1, K + 1)]
PI = arb.pi()
ERR = arb(0, 6 * arb(2) ** (-(K + 1)))

def Lchi(x):
    v = acb(x).dirichlet_l(CHI)
    assert v.imag.contains(0)
    return v.real

def Pinert(a):
    assert a > 1
    P = arb(0); Pc = arb(0)
    for k in range(1, K + 1):
        if not MU[k]: continue
        z = (a * k).zeta()
        P += MU[k] * z.log() / k
        if k % 2: Pc += MU[k] * Lchi(a * k).log() / k
        else: Pc += MU[k] * (z * (1 - arb(5) ** (-(a * k)))).log() / k
    return ((P + ERR) - arb(5) ** (-a) - (Pc + ERR)) / 2

def Sin(a):
    """Enclosure of sum over inert primes of 2*arctan(p^-a)."""
    rem = arb(0)
    for p in INERT:
        x = arb(p) ** (-a); rem += 2 * x.atan() - 2 * x
    tail = (fmpq(2, 3) * arb(N) ** (1 - 3 * a) / (3 * a - 1)).upper()      # -tail <= true tail <= 0
    half = arb(tail) / 2
    return 2 * Pinert(a) + rem - half + arb(0, 1) * half

def A(sig):
    w = arb(5) ** (-sig)
    return Sin(sig) + w.asin() + (3 * w).asin()

res = {"controls": {}}
# C1: the character is the quadratic one: chi(2) = chi(3) = -1, chi(4) = chi(1) = 1, and L(1, chi) = 2 log((1+sqrt5)/2)/sqrt5
l1 = Lchi(arb(1)); ref = 2 * ((1 + arb(5).sqrt()) / 2).log() / arb(5).sqrt()
c1 = {"L(1,chi)": l1.str(25), "ok": bool(abs(l1 - ref) < arb(10) ** -30)}
# C2: Pinert(3) against the direct sum over inert p <= N (tail < N^-2 / 2)
d3 = sum(arb(p) ** -3 for p in INERT); p3 = Pinert(arb(3))
c2 = {"formula": p3.str(25), "direct": d3.str(25), "ok": bool(abs(p3 - d3) < arb(10) ** -9 and p3.rad() < arb(10) ** -25)}
# C4: the factorisation itself, at s = 3 + 2i, with the inert product truncated at N
s = acb(3, 2); w = acb(5) ** (-s)
F1 = (1 + 3 * w) * s.zeta() / 2 + s.dirichlet_l(CHI) / 2
G = acb(1)
for p in INERT:
    z = acb(p) ** (-s); G *= (1 - z) / (1 + z)
F2 = s.zeta() / 2 * ((1 + 3 * w) + (1 - w) * G)
c4 = {"abs_diff": abs(F1 - F2).str(5), "ok": bool(abs(F1 - F2) < arb(10) ** -8)}
res["controls"] = {"C1": c1, "C2": c2, "C4": c4}
print("C1:", c1); print("C2:", c2); print("C4:", c4, f"[{time.time()-t0:.0f}s]", flush=True)
if DRY:
    a3 = A(arb(3)); print("dry: A(3) =", a3.str(20), " < pi:", bool(a3 < PI)); sys.exit(0)

# C3 (non-vacuity): the criterion must fail at sigma = 1.05
a_lo = A(arb(fmpq(105, 100))); c3 = {"A(1.05)": a_lo.str(15), "ok": bool(a_lo > PI)}
res["controls"]["C3"] = c3; print("C3:", c3, flush=True)

grid = {}
for m in range(1100, 1181):
    a = A(arb(fmpq(m, 1000)))
    grid[f"{m/1000:.3f}"] = {"A": a.str(15), "lt_pi": bool(a < PI), "gt_pi": bool(a > PI)}
    print(f"sigma = {m/1000:.3f}  A = {a.str(15)}  A<pi: {bool(a < PI)}  A>pi: {bool(a > PI)}", flush=True)
a1733 = A(arb(fmpq(11733, 10000)))
res["grid"] = grid; res["A(1.1733)"] = a1733.str(15)
ok_sig = [float(k) for k, v in grid.items() if v["lt_pi"]]
U = min(ok_sig) if ok_sig else None
mono = all(v["lt_pi"] for k, v in grid.items() if U is not None and float(k) >= U - 1e-9)
res["U_arg"] = U
res["verdicts"] = {"controls_ok": bool(c1["ok"] and c2["ok"] and c3["ok"] and c4["ok"]),
                   "HE1_A(1.1733)_lt_pi": bool(a1733 < PI),
                   "HE2_A(1.15)_lt_pi": grid["1.150"]["lt_pi"], "monotone_on_grid": bool(mono)}
print("A(1.1733) =", a1733.str(15)); print("U_arg =", U); print("VERDICTS:", json.dumps(res["verdicts"]))
print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
