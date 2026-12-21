"""F45 stage X analysis (prereg/F45). Run with the Arb venv (mpmath): python3 -I x_analyse.py. Exit 2 on control failure."""
import re, os, math, random, subprocess, sys
import mpmath as mp
D = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(D, "../../../rust/zetascan/target/release/zetascan")
CR = {"cscl": dict(T=2 * math.pi / math.log(4 / 3), sig=(1.55, 2.31), win=(200, 500), sh=[(3, -8), (4, 6), (8, 12)]),
      "zns": dict(T=2 * math.pi / math.log(8 / 3), sig=(1.55, 2.20), win=(200, 360), sh=[(3, -4), (8, 12), (11, -12)])}
T2 = 2 * math.pi / math.log(2)
off = lambda t, T: t / T - round(t / T)
def found(kind):
    out = []
    for m in re.finditer(r"zero ([0-9.]+) ([0-9.]+) \|Z\|", open(os.path.join(D, "scans", kind + ".txt")).read()):
        s, t = float(m.group(1)), float(m.group(2))
        if not any(abs(s - a) < 1e-6 and abs(t - b) < 1e-6 for a, b in out): out.append((s, t))
    return sorted(out, key=lambda z: z[1])
def recheck(kind, pts):
    r = subprocess.run(["taskset", "-c", "4,5", Z, kind, "400000", "evalmany"], input="".join("%r %r\n" % p for p in pts), capture_output=True, text=True).stdout
    return [float(x) for x in r.split()]
def tail(n, x, p=0.2): return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(x, n + 1))
def rank(v): o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); [r.__setitem__(i, k) for k, i in enumerate(o)]; return r
def spearman(x, y):
    rx, ry = rank(x), rank(y); n = len(x); return 1 - 6 * sum((a - b) ** 2 for a, b in zip(rx, ry)) / (n * (n * n - 1))
ok_ctrl = True
# C1: NaCl, 7 zeros of Theorem 3
nz = [(s, t) for s, t in found("nacl") if 1.55 <= s <= 2.30 and 0.5 <= t <= 146]
ks = sorted(round(t / T2) for s, t in nz if abs(off(t, T2)) <= 0.1)
c1 = len(nz) == 7 and ks == [1, 4, 5, 8, 10, 11, 14]; ok_ctrl &= c1; print("control C1_nacl_theorem3:", "pass" if c1 else "FAIL", len(nz), ks)
# C2: F22c zeros t<=200 recovered (to 1e-4)
for m in CR:
    ref = {(float(a), float(b)) for a, b in re.findall(r"zero ([0-9.]+) ([0-9.]+)", open(os.path.join(D, "../../F22c_crystals_why/scan_%s.txt" % m)).read())}
    got = found(m); miss = [r for r in ref if not any(abs(r[0] - s) < 1e-4 and abs(r[1] - t) < 1e-4 for s, t in got)]
    c2 = not miss; ok_ctrl &= c2; print("control C2_f22c_%s:" % m, "pass" if c2 else "FAIL", "%d/%d recovered" % (len(ref) - len(miss), len(ref)), miss)
if not ok_ctrl: print("NO VERDICT"); sys.exit(2)
pool_p, pool_o = [], []; nfail = 0
for m, c in CR.items():
    T = c["T"]; cand = [(s, t) for s, t in found(m) if c["sig"][0] <= s <= c["sig"][1] and c["win"][0] <= t <= c["win"][1]]
    vals = recheck(m, cand); kept = [z for z, v in zip(cand, vals) if v < 1e-3]; drop = [(z, v) for z, v in zip(cand, vals) if v >= 1e-3]
    n = len(kept); x = sum(abs(off(t, T)) <= 0.1 for s, t in kept); xw = sum(abs(off(t, T2)) <= 0.1 for s, t in kept)
    print("\n== %s  T=%.10f  window sigma %s t %s" % (m, T, c["sig"], c["win"]))
    for s, t in kept: print("  zero %.6f + %.4fi   t/T=%.4f offset %+.4f" % (s, t, t / T, off(t, T)))
    for (s, t), v in drop: print("  dropped %.6f + %.4fi (|Z|=%.1e at N=400000) offset %+.4f" % (s, t, v, off(t, T)))
    p = tail(n, x) if n else float("nan")
    verdict = "INCONCLUSIVE (n<8)" if n < 8 else ("H SUPPORTED" if p < 1e-3 else "H REFUTED")
    print("  PRIMARY n=%d x=%d P(Bin>=x)=%.3g -> %s" % (n, x, p, verdict))
    nd = n + len(drop); xd = x + sum(abs(off(t, T)) <= 0.1 for (s, t), v in drop)
    print("  sensitivity incl. dropped: n=%d x=%d P=%.3g" % (nd, xd, tail(nd, xd) if nd else float("nan")))
    print("  WRONG PERIOD 2pi/ln2: x'=%d P(Bin>=x')=%.3g (expected > 0.01)" % (xw, tail(n, xw) if n else float("nan")))
    for s0, t0 in kept:
        try: r = mp.findroot(lambda s: sum(a * mp.power(k, -s) for k, a in c["sh"]), mp.mpc(s0, t0))
        except Exception: nfail += 1; continue
        pool_p.append(off(float(r.imag), T)); pool_o.append(off(t0, T))
n3 = len(pool_p)
if n3 >= 3:
    rho = spearman(pool_p, pool_o); rnd = random.Random(45); ge = 0
    for _ in range(10000):
        q = pool_o[:]; rnd.shuffle(q); ge += spearman(pool_p, q) >= rho
    pp = (ge + 1) / 10001
    print("\nSECONDARY three-shell: n=%d (Newton failures %d) Spearman rho=%.3f permutation p=%.4g -> %s" % (n3, nfail, rho, pp, "SUPPORTED" if rho >= 0.5 and pp < 0.01 else "NOT SUPPORTED"))
else: print("\nSECONDARY three-shell: too few points", n3, nfail)
