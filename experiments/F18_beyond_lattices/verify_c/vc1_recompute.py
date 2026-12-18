"""F18c verifier: independent recomputation of A'(sigma) (mpmath, 40 digits, no python-flint, own sieve).
A'(sigma) = S(sigma) + arcsin(4r/(1 + 3r^2)), r = 5^-sigma, S = sum over inert p (p = 2, 3 mod 5) of 2 arctan(p^-sigma).
L(s, chi) from Hurwitz zeta: 5^-s (z(s,1/5) - z(s,2/5) - z(s,3/5) + z(s,4/5)).
Method I  (no prime-zeta/Moebius formula): from the Euler products at the real point a,
   sum_inert 2 atanh(p^-a) = log zeta(a) - log L(a,chi) + log(1 - 5^-a),
   S(a) = that + sum_{inert p <= X} [2 atan - 2 atanh](p^-a) + tail,  tail in [-(4/3) X^(1-3a)/((3a-1)(1 - X^-4)), 0].
Method II (producer's formula, own code): S(a) = 2 Pin(a) + sum_{inert p <= X} [2 atan x - 2x] + tail',
   Pin by the Moebius formula with K = 150, tail' in [-(2/3) X^(1-3a)/(3a-1), 0].
mpmath rounding is not rigorous: the widths below are the tail bounds only.
Usage: python3 -I vc1_recompute.py <out.json>
"""
import sys, json, time
from mpmath import mp, mpf, zeta, log, atan, atanh, asin, pi, sqrt
mp.dps = 40
t0 = time.time(); OUT = sys.argv[1]
X = 4000000
sv = bytearray([1]) * (X + 1); sv[0] = sv[1] = 0
for i in range(2, int(X ** 0.5) + 1):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
INERT = [p for p in range(2, X + 1) if sv[p] and p % 5 in (2, 3)]
print("inert primes <= %d: %d" % (X, len(INERT)), flush=True)
def L(s): return mpf(5) ** (-s) * (zeta(s, mpf(1) / 5) - zeta(s, mpf(2) / 5) - zeta(s, mpf(3) / 5) + zeta(s, mpf(4) / 5))
# checks of L: partial sums of the Dirichlet series at s = 3, the closed form at s = 2, the class number formula by continuity near 1
ser = sum(mpf((0, 1, -1, -1, 1)[n % 5]) / mpf(n) ** 3 for n in range(1, 200001))
print("L(3) Hurwitz - series(2e5):", mp.nstr(L(mpf(3)) - ser, 5)); assert abs(L(mpf(3)) - ser) < mpf(10) ** -14
ref2 = 4 * pi ** 2 / (25 * sqrt(5))
print("L(2) Hurwitz - 4 pi^2/(25 sqrt5):", mp.nstr(L(mpf(2)) - ref2, 5)); assert abs(L(mpf(2)) - ref2) < mpf(10) ** -35
with mp.workdps(90):       # near s = 1 the four Hurwitz poles cancel: extra digits needed
    ref = 2 * log((1 + sqrt(5)) / 2) / sqrt(5); d1 = L(1 + mpf(10) ** -30) - ref
print("L(1+1e-30) - 2 log(phi)/sqrt5 (90 digits):", mp.nstr(d1, 5)); assert abs(d1) < mpf(10) ** -28
def mobius(n):
    m = 1; d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0: return 0
            m = -m
        d += 1
    return -m if n > 1 else m
def Pin(a, K=150):
    P = mpf(0); Pc = mpf(0)
    for k in range(1, K + 1):
        m = mobius(k)
        if not m: continue
        P += m * log(zeta(k * a)) / k
        Pc += m * (log(L(k * a)) if k % 2 else log(zeta(k * a) * (1 - mpf(5) ** (-k * a)))) / k
    return (P - mpf(5) ** (-a) - Pc) / 2
def five(a):
    r = mpf(5) ** (-a); return asin(4 * r / (1 + 3 * r * r))
