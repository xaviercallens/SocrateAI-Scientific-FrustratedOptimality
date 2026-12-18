"""F18c (PREREG "Round F18c"): same argument criterion as F18b (E5/f18_e5.py) with the joint bound for the 5-part,
   |arg((1 - w)/(1 + 3w))| <= arcsin(4r/(1 + 3r^2)), r = 5^-sigma, and a control of the assembly of A (C5, C6).
   Text below is the F18b docstring; the only changes are in A(), the controls C5-C6, the grid and the verdicts.
   --- F18b: Arb enclosure of A(sigma) for the q = 5 function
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
    r = arb(5) ** (-sig)
    return Sin(sig) + (4 * r / (1 + 3 * r * r)).asin()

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
# C5 (assembly): A(3) against a direct sum over inert p <= N plus the 5-part (missing tail < 2 N^-2 / 2)
a3 = A(arb(3)); r3 = arb(5) ** -3
dir3 = sum(2 * (arb(p) ** -3).atan() for p in INERT) + (4 * r3 / (1 + 3 * r3 * r3)).asin()
c5 = {"A(3)": a3.str(22), "direct": dir3.str(22), "ok": bool(abs(a3 - dir3) < arb(10) ** -9 and a3.rad() < arb(10) ** -20)}
# C6 (the joint bound, numerically): max over 20000 phases of |arg((1-w)/(1+3w))| at r = 5^-1.13 is <= the bound and within 1e-6 of it
import cmath, math
rr = 5 ** -1.13; bnd = math.asin(4 * rr / (1 + 3 * rr * rr))
mx = max(abs(cmath.phase((1 - rr * cmath.exp(1j * 2 * math.pi * k / 20000)) / (1 + 3 * rr * cmath.exp(1j * 2 * math.pi * k / 20000)))) for k in range(20000))
c6 = {"max_sampled": mx, "bound": bnd, "ok": bool(mx <= bnd + 1e-12 and bnd - mx < 1e-6)}
res["controls"] = {"C1": c1, "C2": c2, "C4": c4, "C5": c5, "C6": c6}
print("C1:", c1); print("C2:", c2); print("C4:", c4); print("C5:", c5); print("C6:", c6, f"[{time.time()-t0:.0f}s]", flush=True)
if DRY:
    print("dry: A(3) =", a3.str(20), " < pi:", bool(a3 < PI)); sys.exit(0)

# C3 (non-vacuity): the criterion must fail at sigma = 1.05
a_lo = A(arb(fmpq(105, 100))); c3 = {"A(1.05)": a_lo.str(15), "ok": bool(a_lo > PI)}
res["controls"]["C3"] = c3; print("C3:", c3, flush=True)

grid = {}
for m in range(1120, 1141):
    a = A(arb(fmpq(m, 1000)))
    grid[f"{m/1000:.3f}"] = {"A": a.str(15), "lt_pi": bool(a < PI), "gt_pi": bool(a > PI)}
    print(f"sigma = {m/1000:.3f}  A = {a.str(15)}  A<pi: {bool(a < PI)}  A>pi: {bool(a > PI)}", flush=True)
res["grid"] = grid
ok_sig = [float(k) for k, v in grid.items() if v["lt_pi"]]
U = min(ok_sig) if ok_sig else None
mono = all(v["lt_pi"] for k, v in grid.items() if U is not None and float(k) >= U - 1e-9)
res["U_arg"] = U
res["verdicts"] = {"controls_ok": bool(c1["ok"] and c2["ok"] and c3["ok"] and c4["ok"] and c5["ok"] and c6["ok"]),
                   "HF1_A(1.133)_lt_pi": grid["1.133"]["lt_pi"], "HF2_U_arg_lt_1.136": bool(U is not None and U < 1.136 - 1e-9),
                   "monotone_on_grid": bool(mono)}
print("U_arg =", U); print("VERDICTS:", json.dumps(res["verdicts"]))
print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
