"""F33 independent checker. python3 check_cert.py <material> <cert.json> <s1> <s2> [mutant]  (venv-arb python-flint). Exit 2 on a failed control."""
import sys, os, json
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from flint import arb, ctx
ctx.prec = 200
def exact_coefs(mat, N):
    a = [0] * (N + 1); r = int(N ** 0.5) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > N: continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if not 0 < n <= N: continue
                if mat == "nacl": c = 1 if (x + y + z) % 2 == 0 else -1
                elif mat == "col": c = 1 if (x + y) % 2 == 0 else -1
                elif mat == "cscl":      # doubled coordinates: all even +1, all odd -1
                    c = 1 if (x % 2 == 0 and y % 2 == 0 and z % 2 == 0) else (-1 if (x % 2 and y % 2 and z % 2) else 0)
                elif mat == "zns":       # x4 coordinates: Zn at 2*D3 (+1), S at 2*D3+(1,1,1) (-1)
                    if x % 2 == 0 and y % 2 == 0 and z % 2 == 0: c = 1 if (x // 2 + y // 2 + z // 2) % 2 == 0 else 0
                    elif x % 2 and y % 2 and z % 2: c = -1 if ((x - 1) // 2 + (y - 1) // 2 + (z - 1) // 2) % 2 == 0 else 0
                    else: c = 0
                else: raise SystemExit("material")
                a[n] += c
    return a
def primes(m): return [p for p in range(2, m + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]
def tail(s, N):
    R = arb(N).sqrt(); H = arb(3).sqrt() / 2
    return (R / (R - H)) ** (2 * s) * 4 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)
def decimal_ball(s1, s2):
    f1, f2 = Fraction(s1), Fraction(s2); mid, rad = (f1 + f2) / 2, (f2 - f1) / 2
    return arb(mid.numerator) / arb(mid.denominator) + arb(0).union(arb(rad.numerator) / arb(rad.denominator)) * 1 - arb(0) if False else \
        (arb(f1.numerator) / arb(f1.denominator)).union(arb(f2.numerator) / arb(f2.denominator))
def main():
    mat, path, s1s, s2s = sys.argv[1:5]; mutant = sys.argv[5] if len(sys.argv) > 5 and not sys.argv[5].startswith("--") else ""
    G = Guard(); G.pi_check(arb.pi())
    cert = json.load(open(path)); M, N = cert["M"], cert["N"]; pr = primes(M); d = len(pr); assert d == cert["dim"] and pr == cert["primes"]
    leaves = [tuple(l) for l in cert["leaves"]]
    if mutant == "drop_leaf": leaves = leaves[1:]
    # C1 completeness: prefix-free + Kraft sum 1 (exact)
    kraft = sum(Fraction(1, 2 ** len(l)) for l in leaves); srt = sorted(leaves)
    prefix_free = all(srt[i + 1][:len(srt[i])] != srt[i] for i in range(len(srt) - 1))
    G.control("C1_complete_tree" + ("_" + mutant if mutant else ""), kraft == 1 and prefix_free, {"kraft": str(kraft), "leaves": len(leaves)})
    if mutant: G.require(); return
    a = exact_coefs(mat, N)
    if "--plant" in sys.argv: a[next(n for n in range(1, N + 1) if a[n] != 0)] = 0
    s1 = Fraction(s1s); S = decimal_ball(s1s, s2s); S1 = arb(s1.numerator) / arb(s1.denominator)
    # C2 tail vs exact r3 sum over N<n<=2N at sigma 2.2
    r = int((2 * N) ** 0.5) + 1; ex = arb(0)
    cnt = {}
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > 2 * N: continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if N < n <= 2 * N: cnt[n] = cnt.get(n, 0) + 1
    for n, c in cnt.items(): ex += c * arb(n) ** arb("-2.2")
    G.control("C2_tail_formula_exceeds_exact", tail(arb("2.2"), N) > ex, tail(arb("2.2"), N).str(8))
    ns = [n for n in range(1, M + 1) if a[n] != 0]; K = []
    for n in ns:
        v = [0] * d; m = n
        for j, p in enumerate(pr):
            while m % p == 0: v[j] += 1; m //= p
        K.append(v)
    w = [a[n] * arb(n) ** (-S) for n in ns]; wabs = [x.abs_upper() for x in w]
    slack = sum((abs(a[n]) * arb(n) ** (-S1) for n in range(M + 1, N + 1) if a[n] != 0), arb(0)) + tail(S1, N)
    pi = arb.pi(); worst = None; ok = True
    for l in leaves:
        c = [pi] * d; h = [pi] * d
        for e in l:
            j, side = e // 2, e % 2; h[j] = h[j] / 2; c[j] = c[j] + h[j] if side else c[j] - h[j]
        re = arb(0); im = arb(0); var = arb(0)
        for i in range(len(ns)):
            ph = sum((K[i][j] * c[j] for j in range(d) if K[i][j]), arb(0))
            re += w[i] * ph.cos(); im -= w[i] * ph.sin()
            var += wabs[i] * sum((K[i][j] * h[j] for j in range(d) if K[i][j]), arb(0))
        lb = (re * re + im * im).sqrt() - var - slack
        if not lb.lower() > 0: ok = False; worst = lb; break
        if worst is None or lb.lower() < worst.lower(): worst = lb
    print(f"{mat} strip [{s1s},{s2s}] leaves={len(leaves)} certified={ok} worst_lower_endpoint={float(worst.lower().mid()) if worst is not None else None:.6f}")
    if "--plant" in sys.argv: G.control("C3_planted_zero_not_certified", not ok, None)
    else: G.control("STRIP_CERTIFIED", ok, None)
    G.require()
main()
