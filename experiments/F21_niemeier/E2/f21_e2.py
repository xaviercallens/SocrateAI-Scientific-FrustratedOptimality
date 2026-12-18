"""F21c (PREREG section 8): argument criterion for the Niemeier zeta functions with w_h < 0 (h >= 4).

A(sigma) = S(sigma) + S(sigma - 11) + 2 S(sigma - 11/2),   S(a) = sum over primes p of arcsin(p^-a).
If A(sigma0) < pi then Z_h has no zero with Re s >= sigma0, for every h with w_h < 0 (PREREG 8.1).
S(a) = P(a) + sum_p r(p^-a), r(x) = arcsin(x) - x, P = prime zeta function:
  P(a) = sum_{k<=K} mu(k)/k log zeta(k a) + E,  |E| <= 6 * 2^-(K+1)      (a >= 1, K = 200)
  sum_{p>N} r(p^-a) in [0, C N^(1-3a)/(3a-1)],  C = r(x0)/x0^3, x0 = N^-a (r(x)/x^3 is increasing).
Usage: python3 -I f21_e2.py <out.json> [--dry]     (--dry: controls and A(20) only, no metric)
"""
import sys, json, time
from flint import arb, ctx, fmpq
ctx.prec = 160
t0 = time.time(); OUT = sys.argv[1]; DRY = "--dry" in sys.argv
N = 100000; K = 200
sieve = bytearray([1]) * (N + 1); sieve[0] = sieve[1] = 0
for i in range(2, int(N ** 0.5) + 1):
    if sieve[i]: sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
PRIMES = [i for i in range(2, N + 1) if sieve[i]]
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

def primezeta(a):
    assert a > 1
    tot = arb(0)
    for k in range(1, K + 1):
        if MU[k]: tot += MU[k] * (a * k).zeta().log() / k
    return tot + arb(0, 6 * arb(2) ** (-(K + 1)))

def S(a):
    """Enclosure of sum_p arcsin(p^-a), a > 1 (arb)."""
    tot = arb(0)
    for p in PRIMES:
        x = arb(p) ** (-a); tot += x.asin() - x
    x0 = arb(N) ** (-a)
    C = (x0.asin() - x0) / x0 ** 3
    tail = (C * arb(N) ** (1 - 3 * a) / (3 * a - 1)).upper()      # 0 <= true tail <= tail
    half = arb(tail) / 2
    return primezeta(a) + tot + half + arb(0, 1) * half          # the interval [0, tail]

def A(sig):
    return S(sig) + S(sig - 11) + 2 * S(sig - fmpq(11, 2))

res = {"controls": {}}
# C1: prime zeta P(2) (published, e.g. OEIS A085548): 0.45224742004106549850654336483...
p2 = primezeta(arb(2)); c1 = {"value": p2.str(30), "ok": bool(abs(p2 - arb("0.452247420041065498506543364832")) < arb(10) ** -28)}
# C2: S(3) against the direct sum over p <= N plus the crude tail sum_{n>N} arcsin(n^-3) <= 2 N^-2 / 2
direct = sum((arb(p) ** -3).asin() for p in PRIMES)
s3 = S(arb(3)); c2 = {"formula": s3.str(25), "direct": direct.str(25), "ok": bool(abs(s3 - direct) < arb(10) ** -9 and s3.rad() < arb(10) ** -20)}
res["controls"] = {"C1": c1, "C2": c2}
print("C1 prime zeta P(2):", c1); print("C2 S(3):", c2, f"[{time.time()-t0:.0f}s]", flush=True)
if DRY:
    a20 = A(arb(20)); print("dry: A(20) =", a20.str(20), " < pi:", bool(a20 < PI)); sys.exit(0)

# C3 (non-vacuity): the criterion must fail at sigma = 12.010 (A > pi certified)
a_lo = A(arb(fmpq(12010, 1000))); c3 = {"A(12.010)": a_lo.str(20), "ok": bool(a_lo > PI)}
res["controls"]["C3"] = c3; print("C3:", c3, flush=True)

grid = {}
for m in range(12020, 12061):
    sig = arb(fmpq(m, 1000)); a = A(sig)
    grid[f"{m/1000:.3f}"] = {"A": a.str(20), "lt_pi": bool(a < PI), "gt_pi": bool(a > PI)}
    print(f"sigma = {m/1000:.3f}  A = {a.str(20)}  A<pi: {bool(a < PI)}  A>pi: {bool(a > PI)}", flush=True)
res["grid"] = grid
ok_sig = [float(k) for k, v in grid.items() if v["lt_pi"]]
U_arg = min(ok_sig) if ok_sig else None
mono = all(grid[f"{m/1000:.3f}"]["lt_pi"] for m in range(12020, 12061) if U_arg is not None and m / 1000 >= U_arg - 1e-9)
res["U_arg"] = U_arg
res["verdicts"] = {"controls_ok": bool(c1["ok"] and c2["ok"] and c3["ok"]),
                   "HD1_A(12.035)_lt_pi": grid["12.035"]["lt_pi"],
                   "HD2_U_arg_le_12.035": bool(U_arg is not None and U_arg <= 12.035 + 1e-9),
                   "monotone_on_grid": bool(mono)}
print("U_arg =", U_arg); print("VERDICTS:", json.dumps(res["verdicts"])); print(f"total elapsed {time.time()-t0:.1f}s")
json.dump(res, open(OUT, "w"), indent=1)
