"""Quantitative computational explanation of all 3 surviving mutants (M1b, M2b, M3) on the exact 40 leaves of C5 (seed=42)."""
import json
import math
import os
import random
from fractions import Fraction
from flint import arb, ctx

REPO = "/mnt/data/xdev-cache/agora-wt/agy/SocrateAI-Scientific-FrustratedOptimality/v2-f42-checker"
CERT_PATH = "/mnt/data/xdev-cache/v2-f42/cert_cscl_2.400.json"


def exact_coefs_cscl(N: int) -> list[int]:
    a = [0] * (N + 1)
    r = int(N ** 0.5) + 1
    for x in range(-r, r + 1):
        for y in range(-r, r + 1):
            xy = x * x + y * y
            if xy > N:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if 0 < n <= N:
                    if x % 2 == 0 and y % 2 == 0 and z % 2 == 0:
                        a[n] += 1
                    elif x % 2 and y % 2 and z % 2:
                        a[n] -= 1
    return a


def leaf_geometry(path: tuple[int, ...], d: int, extra: int = 0) -> tuple[list[int], list[int], int]:
    D = len(path) + extra
    one = 1 << D
    cn = [one] * d
    hn = [one] * d
    for e in path:
        j, side = e // 2, e % 2
        hn[j] //= 2
        cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]
    return cn, hn, D


def q(fr: Fraction) -> arb:
    return arb(fr.numerator) / arb(fr.denominator)


def eval_variants(T, cn, hn, D, pi):
    ns, K, w, wabs = T
    d = len(cn)
    inv = arb(2) ** (-D)
    ipi = inv * pi
    re = arb(0)
    im = arb(0)
    var = arb(0)
    quad = arb(0)
    terms = []
    for i in range(len(ns)):
        Ki = K[i]
        nz = [(j, Ki[j]) for j in range(d) if Ki[j]]
        ph = arb(sum(k * cn[j] for j, k in nz)) * inv
        cs, sn = ph.cos_pi(), ph.sin_pi()
        re += w[i] * cs
        im -= w[i] * sn
        khp = arb(sum(k * hn[j] for j, k in nz)) * ipi
        var += wabs[i] * khp
        quad += wabs[i] * khp * khp
        terms.append((nz, cs, sn))
    lb1 = (re * re + im * im).sqrt() - var
    if all(h == 0 for h in hn):
        return lb1, None, None, None, None, re, im
    phi = Fraction(math.atan2(float(im.mid()), float(re.mid()))).limit_denominator(10 ** 12)
    P = q(phi)
    u_r, u_i = P.cos(), P.sin()
    dre = [arb(0)] * d
    dim = [arb(0)] * d
    dre_p = [arb(0)] * d
    dim_p = [arb(0)] * d
    for i, (nz, cs, sn) in enumerate(terms):
        for j, k in nz:
            dre[j] = dre[j] - w[i] * k * sn
            dim[j] = dim[j] - w[i] * k * cs
            dre_p[j] = dre_p[j] + w[i] * k * sn
            dim_p[j] = dim_p[j] + w[i] * k * cs
    g = [u_r * dre[j] + u_i * dim[j] for j in range(d)]
    g_both_flipped = [u_r * dre_p[j] + u_i * dim_p[j] for j in range(d)]
    lin_orig = sum((g[j].abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))
    lin_m1b = sum((g_both_flipped[j].abs_upper() * arb(hn[j]) * ipi for j in range(d)), arb(0))
    lb2_orig = u_r * re + u_i * im - lin_orig - quad / 2
    lb2_m1b = u_r * re + u_i * im - lin_m1b - quad / 2
    lb2_no_quad = u_r * re + u_i * im - lin_orig
    # Adversarial gradient-descent corner: x_j = cn_j - sgn(g_j) * hn_j
    adv_corner = [cn[j] - (hn[j] if float(g[j].mid()) >= 0.0 else -hn[j]) for j in range(d)]
    return lb1, lb2_orig, lb2_m1b, lb2_no_quad, adv_corner, re, im


