#!/usr/bin/env python3
"""Compact prime-power order readout for the S3 channel of conductor 23 (python-flint / Arb ball arithmetic).

Written with AI assistance (Claude, Anthropic). CC BY 4.0.

Design taken from upstream research/intrinsic-comparison/beta-radius12-guard-and-compact-readout.md (the Q(i) readout)
and general-artin-twisted-compact-certificates.md: the same normalised Alpoge band phi on [-log 96, 0], its transform
J, the pre-twisted observable X_t(u) = e^(u/2) sum_{p,j} log p tr(Frob_p^j) p^(-j(1+it)) phi(u - j log p), the same
rational kernel identity for psi(log(T/n))/n, and the same three-part leakage budget.  What is new here: the channel
(degree 2, conductor 23, gamma factor Gamma_C), two extra "null" averaging factors placed at the two nearest guarded
zeros, a boundary term for the trivial zero of L at s = 0, and an independent implementation in Arb.

Channel.  L(s) = L(s, rho), rho the 2-dimensional representation of the S3 field of x^3 - x - 1, i.e. the weight-1 form
eta(z) eta(23z).  tr(Frob_p^j) = s_j with s_0 = 2, s_1 = a(p), s_j = a(p) s_(j-1) - chi(p) s_(j-2), chi = (-23/.),
a(p) = 2, 0, -1 as x^3 - x - 1 has 3, 1, 0 roots mod p (p != 23); a(23) = 1, chi(23) = 0.
Guard input (not imported zero tables): brackets_T18.json, produced by s3_23_guard.py at T = 18: exactly 18 zeros of
Lambda with |Im s| <= 18 in the strip, all simple and on the line.  The target is the first, tau in bracket 0.

What this is.  Under the guard (which already shows every zero up to height 18 simple), the compact prime-power
statistic reproduces order 1 at the first zero: a finite consistency check of the Euler data against the guard, as in
the upstream Q(i) note, not a new determination of the order.

Usage: readout_c23.py [MODE]   MODE: "" | chi4_reproduce | no_nulls (positive variants) | wrong_trace | no_powers | tune_off (mutants)
Exit code 0 only if: main run and no_nulls (the upstream averaging without the two null factors, a design variant):
every check holds; chi4_reproduce: the upstream Q(i) interval is reproduced; mutants: the order-1 decision is NOT reached."""
import sys, json, time
from fractions import Fraction as Q
from bisect import bisect_right
from math import comb, isqrt
from pathlib import Path
from flint import arb, acb, ctx

ctx.prec = 192
MUT = sys.argv[1] if len(sys.argv) > 1 else ""
HERE = Path(__file__).resolve().parent
res = {"mutant": MUT, "prec": ctx.prec}; fails = []
def check(name, ok, detail):
    res[name] = {"ok": bool(ok), "detail": detail}; print(("PASS " if ok else "FAIL ") + name + " : " + detail, flush=True)
    if not ok: fails.append(name)
def A(q): q = Q(q); return arb(q.numerator)/arb(q.denominator)
def hi(x): return float(x.upper())*(1 + 1e-12)
def lo(x): return float(x.lower())*(1 - 1e-12) if x.lower() > 0 else float(x.lower())*(1 + 1e-12)
t0 = time.time()

