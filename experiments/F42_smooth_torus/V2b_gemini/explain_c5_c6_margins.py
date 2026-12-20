"""Quantitative Arb margin analysis of C5, C6, C2, and absZ_upper on cert_cscl_2.400.json [2.3975, 2.4025].

Computes exact Arb numbers explaining why each mutant is caught or survives, without modifying any repo file.
"""
import json
import os
import random
import sys
from fractions import Fraction

from flint import arb, ctx

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
E1_DIR = os.path.join(REPO, "experiments", "F42_smooth_torus", "E1")
DRY_CERT = "/mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json"

sys.path.insert(0, E1_DIR)


def main():
    # Import functions from check_cert42 without triggering main()... wait: check_cert42 calls main() at top level!
    # So parse check_cert42.py AST without the trailing main() call and exec in an isolated namespace!
    src = open(os.path.join(E1_DIR, "check_cert42.py")).read()
    assert src.rstrip().endswith("main()")
    mod_src = src.rstrip()[:-len("main()")]
    ns_mod = {"__file__": os.path.join(E1_DIR, "check_cert42.py"), "__name__": "check_cert42_lib"}
    exec(compile(mod_src, ns_mod["__file__"], "exec"), ns_mod)

    ctx.prec = 96
    exact_coefs = ns_mod["exact_coefs"]
    primes = ns_mod["primes"]
    tail = ns_mod["tail"]
    q = ns_mod["q"]
    leaf_geometry = ns_mod["leaf_geometry"]
    evaluate = ns_mod["evaluate"]
    absZ_upper = ns_mod["absZ_upper"]

    print("=== 1. absZ_upper ZERO-CROSSING BALL TEST ===")
    z_re = arb(0, "1e-20")
    z_im = arb(0, "1e-20")
    old_sqrt = (z_re * z_re + z_im * z_im).sqrt()
    new_up = absZ_upper(z_re, z_im)
    print(f"zero-crossing ball re={z_re}, im={z_im}:")
    print(f"  old (re*re + im*im).sqrt() = {old_sqrt} (is_nan={old_sqrt.is_nan()})")
    print(f"  new absZ_upper(re, im)     = {new_up} (is_nan={new_up.is_nan()})")
    assert old_sqrt.is_nan() and not new_up.is_nan()

    cert = json.load(open(DRY_CERT))
    M, N = cert["M"], cert["N"]
    pr = primes(M)
    d = len(pr)
    leaves = [tuple(l) for l in cert["leaves"]]
    a = exact_coefs("cscl", N)
    s1, s2 = Fraction("2.3975"), Fraction("2.4025")
    S1, S2 = q(s1), q(s2)
    SM = q((s1 + s2) / 2)
    HW = q((s2 - s1) / 2)

    def factor(n):
        v = [0] * d
        m = n
        for j, p in enumerate(pr):
            while m % p == 0:
                v[j] += 1
                m //= p
        return v, m == 1

    ns, K = [], []
    E_term = arb(0)
    NS = arb(0)
    for n in range(1, N + 1):
        if a[n] == 0:
            continue
        v, smooth = factor(n)
        if smooth:
            ns.append(n)
            K.append(v)
            E_term += abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW
        else:
            NS += abs(a[n]) * arb(n) ** (-S1)

    T_s1 = tail(S1, N)
    slack = T_s1 + E_term + NS
    w = [a[n] * arb(n) ** (-SM) for n in ns]
    wabs = [x.abs_upper() for x in w]
    T = (ns, K, w, wabs)
    pi = arb.pi()

    print("\n=== 2. SLACK & C2 TAIL QUANTITATIVE BREAKDOWN ===")
    print(f"NS (6,141 non-smooth shells at s1=2.3975) = {NS.str(10)} ({float(NS.mid() / slack.mid()) * 100:.2f}% of slack)")
    print(f"E_term (strip MVT on 528 smooth shells)   = {E_term.str(10)} ({float(E_term.mid() / slack.mid()) * 100:.2f}% of slack)")
    print(f"T(s1=2.3975, N=20000)                     = {T_s1.str(10)} ({float(T_s1.mid() / slack.mid()) * 100:.2f}% of slack)")
    print(f"Total slack                               = {slack.str(10)}")

    # C2 octave sum vs full tail formula
    r = int((2 * N) ** 0.5) + 1
    cnt = {}
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > 2 * N:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if N < n <= 2 * N:
                    cnt[n] = cnt.get(n, 0) + 1
    ex_c2 = sum((c * arb(n) ** arb("-2.2") for n, c in cnt.items()), arb(0))
    t_c2 = tail(arb("2.2"), N)
    print(f"C2 exact octave sum (20000 < n <= 40000, s=2.2) = {ex_c2.str(10)}")
    print(f"C2 tail(2.2, 20000)                             = {t_c2.str(10)} (ratio ex/tail = {float(ex_c2.mid() / t_c2.mid()):.6f})")
    print(f"C2 halved tail 0.5 * tail(2.2, 20000)           = {(t_c2 / 2).str(10)} > ex_c2 ? {bool((t_c2 / 2) > ex_c2)}")

    print("\n=== 3. C5 BOX-BY-BOX & POINT-BY-POINT MARGIN ANALYSIS (exact seed=42) ===")
    rnd = random.Random(42)
    D0 = 20
    boxes = []
    for l in rnd.sample(leaves, min(40, len(leaves))):
        cn, hn, D = leaf_geometry(l, d, extra=10)
        boxes.append(("cert_leaf", cn, hn, D))
    for t in range(30):
        D = D0 + 10
        sc = [8, 32, 128][t % 3]
        cn = [rnd.randint(0, 2 << D) for _ in range(d)]
        hn = [(2 << D) // (2 * sc)] * d
        boxes.append((f"rand_pi/{sc}", cn, hn, D))

    # Track max(bound.lower() - v.upper()) and violation counts for baseline and candidate formulas
    stats = {
        "base_lb1": [float("-inf"), 0],
        "base_lb2": [float("-inf"), 0],
        "drop_quad_lb2": [float("-inf"), 0],
        "quad_div4_lb2": [float("-inf"), 0],
        "var_div2_lb1": [float("-inf"), 0],
        "phi_conj_lb2": [float("-inf"), 0],
    }
    by_cohort_drop_quad = {"cert_leaf": 0, "rand_pi/8": 0, "rand_pi/32": 0, "rand_pi/128": 0}
    by_pttype_drop_quad = {"adv_corner": 0, "rand_corner": 0, "interior": 0}

    import math
    inv_cache = {}
    for btype, cn, hn, D in boxes:
        lb1, lb2, re_c, im_c = evaluate(T, cn, hn, D, pi)
        g = evaluate.last_grad
        # Recompute var, quad, lin_conj for exact mutant decomposition on this box
        inv = arb(2) ** (-D)
        ipi = inv * pi
        var = arb(0)
        quad = arb(0)
        terms = []
        for i in range(len(ns)):
            Ki = K[i]
            nz = [(j, Ki[j]) for j in range(d) if Ki[j]]
            ph = arb(sum(k * cn[j] for j, k in nz)) * inv
            cs, sn = ph.cos_pi(), ph.sin_pi()
            khp = arb(sum(k * hn[j] for j, k in nz)) * ipi
            var += wabs[i] * khp
            quad += wabs[i] * khp * khp
            terms.append((nz, cs, sn))
        phi = Fraction(math.atan2(float(im_c.mid()), float(re_c.mid()))).limit_denominator(10 ** 12)
        P = q(phi)
        u_r, u_i = P.cos(), P.sin()
        dre = [arb(0)] * d
        dim = [arb(0)] * d
        for i, (nz, cs, sn) in enumerate(terms):
            for j, k in nz:
                dre[j] = dre[j] - w[i] * k * sn
                dim[j] = dim[j] - w[i] * k * cs
        lin_conj = sum(((u_r * dre[j] - u_i * dim[j]).abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))

        lb2_no_quad = lb2 + quad / 2
        lb2_quad_div4 = lb2 + quad / 4
        lb1_var_div2 = lb1 + var / 2
        lb2_phi_conj = u_r * re_c + u_i * im_c - lin_conj - quad / 2

        pts = [("adv_corner", [cn[j] - (hn[j] if g[j].mid() >= 0 else -hn[j]) for j in range(d)])]
        pts += [("rand_corner", [cn[j] + (hn[j] if rnd.random() < 0.5 else -hn[j]) for j in range(d)]) for _ in range(16)]
        pts += [("interior", [cn[j] + (hn[j] >> 10) * rnd.randint(-1024, 1024) for j in range(d)]) for _ in range(10)]

        for ptype, x in pts:
            _, _, rx, ix = evaluate(T, x, [0] * d, D, pi)
            v = absZ_upper(rx, ix)
            vu = float(v.upper().mid())
            cands = {
                "base_lb1": lb1,
                "base_lb2": lb2,
                "drop_quad_lb2": lb2_no_quad,
                "quad_div4_lb2": lb2_quad_div4,
                "var_div2_lb1": lb1_var_div2,
                "phi_conj_lb2": lb2_phi_conj,
            }
            for kname, bnd in cands.items():
                diff = float(bnd.lower().mid()) - vu
                if diff > stats[kname][0]:
                    stats[kname][0] = diff
                if bnd.lower() > v:
                    stats[kname][1] += 1
                    if kname == "drop_quad_lb2":
                        by_cohort_drop_quad[btype] += 1
                        by_pttype_drop_quad[ptype] += 1

    for kname, (mx, viols) in stats.items():
        print(f"  {kname:16}: violations={viols:4d}/1890 | max(bound.lower - |Z_S|.upper) = {mx:+.6e}")
    print(f"  drop_quad violations by box cohort : {by_cohort_drop_quad}")
    print(f"  drop_quad violations by point type : {by_pttype_drop_quad}")

    print("\n=== 4. C6 STRIP VARIATION MARGIN ANALYSIS (exact seed=42 continuation) ===")
    wS1 = [a[n] * arb(n) ** (-S1) for n in ns]
    wS2 = [a[n] * arb(n) ** (-S2) for n in ns]
    max_diff = 0.0
    for t in range(40):
        D = 30
        x = [rnd.randint(0, 2 << D) for _ in range(d)]
        vals = []
        for ww in (w, wS1, wS2):
            _, _, re_v, im_v = evaluate((ns, K, ww, wabs), x, [0] * d, D, pi)
            vals.append((re_v, im_v))
        for re_v, im_v in vals[1:]:
            dv = float(absZ_upper(re_v - vals[0][0], im_v - vals[0][1]).lower().mid())
            if dv > max_diff:
                max_diff = dv

    # Also check coherent origin x = [0]*d and adversarial phase alignment
    vals0 = [evaluate((ns, K, ww, wabs), [0] * d, [0] * d, 30, pi)[2:] for ww in (w, wS1, wS2)]
    diff_origin = max(float(absZ_upper(rv - vals0[0][0], iv - vals0[0][1]).lower().mid()) for rv, iv in vals0[1:])
    E_up = float(E_term.upper().mid())
    print(f"  E_term                   = {E_up:.8f}")
    print(f"  E_term / 2 (HW/2)        = {E_up / 2:.8f}")
    print(f"  E_term / 4 (HW/4)        = {E_up / 4:.8f}")
    print(f"  max_{'{40 rand pts}'} |dZ_S| = {max_diff:.8f} (ratio to E_term = {max_diff / E_up:.4f})")
    print(f"  origin theta=0   |dZ_S|  = {diff_origin:.8f} (ratio to E_term = {diff_origin / E_up:.4f})")


if __name__ == "__main__":
    main()
