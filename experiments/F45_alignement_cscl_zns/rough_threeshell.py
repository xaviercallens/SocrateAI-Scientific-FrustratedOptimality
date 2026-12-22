"""F45 rough estimate (before the PREREG), on the ALREADY KNOWN zeros t<=200 of F22c (training data, declared).
Three-shell model P3(s) = sum_{i<=3} a_i n_i^-s (first three nonzero shells). For each known zero s0: Newton on P3 from s0;
predicted offset = Im(s*)/T - round, observed = Im(s0)/T - round. Prints Spearman rho."""
import re, math, mpmath as mp
SH = {"cscl": ([(3, -8), (4, 6), (8, 12)], 2 * math.pi / math.log(4 / 3)), "zns": ([(3, -4), (8, 12), (11, -12)], 2 * math.pi / math.log(8 / 3))}
def P(sh, s): return sum(a * mp.power(n, -s) for n, a in sh)
def spearman(x, y):
    rk = lambda v: [sorted(v).index(e) for e in v]; rx, ry = rk(x), rk(y); n = len(x)
    return 1 - 6 * sum((a - b) ** 2 for a, b in zip(rx, ry)) / (n * (n * n - 1))
allp, allo = [], []
for m, (sh, T) in SH.items():
    zs = sorted({(float(a), float(b)) for a, b in re.findall(r"zero ([0-9.]+) ([0-9.]+)", open("experiments/F22c_crystals_why/scan_%s.txt" % m).read())}, key=lambda z: z[1])
    for s0, t0 in zs:
        try: r = mp.findroot(lambda s: P(sh, s), mp.mpc(s0, t0))
        except Exception: print(m, "%.4f+%.3fi  P3 Newton: no convergence" % (s0, t0)); continue
        po = float(r.imag) / T - round(float(r.imag) / T); oo = t0 / T - round(t0 / T)
        print(m, "%.4f+%.3fi  obs %+.3f   P3 zero %.4f+%.3fi pred %+.3f" % (s0, t0, oo, float(r.real), float(r.imag), po)); allp.append(po); allo.append(oo)
print("n=%d Spearman rho=%.3f" % (len(allp), spearman(allp, allo)))
