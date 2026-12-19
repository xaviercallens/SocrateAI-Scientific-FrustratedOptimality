# POST HOC exploration (palier X) — to design Harmonie 3; not a test.
import re, math, glob
from scipy import stats
lead = {'nacl': [(1,-6),(2,12),(3,-8),(4,6)], 'cscl': [(3,-8),(4,6),(8,12),(11,-24)], 'zns': [(3,-4),(8,12),(11,-12),(16,6)],
        'perov': [(2,-24),(3,32),(4,12),(6,-48)], 'tri3d': [(1,-6),(2,-12),(3,16),(4,-6)], 'stripe': [(1,2),(2,-4),(3,-8),(4,6)]}
files = {'nacl':'z0_nacl.txt','cscl':'z0_cscl.txt','zns':'z0_zns.txt','perov':'z_perov.txt','tri3d':'z_tri3d.txt','stripe':'z_stripe.txt'}
def zeros(f):
    s = {(round(float(m.group(1)),4), round(float(m.group(2)),3)) for l in open(f) if (m := re.search(r'zero ([\d.]+) ([\d.]+)', l)) and float(m.group(1)) > 1.55}
    return sorted(t for _, t in s)
for k, f in files.items():
    ts = zeros(f); out = []
    cands = {}
    for i in range(len(lead[k])):
        for j in range(i+1, len(lead[k])):
            (n1,a1),(n2,a2) = lead[k][i], lead[k][j]
            if a1*a2 < 0: cands[f"{n2}/{n1}"] = 2*math.pi/math.log(n2/n1)
    cands['2'] = 2*math.pi/math.log(2); cands['3'] = 2*math.pi/math.log(3)
    for name, P in cands.items():
        d = [abs(t/P - round(t/P)) for t in ts]
        out.append(f"{name}:{sum(d)/len(d):.3f}(p={stats.kstest([2*x for x in d],'uniform').pvalue:.0e})")
    print(f"{k:6s} n={len(ts):2d} ", " ".join(out))
