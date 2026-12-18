"""Rigorous certificate (Arb ball arithmetic) for zeros of the Leech Epstein zeta
Z(s) = (65520/691) * ( zeta(s) zeta(s-11) - L(Delta, s) )  in the half-plane Re s > 12.

For Re s > 12 everything is evaluated directly:
* zeta(s), zeta(s-11): Arb's rigorous acb.zeta;
* L(Delta,s) = sum_{n<=N} tau(n) n^-s + tail, with |tail| <= sum_{n>N} d(n) n^(11/2-sigma)
  <= 2 N^(7-sigma)/(sigma-7)   (Deligne |tau(n)| <= d(n) n^(11/2), and d(n) <= 2 sqrt n).
Argument principle on a square: each boundary segment is enclosed in a ball B; if the
Arb enclosure of Z(B) excludes 0, the argument varies by less than pi on that segment.
"""
import sys, json, math
from fractions import Fraction
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import leech_zeta as L
ctx.prec = 200
N = 500
TAU = L.tau_list(N)
C = arb(65520)/691

def Z(s, sig_min):
    tail = 2*arb(N)**(7-sig_min)/(sig_min-7)
    LD = sum((TAU[n]*acb(n)**(-s) for n in range(1, N+1)), acb(0))
    LD += acb(arb(0, tail), arb(0, tail))
    return C*(s.zeta()*(s-11).zeta() - LD)

def floor_str(x, d=4):
    """Lower bound printed with d decimals, rounded DOWN (LL-16 D1: '.4f' rounded 12.68635 up to 12.6864)."""
    return format(math.floor(Fraction(x) * 10**d) / Fraction(10**d), f'.{d}f')

def ball(z, rad):
    return acb(arb(z.real, rad), arb(z.imag, rad))

def certify(s0, h, K):
    sig_min = s0.real - 1.1*h   # balls on the left edge reach s0.real - h - h/K; 1.1h covers K >= 32
    assert sig_min > 12
    cs = [s0+complex(-h,-h), s0+complex(h,-h), s0+complex(h,h), s0+complex(-h,h)]
    total = arb(0)
    for c in range(4):
        p, q = cs[c], cs[(c+1) % 4]
        for k in range(K):
            a = p+(q-p)*k/K; b = p+(q-p)*(k+1)/K
            if Z(ball((a+b)/2, abs(b-a)/2*1.001), sig_min).contains(0):
                return None
            total += (Z(acb(b.real,b.imag), sig_min)/Z(acb(a.real,a.imag), sig_min)).arg()
    return total/(2*arb.pi())

zeros = json.load(open("zeros_1000.json"))
out = []
for z in zeros:
    s0 = complex(float(z["re"]), float(z["im"]))
    for h, K in ((1e-2, 32), (1e-3, 32), (1e-4, 64)):
        try: w = certify(s0, h, K)
        except AssertionError: w = None; continue   # carré trop proche de Re s = 12 : essayer plus petit
        if w is not None: break
    ok = w is not None and float(w.lower()) > 0.5 and float(w.upper()) < 1.5
    print(f"s0 = {s0.real:.10f} + {s0.imag:.10f} i | square half-side {h:g} | winding = {w} | "
          f"{'CERTIFIED: exactly one zero, Re s > ' + floor_str(s0.real-h) if ok else 'NOT certified'}", flush=True)
    out.append({"center": [z["re"], z["im"]], "half_side": h, "segments_per_side": K,
                "winding": str(w), "certified_exactly_one_zero": ok, "re_lower_bound": s0.real-h})
json.dump({"method": "Arb argument principle on Z directly", "prec_bits": 200, "N": N,
           "boxes": out}, open("certificate_1000.json", "w"), indent=1)
