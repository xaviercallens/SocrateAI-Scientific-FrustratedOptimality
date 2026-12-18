"""F18b verifier, independent recomputation of A(sigma). mpmath only (no python-flint), 40 digits.
Organisation different from the producer's (no Moebius / prime-zeta formula):
  log(L/zeta)(a) = log(1-5^-a) - 2 sum_inert atanh(p^-a)            (Euler product at a real point a > 1)
  2 atan x = 2 atanh x - 4 sum_{j>=0} x^(4j+3)/(4j+3)
=> sum_inert 2 atan(p^-a) = log zeta(a) - log L(a,chi) + log(1-5^-a) + D(a),
   D(a) = sum_inert [2 atan(p^-a) - 2 atanh(p^-a)]   (terms ~ -(4/3) p^-3a: summed directly for p <= X = 10^7,
   tail in [-(4/3) X^(1-3a)/(3a-1) * 1.0000001, 0]).
L(a,chi) from mpmath.dirichlet with the explicit table [0,1,-1,-1,1] (Legendre symbol mod 5).
Also: (B) crude direct sum over inert p <= X plus a PNT-type tail estimate (few digits only),
      (C) verifier's sharper variant A'(sigma) with the joint bound arcsin(4r/(1+3r^2)) for (1-w)/(1+3w).
Usage: python3 -I vb1_recompute.py <out.json>
"""
import sys, json, time
import mpmath as mp
mp.mp.dps = 40
t0 = time.time()
X = 10 ** 7
sv = bytearray([1]) * (X + 1); sv[0] = sv[1] = 0
for i in range(2, int(X ** 0.5) + 1):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
INERT = [p for p in range(2, X + 1) if sv[p] and p % 5 in (2, 3)]
SPLIT_N = sum(1 for p in range(2, X + 1) if sv[p] and p % 5 in (1, 4))
print("inert primes <= 1e7:", len(INERT), " split:", SPLIT_N, flush=True)
TAB = [0, 1, -1, -1, 1]
# character sanity: the table is the Legendre symbol (n^2 mod 5 == +-1)
assert all(TAB[n % 5] == (1 if pow(n, 2, 5) == 1 else -1) for n in range(1, 5))
assert all(TAB[(n * n) % 5] == 1 for n in range(1, 5))
l1 = mp.dirichlet(1, TAB); ref = 2 * mp.log((1 + mp.sqrt(5)) / 2) / mp.sqrt(5)
print("L(1,chi) mpmath:", mp.nstr(l1, 28), " ref:", mp.nstr(ref, 28), " diff:", mp.nstr(abs(l1 - ref), 3))

def parts(a):
    a = mp.mpf(a)
    T = mp.log(mp.zeta(a)) - mp.log(mp.dirichlet(a, TAB)) + mp.log(1 - mp.mpf(5) ** (-a))
    D = mp.mpf(0); direct = mp.mpf(0)
    for p in INERT:
        x = mp.mpf(p) ** (-a)
        at = mp.atan(x)
        direct += 2 * at
        D += 2 * at - 2 * mp.atanh(x)
    tailD = mp.mpf(4) / 3 * mp.mpf(X) ** (1 - 3 * a) / (3 * a - 1) * (1 + mp.mpf(10) ** -7)   # D_true in [D - tailD, D]
    return T, D, tailD, direct

def A(a):
    a = mp.mpf(a)
    T, D, tailD, direct = parts(a)
    w = mp.mpf(5) ** (-a)
    arcs = mp.asin(w) + mp.asin(3 * w)
    joint = mp.asin(4 * w / (1 + 3 * w * w))
    S_hi = T + D; S_lo = T + D - tailD
    # (B) crude: direct sum + tail  sum_{p>X inert} 2 p^-a  ~  int_X^oo t^-a/log t dt = E1((a-1) log X)
    crude = direct + mp.e1((a - 1) * mp.log(X))
    return {"A_lo": S_lo + arcs, "A_hi": S_hi + arcs, "crude": crude + arcs, "Asharp_hi": S_hi + joint,
            "S_hi": S_hi, "tailD": tailD}

out = {}
for sg in ["1.05", "1.135", "1.136", "1.15", "1.1733", "3"]:
    r = A(sg)
    out[sg] = {k: mp.nstr(v, 25) for k, v in r.items()}
    print(f"sigma={sg}: A in [{mp.nstr(r['A_lo'],22)}, {mp.nstr(r['A_hi'],22)}] width {mp.nstr(r['tailD'],3)}"
          f"  pi-A_hi={mp.nstr(mp.pi-r['A_hi'],8)}  crude(B)={mp.nstr(r['crude'],10)}  A'(sharp)={mp.nstr(r['Asharp_hi'],15)}"
          f"  [{time.time()-t0:.0f}s]", flush=True)

# threshold of the producer's criterion and of the sharper variant, by bisection, using the producer-style closed form
# is avoided: reuse T and a cheaper D with primes <= 10^5 (tail of D beyond 1e5 < 3e-13, irrelevant at 1e-6).
SM = [p for p in INERT if p <= 10 ** 5]
def Aq(a, sharp):
    a = mp.mpf(a)
    T = mp.log(mp.zeta(a)) - mp.log(mp.dirichlet(a, TAB)) + mp.log(1 - mp.mpf(5) ** (-a))
    D = mp.fsum(2 * mp.atan(mp.mpf(p) ** (-a)) - 2 * mp.atanh(mp.mpf(p) ** (-a)) for p in SM)
    w = mp.mpf(5) ** (-a)
    return T + D + (mp.asin(4 * w / (1 + 3 * w * w)) if sharp else mp.asin(w) + mp.asin(3 * w))
mp.mp.dps = 25
for sharp in (False, True):
    lo, hi = mp.mpf("1.12"), mp.mpf("1.14")
    for _ in range(24):
        mid = (lo + hi) / 2
        if Aq(mid, sharp) > mp.pi: lo = mid
        else: hi = mid
    out["threshold_sharp" if sharp else "threshold"] = mp.nstr(hi, 9)
    print("root of A%s(sigma) = pi (float, +-1e-6): %s" % ("'" if sharp else "", mp.nstr(hi, 9)))
print(f"elapsed {time.time()-t0:.0f}s")
json.dump(out, open(sys.argv[1], "w"), indent=1)
