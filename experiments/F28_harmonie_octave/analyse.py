import re, math, sys
from scipy import stats
T = {'T2': 2*math.pi/math.log(2), 'T3': 2*math.pi/math.log(3), 'T5': 2*math.pi/math.log(5)}
def load(f):
    out = []
    try:
        for line in open(f):
            m = re.search(r'zero ([\d.]+) ([\d.]+)', line)
            if m and 200 <= float(m.group(2)) <= 400: out.append(float(m.group(2)))
    except FileNotFoundError: pass
    return out
d = {k: load(f'/home/claude/zetascan/h_{k}.txt') for k in ('nacl', 'cscl', 'zns')}
def dist(ts, P): return [abs(t/P - round(t/P)) for t in ts]
def report(label, ts):
    if not ts: print(label, 'no zeros'); return
    for k, P in T.items():
        x = dist(ts, P); fr = [(t/P) % 1 for t in ts]
        ks = stats.kstest(fr, 'uniform')
        print(f"{label:12s} n={len(ts):2d} {k}: mean dist={sum(x)/len(x):.3f}  KS p={ks.pvalue:.2e}")
report('nacl+cscl', d['nacl'] + d['cscl'])
report('zns', d['zns'])
report('all', d['nacl'] + d['cscl'] + d['zns'])
P = T['T2']; near = {}
for c, ts in d.items():
    for t in ts:
        k = round(t/P)
        if abs(t/P - k) < 0.05: near.setdefault(k, set()).add(c)
print('H4 multiples shared by >=2 crystals:', sorted(k for k, v in near.items() if len(v) >= 2))
for c, ts in d.items(): print(c, [round(t/P, 3) for t in sorted(ts)])