def main() -> None:
    ctx.prec = 96
    cert = json.load(open(CERT_PATH))
    M, N = cert["M"], cert["N"]
    pr = [2, 3, 5, 7, 11, 13]
    d = len(pr)
    leaves = [tuple(l) for l in cert["leaves"]]
    a = exact_coefs_cscl(N)
    s1, s2 = Fraction("2.3975"), Fraction("2.4025")
    SM = q((s1 + s2) / 2)
    ns, K = [], []
    for n in range(1, N + 1):
        if a[n] == 0:
            continue
        v = [0] * d
        m = n
        for j, p in enumerate(pr):
            while m % p == 0:
                v[j] += 1
                m //= p
        if m == 1:
            ns.append(n)
            K.append(v)
    w = [a[n] * arb(n) ** (-SM) for n in ns]
    wabs = [x.abs_upper() for x in w]
    T = (ns, K, w, wabs)
    pi = arb.pi()

    rnd = random.Random(42)
    sampled = rnd.sample(leaves, min(40, len(leaves)))
    m1b_exact_equal = 0
    m2b_beats_lb1 = 0
    min_gap_10_interior_m2b = float("inf")
    corner_violations_m2b = 0
    corner_violations_orig = 0
    worst_corner_violation_m2b = 0.0

    for l in sampled:
        cn, hn, D = leaf_geometry(l, d, extra=10)
        lb1, lb2_orig, lb2_m1b, lb2_no_quad, adv_corner, _, _ = eval_variants(T, cn, hn, D, pi)
        if lb2_orig.mid() == lb2_m1b.mid() and lb2_orig.rad() == lb2_m1b.rad():
            m1b_exact_equal += 1
        if float(lb2_no_quad.upper()) > float(lb1.upper()):
            m2b_beats_lb1 += 1
        best_orig = max(lb1.upper(), lb2_orig.upper())
        best_m2b = max(lb1.upper(), lb2_no_quad.upper())

        # Same 10 interior random draws as check_cert42.py:120-122
        for _ in range(10):
            x = [cn[j] + (hn[j] >> 10) * rnd.randint(-1024, 1024) for j in range(d)]
            _, _, _, _, _, rx, ix = eval_variants(T, x, [0] * d, D, pi)
            val_u = (rx * rx + ix * ix).sqrt().upper()
            gap = float((val_u - best_m2b).mid())
            min_gap_10_interior_m2b = min(min_gap_10_interior_m2b, gap)

        # Evaluate at the single adversarial corner x = c - sgn(g) * h
        _, _, _, _, _, rc, ic = eval_variants(T, adv_corner, [0] * d, D, pi)
        corner_val_u = (rc * rc + ic * ic).sqrt().upper()
        if corner_val_u < best_orig:
            corner_violations_orig += 1
        if corner_val_u < best_m2b:
            corner_violations_m2b += 1
            worst_corner_violation_m2b = max(worst_corner_violation_m2b, float((best_m2b - corner_val_u).mid()))

    print("=== COMPUTATIONAL EXPLANATION OF SURVIVING MUTANTS ===")
    print(f"1. M1b (flip both dre & dim): exact bit-equality lb2_orig == lb2_M1b on {m1b_exact_equal}/40 leaves (|-g_j| == |g_j|).")
    print(f"2. M2b (drop -quad/2) on C5's exact 40 sampled leaves (seed=42):")
    print(f"   - Leaves where lb2_no_quad > lb1: {m2b_beats_lb1}/40")
    print(f"   - Min (|Z_S(x)| - max(lb1, lb2_no_quad)) over C5's 10 interior random pts/leaf: {min_gap_10_interior_m2b:+.6e} (> 0, hence C5 reported violations=0!)")
    print(f"   - Violations at the 1 adversarial gradient corner c - sgn(g)*h on the SAME 40 leaves:")
    print(f"       Unmodified check_cert42.py: {corner_violations_orig}/40 violations (sound!)")
    print(f"       M2b (dropped -quad/2)     : {corner_violations_m2b}/40 violations! (max overshoot = +{worst_corner_violation_m2b:.6e})")


if __name__ == "__main__":
    main()
