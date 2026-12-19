"""Replay of analyse.py (handoff, unchanged) without scipy, on the archived h_*.txt. Reviewer: Claude (Sonnet 5.5), 19 Dec 2026. Tier X.
KS statistic and asymptotic p computed by hand (same test as scipy.stats.kstest(fr,'uniform') up to the asymptotic approximation)."""
import re, math, os, sys
D = os.path.dirname(os.path.abspath(__file__))
T = {'T2': 2*math.pi/math.log(2), 'T3': 2*math.pi/math.log(3), 'T5': 2*math.pi/math.log(5)}
def load(f):
    return [float(m.group(2)) for l in open(f) if (m := re.search(r'zero ([\d.]+) ([\d.]+)', l)) and 200 <= float(m.group(2)) <= 400]
def ks_p(x):
    n = len(x); x = sorted(x); Dn = max(max((i+1)/n - v, v - i/n) for i, v in enumerate(x)); lam = (math.sqrt(n)+0.12+0.11/math.sqrt(n))*Dn
    return min(1.0, 2*sum((-1)**(j-1)*math.exp(-2*j*j*lam*lam) for j in range(1, 100)))
d = {k: load(os.path.join(D, f'h_{k}.txt')) for k in ('nacl', 'cscl', 'zns')}
def rep(label, ts):
    for k, P in T.items():
        x = [abs(t/P-round(t/P)) for t in ts]; fr = [(t/P) % 1 for t in ts]
        print(f"{label:10s} n={len(ts):2d} {k}: mean dist={sum(x)/len(x):.3f}  KS p={ks_p(fr):.1e}")
rep('nacl+cscl', d['nacl']+d['cscl']); rep('zns', d['zns']); rep('all', sum(d.values(), []))
print({k: len(v) for k, v in d.items()})
P = T['T2']; near = {}
for c, ts in d.items():
    for t in ts:
        k = round(t/P)
        if abs(t/P-k) < 0.05: near.setdefault(k, set()).add(c)
print('H4 multiples shared by >=2 crystals (|dist|<0.05):', sorted(k for k, v in near.items() if len(v) >= 2))

# --- review addition: the test that matches the claim (distance to the nearest multiple, KS of 2*distance vs U(0,1)) and an exact binomial
from math import comb
print('--- KS of 2*distance, and exact binomial P(#{d<0.1} >= observed) under H0 d~U(0,1/2) (P(d<0.1)=0.2)')
for label, ts in (('nacl+cscl', d['nacl']+d['cscl']), ('zns', d['zns']), ('all', sum(d.values(), []))):
    for k, P in T.items():
        x = [abs(t/P-round(t/P)) for t in ts]; m = sum(v < 0.1 for v in x)
        b = sum(comb(len(x), j)*0.2**j*0.8**(len(x)-j) for j in range(m, len(x)+1))
        print(f"{label:10s} {k}: n={len(x):2d} mean={sum(x)/len(x):.3f} KS(2d) p={ks_p([2*v for v in x]):.1e}  within0.1: {m}/{len(x)} binom p={b:.1e}")
