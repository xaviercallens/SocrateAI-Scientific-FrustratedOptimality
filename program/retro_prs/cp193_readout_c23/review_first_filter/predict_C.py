#!/usr/bin/env python3
"""Reviewer's independent prediction of the readout C from the explicit formula (floating point / mpmath, not rigorous):
C_pred = - sum_rho J(rho-1-it) G(rho-1/2-it) - J(-1-it) G(-1/2-it) + (1/2pi) int D(-3/4+i(y+t)) J(-7/4+iy) G(-5/4+iy) dy,
D = -L'/L, with numerically located zeros (zeros_mp.py).  Also checks the FE formula for D on Re s = -3/4 against a
numerical log-derivative of Lambda, and evaluates the ACTUAL sizes of the pieces the script bounds by E1, E2, E3, E4.
Usage: predict_C.py zeros.json [design]   design = main | no_nulls"""
import sys, json, math
import cmath
import mpmath as mp

zs = json.load(open(sys.argv[1]))["zeros"]
design = sys.argv[2] if len(sys.argv) > 2 else "main"
mp.mp.dps = 30
t = mp.mpf("5.11568333")
FACT = [(mp.mpf(81)/64, 8), (mp.mpf(289)/256, 8)] + ([(mp.mpf(14)/3, 1), (mp.mpf(7)/3, 1)] if design == "main" else [])
T0 = mp.mpf(64)
L6 = mp.log(6)

def J(s):
    s = mp.mpc(s)
    if abs(s) < mp.mpf(10)**-20: return mp.mpf(1)
    v = 24/(21*L6)*(mp.power(2, s) + mp.power(3, s) - 2)/s
    for a in (1, 2, 3, -1, -1):
        v *= (mp.power(2, s) - mp.power(2, a))/(s - a) if abs(s - a) > mp.mpf(10)**-20 else mp.log(2)*mp.power(2, a)
    return v

def G(z):
    z = mp.mpc(z); v = mp.exp(z*mp.log(T0))
    for r, n in FACT: v *= ((1 + mp.exp(z*mp.log(r)))/2)**n
    return v

# sanity: J(0) = 1, J real-positive on the real axis left of 0
print("J(0) =", J(mp.mpf(10)**-25), " J(-1/2) =", J(-0.5), " J(-7/4) =", J(-1.75))

# --- zero sum
tgt = None; others = mp.mpc(0); per = []
for g in zs:
    for gg in (g, -g):
        rho = mp.mpc(0.5, gg)
        c = -J(rho - 1 - mp.mpc(0, t))*G(rho - 0.5 - mp.mpc(0, t))
        if abs(gg - 5.1156833288) < 1e-6: tgt = c
        else:
            others += c; per.append((gg, float(abs(c))))
guard = [p for p in per if abs(p[0]) <= 18]
remote = [p for p in per if abs(p[0]) > 18]
print("target term -B =", tgt)
print("sum |terms| guarded others (E1 actual) =", sum(p[1] for p in guard))
print("sum |terms| remote (zeros found, |gamma|>18) =", sum(p[1] for p in remote), " largest:", sorted(remote, key=lambda p: -p[1])[:4])
triv = -J(mp.mpc(-1, -t))*G(mp.mpc(-0.5, -t))
print("trivial zero term =", triv)

# --- D on Re 7/4 via prime powers up to NP (numpy)
NP = 10**5
sv = bytearray(b'\1')*(NP + 1); sv[:2] = b'\0\0'
for k in range(2, int(NP**0.5) + 1):
    if sv[k]: sv[k*k::k] = b'\0'*((NP - k*k)//k + 1)
primes = [k for k in range(NP + 1) if sv[k]]
def ap(p):
    p = int(p)
    if p == 23: return 1
    chi = 1 if p == 2 else (1 if pow(p % 23, 11, 23) == 1 else -1)
    if chi == -1: return 0
    # count roots of x^3-x-1 mod p directly (different route from the script's x^p == x test)
    if p < 2000:
        r = sum(1 for x in range(p) if (x*x*x - x - 1) % p == 0)
    else:
        # x^p mod (f, p) by repeated squaring on coefficient triples
        def mul(a, b):
            c = [0]*5
            for i in range(3):
                for j in range(3): c[i+j] += a[i]*b[j]
            c[2] += c[4]; c[1] += c[4]; c[1] += c[3]; c[0] += c[3]
            return [c[0] % p, c[1] % p, c[2] % p]
        res, base, e = [1, 0, 0], [0, 1, 0], p
        while e:
            if e & 1: res = mul(res, base)
            base = mul(base, base); e >>= 1
        r = 3 if res == [0, 1, 0] else 0
    return 2 if r == 3 else -1
ns, lam = [], []
for p in primes:
    a1 = ap(p); chi = 0 if p == 23 else (1 if p == 2 else (1 if pow(int(p) % 23, 11, 23) == 1 else -1))
    s = [2, a1]; pk = int(p); j = 1
    while pk <= NP:
        if j >= len(s): s.append(a1*s[-1] - chi*s[-2])
        if s[j]: ns.append(pk); lam.append(math.log(p)*s[j])
        pk *= int(p); j += 1
lns = [math.log(n) for n in ns]; amp = None
def Dser(sig, Y):   # sum Lambda tr n^{-(sig + iY)}
    return sum(l*cmath.exp(-(sig + 1j*Y)*ln) for l, ln in zip(lam, lns))

def Dleft(Y):       # D(-3/4 + iY) via FE
    s = mp.mpc(-0.75, Y)
    return complex(mp.log(mp.mpf(23)/(4*mp.pi**2)) + mp.digamma(s) + mp.digamma(1 - s)) - Dser(1.75, -Y)

# FE check against numerical log derivative of Lambda (zeros_mp.Lam), at two points
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import zeros_mp as Z
for Y in (3.0, 9.0):
    mp.mp.dps = 40
    s = mp.mpc(-0.75, Y)
    f = lambda x: sum(Z.Lam(x, 120))
    lld = mp.diff(f, s)/f(s)
    D_num = -(lld - mp.log(mp.sqrt(23)/(2*mp.pi)) - mp.digamma(s))
    print(f"FE check at Y={Y}: D via FE = {Dleft(Y):.8f}, D via Lambda'/Lambda = {complex(D_num):.8f}")
mp.mp.dps = 30

# --- contour integral, trapezoid on [-80, 80] step h
h = 0.02; ys = [-60 + k*h for k in range(int(120/h) + 1)]
acc = 0j; accabs = 0.0
for y in ys:
    w = complex(J(mp.mpc(-1.75, y))*G(mp.mpc(-1.25, y)))
    d = Dleft(float(y) + float(t))
    acc += d*w*h; accabs += abs(d*w)*h
contour = acc/(2*math.pi)
print("contour term =", contour, " (1/2pi) int |.| =", accabs/(2*math.pi))
Cpred = complex(tgt + others + triv) + contour
print("C_pred =", Cpred)
print("C_arith (run_main.txt) = (-0.37094633497993065 -0.00080471427694113706j)" if design == "main"
      else "C_arith (run_mut_no_nulls.txt) = (-0.20864411514701113 -0.06615177086929160j)")
