"""F42 independent checker (smooth truncation + second-order leaf bound), extending F34 E1/check_cert.py.
python3 -I check_cert42.py <material> <cert.json> <s1> <s2> [--plant | drop_leaf | --sound]   (venv-arb, python-flint)
Exit 2 on a failed control. The Rust certificate supplies only M, N and the leaf paths; everything else is recomputed here.

Main sum S = {n <= N : a(n) != 0 and every prime factor of n is <= M}; slack = sum over the other n <= N of |a(n)| n^-s1
plus the Z^3 tail beyond N (F32 formula). Weights w_n = a(n) n^-sm are evaluated at the strip midpoint sm = (s1+s2)/2; the strip is covered by adding
E = sum_{n in S} |a(n)| n^-s1 ln(n) (s2-s1)/2 >= |Z_S(sigma, theta) - Z_S(sm, theta)| for all sigma in [s1, s2] (mean value theorem)
to the slack (the non-smooth part and the tail are decreasing in sigma and are taken at s1).
A leaf (centre c, half-widths h) is certified if either
  (first order)  |Z_S(c)| - sum_n |w_n| (K_n.h) - slack > 0, or
  (second order) Re(e^{-i phi} Z_S(c)) - sum_j |Re(e^{-i phi} dZ_S/dtheta_j(c))| h_j - 1/2 sum_n |w_n| (K_n.h)^2 - slack > 0,
with phi an exact rational near arg Z_S(c) (any unit e^{-i phi} is valid: |Z| >= Re(e^{-i phi} Z), Taylor with remainder)."""
import sys, os, json, random
from fractions import Fraction
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))
from prereg_guard import Guard
from torus_partition_check import is_partition   # addendum 1: exact partition, not only Kraft + prefix-free
from flint import arb, ctx
ctx.prec = 200

def exact_coefs(mat, N):   # identical to F34 E1/check_cert.py for cscl and zns
    a = [0] * (N + 1); r = int(N ** 0.5) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > N: continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if not 0 < n <= N: continue
                if mat == "cscl":
                    c = 1 if (x % 2 == 0 and y % 2 == 0 and z % 2 == 0) else (-1 if (x % 2 and y % 2 and z % 2) else 0)
                elif mat == "zns":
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
def q(fr): return arb(fr.numerator) / arb(fr.denominator)

def leaf_geometry(path, d, extra=0):
    """Dyadic leaf geometry in units of pi: centre cn/2^D, half-width hn/2^D, D = depth + extra (exact integers)."""
    D = len(path) + extra; one = 1 << D
    cn = [one] * d; hn = [one] * d                     # centre pi, half-width pi, as the Rust search (torus [0, 2pi]^d)
    for e in path:
        j, side = e // 2, e % 2; hn[j] //= 2; cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]
    return cn, hn, D

def evaluate(T, cn, hn, D, pi, slack=None):
    """Lower bounds (lb1, lb2) for |Z_S| on the box, slack not subtracted. If slack is given and lb1 - slack > 0,
    the second-order bound is skipped (returned as None)."""
    ns, K, w, wabs = T; d = len(cn); inv = arb(2) ** (-D); ipi = inv * pi
    re = arb(0); im = arb(0); var = arb(0); quad = arb(0); terms = []
    for i in range(len(ns)):
        Ki = K[i]; nz = [(j, Ki[j]) for j in range(d) if Ki[j]]
        ph = arb(sum(k * cn[j] for j, k in nz)) * inv            # exact dyadic phase in units of pi
        cs, sn = ph.cos_pi(), ph.sin_pi()
        re += w[i] * cs; im -= w[i] * sn
        khp = arb(sum(k * hn[j] for j, k in nz)) * ipi; var += wabs[i] * khp; quad += wabs[i] * khp * khp
        terms.append((nz, cs, sn))
    lb1 = (re * re + im * im).sqrt() - var
    if slack is not None and (lb1 - slack).lower() > 0: return lb1, None, re, im
    import math
    phi = Fraction(math.atan2(float(im.mid()), float(re.mid()))).limit_denominator(10 ** 12); P = q(phi)
    u_r, u_i = P.cos(), P.sin()          # Re(e^{-i phi} Z) = cos(phi) Re Z + sin(phi) Im Z, any exact phi is valid
    dre = [arb(0)] * d; dim = [arb(0)] * d
    for i, (nz, cs, sn) in enumerate(terms):
        for j, k in nz:
            dre[j] = dre[j] - w[i] * k * sn; dim[j] = dim[j] - w[i] * k * cs
    lin = sum(((u_r * dre[j] + u_i * dim[j]).abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))
    lb2 = u_r * re + u_i * im - lin - quad / 2
    return lb1, lb2, re, im

