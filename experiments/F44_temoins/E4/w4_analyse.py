"""F44 W4 analysis (prereg/F44). Reads scans/*.txt (zetascan, N=100000), keeps zeros with 1.55<=sigma<=2.30, 0.5<=t<=146,
dedups (1e-6), re-evaluates each at N=400000 (kept if |Z|<1e-3), counts zeros with |t/T2 - round(t/T2)| <= 0.1.
Pass criterion of the PREREG: P(Bin(n,0.2) >= x) > 0.01, pooled over naclscr:1..5. Exit 0 pass, 1 fail/inconclusive, 2 control fail."""
import re, sys, math, subprocess, os
D = os.path.dirname(os.path.abspath(__file__)); Z = os.path.join(D, "../../../rust/zetascan/target/release/zetascan")
T2 = 2 * math.pi / math.log(2)
def zeros(f):
    out = []
    for m in re.finditer(r"zero ([0-9.]+) ([0-9.]+) \|Z\|=([0-9.e+-]+)", open(f).read()):
        s, t = float(m.group(1)), float(m.group(2))
        if 1.55 <= s <= 2.30 and 0.5 <= t <= 146 and not any(abs(s - a) < 1e-6 and abs(t - b) < 1e-6 for a, b in out): out.append((s, t))
    return out
def recheck_all(kind, pts):
    r = subprocess.run(["taskset", "-c", "4,5", Z, kind, "400000", "evalmany"], input="".join("%r %r\n" % p for p in pts), capture_output=True, text=True).stdout
    return [float(x) for x in r.split()]
def off(t): k = round(t / T2); return k, t / T2 - k
def binom_tail(n, x, p=0.2): return sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(x, n + 1))
res = {}
for kind in ["nacl"] + ["naclscr:%d" % i for i in range(1, 6)] + ["naclscrk:%d" % i for i in range(1, 6)]:
    f = os.path.join(D, "scans", kind.replace(":", "_") + ".txt"); zs = []
    pts = sorted(zeros(f), key=lambda z: z[1])
    for (s, t), v in zip(pts, recheck_all(kind, pts)):
        if v < 1e-3: zs.append((s, t, v))
        else: print("  %s: dropped %.6f+%.6fi (|Z|=%.1e at N=400000)" % (kind, s, t, v))
    res[kind] = zs
    inb = sum(1 for z in zs if abs(off(z[1])[1]) <= 0.1)
    print("%-11s zeros=%2d in_band=%2d  " % (kind, len(zs), inb) + " ".join("%.4f+%.3fi(k=%d,%+.3f)" % (s, t, *off(t)) for s, t, _ in zs))
for i in range(1, 6):   # sign of a(1) a(2) per scrambled seed (descriptive, PREREG)
    r = subprocess.run([Z, "naclscr:%d" % i, "10", "coef"], capture_output=True, text=True).stdout.split("\n")
    a = {int(l.split()[0][2:]): float(l.split()[1][2:]) for l in r if l.startswith("n=")}
    print("naclscr:%d a(1)=%+.0f a(2)=%+.0f -> %s signs" % (i, a[1], a[2], "opposite" if a[1] * a[2] < 0 else "equal"))
# control C4: unscrambled NaCl gives the 7 zeros of Theorem 3 in bands 1,4,5,8,10,11,14
ks = sorted(off(z[1])[0] for z in res["nacl"] if abs(off(z[1])[1]) <= 0.1)
c4 = len(res["nacl"]) == 7 and ks == [1, 4, 5, 8, 10, 11, 14]
print("control C4_positive_nacl:", "pass" if c4 else "FAIL", ks)
if not c4: print("NO VERDICT"); sys.exit(2)
for fam in ("naclscr", "naclscrk"):
    n = sum(len(res["%s:%d" % (fam, i)]) for i in range(1, 6)); x = sum(1 for i in range(1, 6) for z in res["%s:%d" % (fam, i)] if abs(off(z[1])[1]) <= 0.1)
    print("%s pooled: n=%d x=%d fraction=%.3f P(Bin(n,0.2)>=x)=%.3g" % (fam, n, x, x / n if n else float("nan"), binom_tail(n, x) if n else float("nan")))
    if fam == "naclscr": verdict = ("INCONCLUSIVE (n<10)" if n < 10 else ("PASS: alignment disappears" if binom_tail(n, x) > 0.01 else "FAIL: H- refuted, alignment survives scrambling"))
print("W4 (criterion on naclscr):", verdict); sys.exit(0 if verdict.startswith("PASS") else 1)