# ---------------------------------------------------------------- exact Frobenius data
def sieve(n):
    good = bytearray(b"\1")*(n + 1); good[:2] = b"\0\0"
    for k in range(2, isqrt(n) + 1):
        if good[k]: good[k*k::k] = b"\0"*((n - k*k)//k + 1)
    return [k for k in range(2, n + 1) if good[k]]
def polmulmod(a, b, p):                      # (a*b) mod (x^3 - x - 1, p), a, b of degree <= 2
    c = [0]*5
    for i in range(3):
        for j in range(3): c[i + j] += a[i]*b[j]
    for d in (4, 3):                          # x^3 = x + 1
        c[d - 2] += c[d]; c[d - 3] += c[d]; c[d] = 0
    return [c[0] % p, c[1] % p, c[2] % p]
def nroots_class(p):                          # 3 if x^p = x mod (f, p) (f splits), else None
    r, b, e = [1, 0, 0], [0, 1, 0], p
    while e:
        if e & 1: r = polmulmod(r, b, p)
        b = polmulmod(b, b, p); e >>= 1
    return r == [0, 1 % p, 0]
def chi23(p):
    if p == 23: return 0
    if p == 2: return 1                        # 23 = 7 mod 8
    return 1 if pow(p % 23, 11, 23) == 1 else -1   # (-23/p) = (p/23) for odd p
def ap_c23(p):
    if p == 23: return 1
    if chi23(p) == -1: return 0
    return 2 if nroots_class(p) else -1
def traces(p, jmax, ap, ch):
    s = [2, ap]
    while len(s) <= jmax: s.append(ap*s[-1] - ch*s[-2])
    return s
def chi4(n): return 0 if n % 2 == 0 else (1 if n % 4 == 1 else -1)

# cross-check of the Frobenius law against q-expansion coefficients of eta(z) eta(23z) (independent route)
def eta_coeffs(N):
    pent = [0]*N; k = 0
    while True:
        hit = False
        for e in (k*(3*k - 1)//2, k*(3*k + 1)//2):
            if e < N: pent[e] = (-1)**k; hit = True
        if not hit: break
        k += 1
    r = [0]*N
    for i, x in enumerate(pent):
        if x:
            for j, y in enumerate(pent):
                if i + 23*j >= N: break
                if y: r[i + 23*j] += x*y
    return [0] + r[:N - 1]
NQ = 3000
EC = eta_coeffs(NQ + 1)
bad = 0
for p in sieve(NQ):
    s, pk, j = [1, ap_c23(p)], p, 1                # Hecke recursion a(p^(j+1)) = a(p) a(p^j) - chi(p) a(p^(j-1))
    while pk <= NQ:
        if EC[pk] != s[j]: bad += 1
        s.append(ap_c23(p)*s[-1] - chi23(p)*s[-2]); pk *= p; j += 1
mult_bad = sum(1 for m in range(2, NQ + 1) for n in range(2, NQ//m + 1)
               if m < n and m*n <= NQ and __import__("math").gcd(m, n) == 1 and EC[m*n] != EC[m]*EC[n] and m < 60)
check("K0 Frobenius law = q-expansion of eta(z)eta(23z) at every prime power <= 3000, multiplicative on coprime pairs (m < 60)",
      bad == 0 and mult_bad == 0, f"prime-power mismatches {bad}, coprime mismatches {mult_bad}")
cnt = {2: 0, 0: 0, -1: 0}
for p in sieve(6000):
    if p != 23: cnt[ap_c23(p)] += 1
res["ap_counts_p_lt_6000"] = cnt

# ---------------------------------------------------------------- band, kernel, design
LOG2, LOG3, LOG6 = arb(2).log(), arb(3).log(), arb(6).log()
MASS = 21*LOG6
def Jfun(s):                                   # normalised transform of the Alpoge band (upstream formula (2))
    s = acb(s)
    v = A(24)/MASS*((A(2)**s + A(3)**s - 2)/s)
    for a in (1, 2, 3, -1, -1): v *= (A(2)**s - A(2)**a)/(s - a)
    return v
if MUT == "chi4_reproduce":
    TUNE = Q(6021, 1000); FACT = [(Q(81, 64), 8), (Q(289, 256), 8)]; T0 = Q(64)
    trace_of = lambda p, j: (1 if p % 4 == 1 else (-1)**j) if p != 2 else 0
else:
    BR = json.loads((HERE/"brackets_T18.json").read_text())["brackets"]
    BRQ = [(Q(a), Q(b)) for a, b in BR]
    TUNE = Q(511568333, 10**8)                 # inside 1e-8 of the certified target bracket
    if MUT == "tune_off": TUNE += Q(3, 2)
    FACT = [(Q(81, 64), 8), (Q(289, 256), 8), (Q(14, 3), 1), (Q(7, 3), 1)]
    if MUT == "no_nulls": FACT = FACT[:2]
    T0 = Q(64)
    def trace_of(p, j):
        if MUT == "wrong_trace":               # mutant: Frobenius of the wrong field (every split prime counted as 2)
            ap = 0 if chi23(p) == -1 else (1 if p == 23 else 2)
        else: ap = ap_c23(p)
        if MUT == "no_powers" and j > 1: return 0
        return traces(p, j, ap, chi23(p))[j]

# translates u = log T with T = T0 * prod r^k, weight prod binom(n,k)/2^n
TR = [(T0, Q(1))]
for r, n in FACT:
    TR = [(T*r**k, w*Q(comb(n, k), 2**n)) for T, w in TR for k in range(n + 1)]
TMAX = max(T for T, _ in TR); NMAX = int(96*TMAX)
res["translates"] = len(TR); res["N"] = NMAX

# ---------------------------------------------------------------- prefix sums over prime powers n <= NMAX
t1 = time.time()
tw = A(TUNE)
ent = []
for p in sieve(NMAX):
    lp = arb(p).log(); n, j = p, 1
    while n <= NMAX:
        tr = trace_of(p, j)
        if tr: ent.append((n, j, lp, tr))
        n *= p; j += 1
ent.sort()
keys = [e[0] for e in ent]
pref = [[acb(0)] for _ in range(6)]
for n, j, lp, tr in ent:
    ln = j*lp
    c = acb(0, -tw*ln).exp()*(lp*tr)                      # log p * tr * n^(-i t)
    items = (c, c*ln, c/n, c/n**2, c/n**3, c/n**4)
    for k in range(6): pref[k].append(pref[k][-1] + items[k])
res["prime_powers"] = len(keys); res["seconds_prefix"] = round(time.time() - t1, 1)
def seg(k, a, b): return pref[k][b] - pref[k][a]
def moment(t, start, stop):
    mid = max(start, min(stop, bisect_right(keys, t)))
    tA = A(t)
    left = (seg(0, start, mid)*(A(Q(25, 12)) + tA.log()) - seg(1, start, mid))/tA
    for k, co in zip(range(2, 6), (A(4), -3*tA, A(Q(4, 3))*tA**2, -A(Q(1, 4))*tA**3)):
        left += seg(k, mid, stop)*co
    return left
BI = [Q(-16), Q(78), Q(-247, 2), Q(281, 4), Q(-15), Q(1)]
C = acb(0)
for T, w in TR:
    start, stop = bisect_right(keys, T), bisect_right(keys, 96*T)
    val = acb(0)
    for i, b in enumerate(BI):
        s = 2**i*T
        val += (moment(2*s, start, stop) + moment(3*s, start, stop) - 2*moment(s, start, stop))*A(b)
    C += val*(A(w)*A(T).sqrt())
C = C/MASS
res["C"] = str(C); res["seconds_arith"] = round(time.time() - t1, 1)
print(f"readout C = {C}   ({len(keys)} prime powers <= {NMAX}, {len(TR)} translates)", flush=True)

if MUT == "chi4_reproduce":
    ok = C.real.lower() > A(Q(-378705508382093, 10**15)) and C.real.upper() < A(Q(-378705508382090, 10**15))
    check("K5 reproduces the upstream Q(i) compact readout interval (-0.378705508382093, -0.378705508382090)", ok,
          f"Re C = {C.real}")
    res["fails"] = fails; print(json.dumps(res)); sys.exit(0 if not fails else 1)

# ---------------------------------------------------------------- analytic budget
def Gfun(z):                                   # E_u[e^(z u)] for the translate distribution
    z = acb(z); v = (z*A(T0).log()).exp()
    for r, n in FACT: v *= ((1 + (z*A(r).log()).exp())/2)**n
    return v
def ball(a, b): return (A(a) + A(b))/2 + (A(b) - A(a))/2*arb(0, 1)
tgt = BRQ[0]
eta = ball(tgt[0] - TUNE, tgt[1] - TUNE)
B = Jfun(acb(-A(Q(1, 2)), eta))*Gfun(acb(0, eta))
res["B"] = str(B)
# E1: every other guarded zero (|Im| <= 18, simple, on the line), each over its full certified bracket
ords = [b for b in BRQ[1:]] + [(-b, -a) for a, b in BRQ]
E1 = arb(0)
for a, b in ords:
    y = ball(a - TUNE, b - TUNE)
    E1 += abs(Jfun(acb(-A(Q(1, 2)), y))*Gfun(acb(0, y))).upper()
# E2: zeros beyond the guard (|Im| > 18), position in the strip unknown.  For b <= 0, |J(b+iy)| <= JC/|y|^6.
JC = A(24)/(21*arb("1.791"))*4*3*5*9*A(Q(3, 2))**2      # log 6 > 1.791; numerators bounded with |2^s|, |3^s| <= 1
check("K6 log 6 > 1.791 (used in the J tail constant)", LOG6 > arb("1.791"), str(LOG6))
pre = A(T0).sqrt()
for r, n in FACT: pre *= A(r)**(A(n)/4)
def Gb(y):                                     # sup over x in [-1/2, 1/2] of |G(x+iy)|, divided by pre
    v = arb(1)
    for r, n in FACT:
        h = A(r).log(); v *= ((y*h/2).cos()**2 + (h/4).sinh()**2)**(A(n)/2)
    return v
Ytop, Ybot, YCUT = A(18) - A(TUNE), -A(18) - A(TUNE), 60
worst = arb(0); steps = 0
for side in (1, -1):
    y0 = Ytop if side == 1 else -Ybot          # |y| starts here on each side
    k = 0
    while True:
        a = y0 + A(Q(k, 100)); b = y0 + A(Q(k + 1, 100))
        if a > YCUT: break
        yb = (a + b)/2 + (b - a)/2*arb(0, 1)
        v = JC*(4 + yb**2)/yb**6*Gb(yb*side)
        worst = arb(max(worst.upper(), v.upper())); k += 1; steps += 1
tailc = arb(1)
for r, n in FACT: tailc *= (1 + (A(r).log()/4).sinh()**2)**(A(n)/2)
tail = JC*(4 + A(YCUT)**2)/A(YCUT)**6*tailc          # 1/y^4-type decay is monotone beyond YCUT
worst = arb(max(worst.upper(), tail.upper()))
# Hadamard budget: sum_rho 1/(4 + (gamma - t)^2) <= Re Lambda'/Lambda(2 + it)
def vonmangoldt_sum(sig, N):
    s = arb(0)
    for p in sieve(N):
        lp = arb(p).log(); pk = p
        while pk <= N: s += lp/A(pk)**sig; pk *= p
    return s
LM2 = vonmangoldt_sum(2, 10**5) + (1 + arb(10**5).log())/10**5 * 2        # tail sum_{n>N} log n / n^2 <= 2(1+log N)/N
s2 = acb(2, A(TUNE))
HAD = (A(23).log()/2 - (2*arb.pi()).log() + s2.digamma().real + 2*LM2)
E2 = worst*pre*HAD
# E3: left contour Re w = -3/4.  L'/L(s) = -log 23 - psi_C(s) - psi_C(1-s) - L'/L(1-s), psi_C(s) = -log 2 pi + psi(s).
LM74 = vonmangoldt_sum(Q(7, 4), 2*10**5)
LM74 += 4*(arb(2*10**5).log() + 4)/A(2*10**5)**Q(3, 4)       # tail sum_{n>N} log n n^(-7/4) <= 4(log N + 4) N^(-3/4)
# |L'/L(-3/4+iY)| <= log 23 + |psi_C(s)| + |psi_C(1-s)| + |L'/L(7/4-iY)|, s = -3/4+iY, w = 1-s = 7/4-iY.
# Binet: psi(w) = log w - 1/(2w) - 2 int_0^oo t dt/((t^2+w^2)(e^(2 pi t)-1)); for Re w = 7/4, |t^2+w^2| >= 2
# (>= 49/16 - Y^2 if |Y| <= 1, >= 2 (7/4)|Y| otherwise) and int t/(e^(2 pi t)-1) = 1/24, so
# |psi(w)| <= log|w| + pi/2 + 2/7 + 1/24.  Reflection psi(s) = psi(w) - pi cot(pi s), |cot(pi(-3/4+iY))| = 1 exactly.
# Hence |L'/L(-3/4+iY)| <= c1 + 2 log(|Y| + 2) with c1 below (|w| <= |Y| + 7/4).
c1 = A(23).log() + 2*(2*arb.pi()).log() + 2*(arb.pi()/2 + A(Q(2, 7)) + A(Q(1, 24))) + arb.pi() + 2*LM74
def dlog_left(Y):                                # Y an arb ball
    m = arb(max(abs(float(Y.lower())), abs(float(Y.upper()))) + 1e-9)
    return c1 + 2*(m + 2).log()
JLc = A(24)/(21*arb("1.791"))*(2 + A(2)**(-A(7)/4) + A(3)**(-A(7)/4))
for a in (1, 2, 3, -1, -1): JLc *= A(2)**a + A(2)**(-A(7)/4)
X0, H = 200, Q(1, 20)
integ = arb(0); k = 0
while True:
    a = -X0 + k*H
    if a >= X0: break
    xb = A(a + H/2) + A(H/2)*arb(0, 1)
    integ += abs(Jfun(acb(-A(Q(7, 4)), xb)))*dlog_left(xb + A(TUNE))*A(H); k += 1
# tails |x| > X0: |J(-7/4+ix)| <= JLc/|x|^6, and |L'/L(-3/4+iY)| <= c1 + 2 log(|Y| + 2) as derived above.
ctail = c1
tailI = 2*JLc*(ctail + 2*(A(2*X0)).log() + 1)/(5*A(X0)**5)  # int_X0^oo (c + 2 log 2x)/x^6 = (c + 2 log 2X0 + 2/5)/(5 X0^5); log(|x|+t+2) <= log 2|x|
E3 = (integ + tailI)/(2*arb.pi())*A(T0)**(-A(5)/4)
# E4: trivial zero of L at s = 0 (simple: Gamma pole, Lambda(0) = Lambda(1) != 0)
E4 = abs(Jfun(acb(-1, -A(TUNE)))*Gfun(acb(-A(Q(1, 2)), -A(TUNE))))
E = arb(E1.upper()) + arb(E2.upper()) + arb(E3.upper()) + arb(E4.upper())
res.update({"E1_guarded": hi(E1), "E2_remote": hi(E2), "E2_sup": hi(worst), "E2_prefactor": hi(pre), "hadamard": hi(HAD),
            "E3_contour": hi(E3), "E4_trivial_zero": hi(E4), "E_total": hi(E), "mesh_steps_remote": steps})
print(f"budget: E1 {hi(E1):.3e}  E2 {hi(E2):.3e} (sup {hi(worst):.2e} x prefactor {hi(pre):.1f} x Hadamard {hi(HAD):.3f})  "
      f"E3 {hi(E3):.3e}  E4 {hi(E4):.3e}  total {hi(E):.4f}", flush=True)
print(f"target multiplier B = {B}", flush=True)

# ---------------------------------------------------------------- decision: C = -n B + err, |err| <= E, n >= 0 integer
ReC, ReB = C.real, B.real
consistent = [n for n in range(0, 6) if not ((ReC + n*ReB).lower() > E.upper() or (ReC + n*ReB).upper() < -E.upper())]
big = (ReC + 5*ReB).lower() > E.upper()           # every n >= 5 is excluded too, since Re B > 0
decided = consistent == [1] and big and ReB.lower() > 0
res["orders_consistent"] = consistent
check("order readout: n = 1 is the only order consistent with the prime-power arithmetic and the analytic budget",
      decided, f"Re C = {ReC}, Re B = {ReB}, E < {hi(E):.4f}, consistent orders {consistent}")
res["seconds"] = round(time.time() - t0, 1); res["fails"] = fails
print(json.dumps(res))
if MUT in ("", "no_nulls"):
    sys.exit(0 if not fails else 1)
sys.exit(0 if "order readout: n = 1 is the only order consistent with the prime-power arithmetic and the analytic budget" in fails else 1)
