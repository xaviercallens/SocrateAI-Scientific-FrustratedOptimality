import re, math, sys, glob
from scipy import stats
T = {'T2': 2*math.pi/math.log(2), 'T3': 2*math.pi/math.log(3), 'T5': 2*math.pi/math.log(5)}
for f in sorted(glob.glob('z_*.txt')):
    zs = [(float(m.group(1)), float(m.group(2))) for l in open(f) if (m := re.search(r'zero ([\d.]+) ([\d.]+)', l))]
    zs = [z for z in zs if z[0] > (1.05 if f in ('z_check2.txt','z_tri2.txt') else 1.55) and 0 < z[1] <= 150]
    zs = sorted(set((round(a,6), round(b,4)) for a, b in zs), key=lambda z: z[1])
    line = f"{f[2:-4]:7s} n={len(zs):2d}"
    if zs:
        ts = [z[1] for z in zs]
        for k, P in T.items():
            d = [abs(t/P - round(t/P)) for t in ts]
            p = stats.kstest([2*x for x in d], 'uniform').pvalue
            line += f" | {k}: {sum(d)/len(d):.3f} (p={p:.1e})"
        line += f" | max Re={max(z[0] for z in zs):.4f}"
    print(line)
