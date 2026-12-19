import re, math, sys
from scipy import stats
f, lo, hi, ratio = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
n2, n1 = map(int, ratio.split('/'))
zs = sorted({(round(float(m.group(1)),4), round(float(m.group(2)),3)) for l in open(f) if (m := re.search(r'zero ([\d.]+) ([\d.]+)', l)) and float(m.group(1)) > 1.55 and lo <= float(m.group(2)) <= hi}, key=lambda z: z[1])
ts = [t for _, t in zs]
print(f, 'n =', len(ts))
for name, P in [(ratio, 2*math.pi/math.log(n2/n1)), ('2', 2*math.pi/math.log(2)), ('3', 2*math.pi/math.log(3))]:
    d = [abs(t/P - round(t/P)) for t in ts]
    if d: print(f"  {name}: mean={sum(d)/len(d):.3f} p={stats.kstest([2*x for x in d],'uniform').pvalue:.1e} share<0.1={sum(x<0.1 for x in d)}/{len(d)}")
