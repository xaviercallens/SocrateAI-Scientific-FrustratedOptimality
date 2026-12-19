"""F29 analysis (frozen with PREREG.md). python3 -I analyse29.py <dir with hold_<mat>.json> ; prints the verdict table. Tier X."""
import sys, json, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def ks_p(d):                       # KS test of 2*distance against U(0,1), asymptotic Kolmogorov series
    n = len(d); x = sorted(2 * v for v in d)
    D = max(max((i + 1) / n - v, v - i / n) for i, v in enumerate(x)); lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    return min(1.0, 2 * sum((-1) ** (j - 1) * math.exp(-2 * j * j * lam * lam) for j in range(1, 100)))
def dist(ts, T, off): return [abs((t / T - off) - round(t / T - off)) for t in ts]
def rules(a):                      # a: list of (n, coef) nonzero shells in increasing n
    (n1, c1), (n2, c2) = a[0], a[1]
    A = (2 * math.pi / math.log(n2 / n1), 0.0 if c1 * c2 < 0 else 0.5)
    o = next(((n, c) for n, c in a if n > n1 and c * c1 < 0))
    B = (2 * math.pi / math.log(o[0] / n1), 0.0)
    return A, B
if __name__ == "__main__":
    import harm
    D = sys.argv[1]
    for m in ["nacl", "col", "pent2", "tri3", "pent"]:
        f = os.path.join(D, f"hold_{m}.json")
        if not os.path.exists(f): print(m, "missing"); continue
        r = json.load(open(f)); ts = [z[1] for z in r["zeros"]]; a = harm.coefs(m, 5000)
        sh = [(n, float(a[n])) for n in range(1, 5001) if abs(a[n]) > 1e-9][:8]; A, B = rules(sh)
        if len(ts) == 0: print(f"{m:6s} zeros=0 (window t in [150,400], sigma in [1.55,2.25])"); continue
        dA, dB = dist(ts, *A), dist(ts, *B); d2 = dist(ts, 2 * math.pi / math.log(2), 0); d3 = dist(ts, 2 * math.pi / math.log(3), 0)
        mean = lambda v: sum(v) / len(v)
        print(f"{m:6s} zeros={len(ts):3d} A:T={A[0]:.3f},off={A[1]} mean={mean(dA):.3f} p={ks_p(dA):.1e} | B:T={B[0]:.3f} mean={mean(dB):.3f} p={ks_p(dB):.1e} | T2 {mean(d2):.3f} T3 {mean(d3):.3f}")