def main():
    mat, path, s1s, s2s = sys.argv[1:5]; mode = sys.argv[5] if len(sys.argv) > 5 else ""
    G = Guard(); G.pi_check(arb.pi()); ctx.prec = 96   # pi check at 200 bits, working precision 96 bits
    cert = json.load(open(path)); M, N = cert["M"], cert["N"]; pr = primes(M); d = len(pr)
    G.control("C0_cert_header", d == cert["dim"] and pr == cert["primes"] and cert.get("smooth") is True and cert.get("o2") is True, {"M": M, "N": N})
    leaves = [tuple(l) for l in cert["leaves"]]
    if mode == "drop_leaf": leaves = leaves[1:]
    kraft = sum(Fraction(1, 2 ** len(l)) for l in leaves); srt = sorted(leaves)
    prefix_free = all(srt[i + 1][:len(srt[i])] != srt[i] for i in range(len(srt) - 1))
    partition = is_partition(leaves, d)
    G.control("C1_complete_tree" + ("_" + mode if mode == "drop_leaf" else ""), kraft == 1 and prefix_free and partition, {"kraft": str(kraft), "leaves": len(leaves), "exact_partition": partition})
    if mode == "drop_leaf": G.require(); return
    a = exact_coefs(mat, N)
    if mode == "--plant": a[next(n for n in range(1, N + 1) if a[n] != 0)] = 0
    s1, s2 = Fraction(s1s), Fraction(s2s); S1 = q(s1); SM = q((s1 + s2) / 2); HW = q((s2 - s1) / 2)
    # C2 tail formula >= exact sum over N < n <= 2N at sigma 2.2 (as F33/F34)
    r = int((2 * N) ** 0.5) + 1; cnt = {}
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > 2 * N: continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if N < n <= 2 * N: cnt[n] = cnt.get(n, 0) + 1
    ex = sum((c * arb(n) ** arb("-2.2") for n, c in cnt.items()), arb(0))
    G.control("C2_tail_formula_exceeds_exact", tail(arb("2.2"), N) > ex, tail(arb("2.2"), N).str(8))
    def factor(n):
        v = [0] * d; m = n
        for j, p in enumerate(pr):
            while m % p == 0: v[j] += 1; m //= p
        return v, m == 1
    ns, K = [], []; slack = tail(S1, N)
    for n in range(1, N + 1):
        if a[n] == 0: continue
        v, smooth = factor(n)
        if smooth: ns.append(n); K.append(v); slack += abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW   # E, strip term
        else: slack += abs(a[n]) * arb(n) ** (-S1)
    w = [a[n] * arb(n) ** (-SM) for n in ns]; wabs = [x.abs_upper() for x in w]; T = (ns, K, w, wabs)
    pi = arb.pi()
    if mode == "--sound":   # C5: on 40 leaves, the bounds must not exceed |Z_S| at 10 points of the box (ball evaluation at points)
        rnd = random.Random(42); bad = 0
        for l in rnd.sample(leaves, min(40, len(leaves))):
            cn, hn, D = leaf_geometry(l, d, extra=10); lb1, lb2, _, _ = evaluate(T, cn, hn, D, pi); best = max(lb1.upper(), lb2.upper())
            for _ in range(10):
                x = [cn[j] + (hn[j] >> 10) * rnd.randint(-1024, 1024) for j in range(d)]
                _, _, re, im = evaluate(T, x, [0] * d, D, pi)
                if (re * re + im * im).sqrt().upper() < best: bad += 1
        G.control("C5_bounds_below_point_values", bad == 0, {"violations": bad}); G.require(); return
    worst = None; ok = True; n1 = n2 = 0
    for l in leaves:
        cn, hn, D = leaf_geometry(l, d); lb1, lb2, _, _ = evaluate(T, cn, hn, D, pi, slack)
        if lb2 is None: n1 += 1; lb = lb1 - slack
        else:
            lb = lb2 - slack
            if lb.lower() > 0: n2 += 1
            else: ok = False; worst = lb; break
        if worst is None or lb.lower() < worst.lower(): worst = lb
    print(f"{mat} strip [{s1s},{s2s}] M={M} N={N} terms={len(ns)} slack={slack.str(6)} leaves={len(leaves)} first_order={n1} second_order={n2} certified={ok} worst_lower_endpoint={float(worst.lower().mid()) if worst is not None else None:.6f}", flush=True)
    if mode == "--plant": G.control("C3_planted_zero_not_certified", not ok, None)
    else: G.control("STRIP_CERTIFIED", ok, None)
    G.require()
main()
