"""F21c verifier, independent recomputation of A(sigma) (mpmath, 40 digits). Not a certificate.
Organisation different from the producer's (no sieve in the main route, no remainder/tail split):
  M1: S(a) = sum_{j>=0} c_j P((2j+1)a), c_j = (2j)!/(4^j j!^2 (2j+1))  (Taylor series of arcsin summed over primes),
      P = mpmath.primezeta.
  M2: P by my own Moebius sum (K = 120, mpmath zeta) in M1, to cross-check mpmath.primezeta.
  M3 (coarse, independent of any zeta identity): direct float sum of arcsin(p^-a) over p <= X = 10^7 plus
      sum_{p>X} p^-a ~ int_X^inf t^-a dli(t) - (pi(X) - li(X)) X^-a = E1((a-1) ln X) - (pi(X)-li(X)) X^-a.
      Expected accuracy ~1e-5 (the neglected term is a * int (pi - li) t^(-a-1) dt).
Usage: python3 -I c1_recompute.py <out.json>
"""
import sys, json, math
import mpmath as mp
mp.mp.dps = 40

def cj(j): return mp.mpf(math.factorial(2 * j)) / (mp.mpf(4) ** j * math.factorial(j) ** 2 * (2 * j + 1))

def mob(n):
    r = 1; d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
            if n % d == 0: return 0
            r = -r
        d += 1
    if n > 1: r = -r
    return r

def P_own(a, K=120):
    return mp.fsum(mp.mpf(mob(k)) / k * mp.log(mp.zeta(k * a)) for k in range(1, K + 1) if mob(k))

def S_series(a, P):
    tot = mp.mpf(0); j = 0
    while True:
        term = cj(j) * P((2 * j + 1) * a); tot += term; j += 1
        if abs(term) < mp.mpf(10) ** -36: return tot

def A(sig, P=mp.primezeta, variant="ok"):
    sig = mp.mpf(sig)
    if variant == "ok":      return S_series(sig, P) + S_series(sig - 11, P) + 2 * S_series(sig - mp.mpf(11) / 2, P)
    if variant == "once":    return S_series(sig, P) + S_series(sig - 11, P) + S_series(sig - mp.mpf(11) / 2, P)
    if variant == "linear":  return P(sig) + P(sig - 11) + 2 * P(sig - mp.mpf(11) / 2)
    raise ValueError

res = {}
prod = {"12.010": "4.35785935674", "12.034": "3.16240265470", "12.035": "3.13456954525"}
print("pi =", mp.nstr(mp.pi, 20))
for s in ["12.010", "12.034", "12.035", "12.040", "12.050", "12.060", "12.080", "12.100", "12.150", "12.200"]:
    a1 = A(s); a2 = A(s, P_own)
    line = f"A({s}) M1 = {mp.nstr(a1, 22)}  M2-M1 = {mp.nstr(a2 - a1, 3)}  A-pi = {mp.nstr(a1 - mp.pi, 8)}"
    if s in prod: line += f"  producer {prod[s]}  diff = {mp.nstr(a1 - mp.mpf(prod[s]), 3)}"
    print(line, flush=True); res[s] = {"M1": mp.nstr(a1, 25), "M2_minus_M1": mp.nstr(a2 - a1, 5)}
# terms at 12.035
s = mp.mpf("12.035")
print("terms at 12.035: S(sigma) =", mp.nstr(S_series(s, mp.primezeta), 15), " S(sigma-11) =", mp.nstr(S_series(s - 11, mp.primezeta), 15),
      " S(sigma-5.5) =", mp.nstr(S_series(s - 5.5, mp.primezeta), 15))
# crossing of pi
root = mp.findroot(lambda x: A(x) - mp.pi, mp.mpf("12.0347"))
print("A(sigma) = pi at sigma =", mp.nstr(root, 12)); res["root"] = mp.nstr(root, 15)
# monotonicity on a fine float grid (decreasing)
vals = [A(mp.mpf(12) + mp.mpf(k) / 1000) for k in range(5, 300, 5)]
print("A decreasing on 12.005..12.295 step 0.005:", all(vals[i] > vals[i + 1] for i in range(len(vals) - 1)))
# mutants seen by the recomputation
for v in ("once", "linear"):
    for s in ("12.010", "12.034", "12.035"):
        m = A(s, variant=v); print(f"mutant {v:7s} A({s}) = {mp.nstr(m, 14)}  minus producer = {mp.nstr(m - mp.mpf(prod[s]), 3)}  <pi: {m < mp.pi}")
        res[f"mutant_{v}_{s}"] = mp.nstr(m, 15)
# M3 coarse direct check
X = 10 ** 7
sv = bytearray([1]) * (X + 1); sv[0] = sv[1] = 0
for i in range(2, int(X ** 0.5) + 1):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
primes = [i for i in range(2, X + 1) if sv[i]]; piX = len(primes)
print("pi(1e7) =", piX, "(known 664579)")
liX = mp.li(X)
for a in ("1.010", "1.034", "1.035", "6.535", "12.035"):
    af = float(a); direct = math.fsum(math.asin(p ** -af) for p in primes)
    am = mp.mpf(a); tail = mp.e1((am - 1) * mp.log(X)) - (piX - liX) * mp.mpf(X) ** (-am) if am < 2 else mp.mpf(0)
    ref = S_series(am, mp.primezeta)
    print(f"M3 S({a}): direct(p<=1e7) = {direct:.12f}  + li-tail = {mp.nstr(direct + tail, 13)}  M1 = {mp.nstr(ref, 13)}  diff = {mp.nstr(direct + tail - ref, 3)}")
    res[f"M3_{a}"] = {"direct_plus_tail": mp.nstr(direct + tail, 15), "M1": mp.nstr(ref, 15)}
json.dump(res, open(sys.argv[1], "w"), indent=1)