def Aprime(a, primes=INERT, x=X, both=True):
    a = mpf(a); d1 = mpf(0); d2 = mpf(0)
    for p in primes:
        v = mpf(p) ** (-a); at = 2 * atan(v)
        d1 += at - 2 * atanh(v); d2 += at - 2 * v
    T1 = mpf(4) / 3 * mpf(x) ** (1 - 3 * a) / ((3 * a - 1) * (1 - mpf(x) ** -4))
    T2 = mpf(2) / 3 * mpf(x) ** (1 - 3 * a) / (3 * a - 1)
    hi1 = log(zeta(a)) - log(L(a)) + log(1 - mpf(5) ** (-a)) + d1 + five(a)
    out = {"I_lo": hi1 - T1, "I_hi": hi1}
    if both:
        hi2 = 2 * Pin(a) + d2 + five(a); out.update({"II_lo": hi2 - T2, "II_hi": hi2})
    return out
PROD = {"1.05": ("4.15763620627", "6.96e-12"), "1.132": ("3.145550649375", "5.65e-13"), "1.133": ("3.137529879785", "3.79e-13"),
        "1.14": ("3.082941777752", "5.42e-13"), "3": ("0.3621878911449593537366", "2.89e-23")}
res = {}
for key in ("1.05", "1.132", "1.133", "1.14", "3"):
    r = Aprime(mpf(key))
    mid, rad = mpf(PROD[key][0]), mpf(PROD[key][1])
    inside = all(mid - rad <= r[k] <= mid + rad for k in r)
    res[key] = {k: mp.nstr(v, 30) for k, v in r.items()}
    res[key].update({"producer": "%s +/- %s" % PROD[key], "inside_producer_ball": bool(inside), "five_part": mp.nstr(five(mpf(key)), 25),
                     "I_minus_II": mp.nstr(r["I_hi"] - r["II_hi"], 5), "A_minus_pi": mp.nstr(r["I_hi"] - pi, 12)})
    print("sigma = %-5s I: [%s, %s]  II: [%s, %s]  inside producer ball: %s  A'-pi (I_hi) = %s  [%.0fs]" % (
        key, mp.nstr(r["I_lo"], 25), mp.nstr(r["I_hi"], 25), mp.nstr(r["II_lo"], 25), mp.nstr(r["II_hi"], 25), inside,
        mp.nstr(r["I_hi"] - pi, 12), time.time() - t0), flush=True)
# direct C5-type sum at sigma = 3 (my own): sum over inert p <= X of 2 atan(p^-3) + five-part; missing tail < 2 X^-2 / 2
d3 = sum(2 * atan(mpf(p) ** -3) for p in INERT) + five(mpf(3))
print("A'(3) direct sum over p <= X:", mp.nstr(d3, 25), " method I - direct:", mp.nstr(mpf(res["3"]["I_hi"]) - d3, 5))
res["3"]["direct_sum"] = mp.nstr(d3, 30)
# root of A'(sigma) = pi: secant with Method I on a shorter prime list (tail 1e6^(1-3a) ~ 4e-15), then bracket with the full list
X2 = 1000000; IN2 = [p for p in INERT if p <= X2]
f = lambda a: Aprime(a, IN2, X2, both=False)["I_hi"] - pi
a0, a1 = mpf("1.132"), mpf("1.133"); f0, f1 = f(a0), f(a1)
for it in range(8):
    a2 = a1 - f1 * (a1 - a0) / (f1 - f0); a0, f0, a1, f1 = a1, f1, a2, f(a2)
    if abs(f1) < mpf(10) ** -14: break
root = a1
lo = Aprime(root - mpf(10) ** -10, both=False); hi = Aprime(root + mpf(10) ** -10, both=False)
print("root of A'(sigma) = pi: sigma =", mp.nstr(root, 15), " A'(root-1e-10)-pi in [%s, %s]  A'(root+1e-10)-pi in [%s, %s]" % (
    mp.nstr(lo["I_lo"] - pi, 5), mp.nstr(lo["I_hi"] - pi, 5), mp.nstr(hi["I_lo"] - pi, 5), mp.nstr(hi["I_hi"] - pi, 5)))
res["root"] = {"sigma": mp.nstr(root, 15), "bracket_ok": bool(lo["I_lo"] > pi and hi["I_hi"] < pi)}
# old bound of round b at the same points, to confirm A' <= A
for key in ("1.133", "1.136"):
    a = mpf(key); r = mpf(5) ** (-a)
    print("sigma = %s  arcsin r + arcsin 3r = %s   arcsin(4r/(1+3r^2)) = %s" % (key, mp.nstr(asin(r) + asin(3 * r), 15), mp.nstr(five(a), 15)))
print("total %.0f s" % (time.time() - t0))
json.dump(res, open(OUT, "w"), indent=1)
