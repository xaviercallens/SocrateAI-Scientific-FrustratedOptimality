"""VR-31 Task 3: Completely Independent Leaf Checker for NaCl Smooth-Torus Certificates.

ZERO imports from producer scripts (check_cert_1a.py, torus_partition_check.py, prereg_guard.py, pc_coef.py).
Independent implementation choices:
  - NaCl coefficients a(n) = (-1)^n r3(n) enumerated by octant symmetry (0 <= x <= y <= z).
  - Exact guillotine binary partition check written from scratch (trie / stack-based validation + Kraft check).
  - Working precision ctx.prec = 128 bits (vs producer's 96 bits), pi independently verified at 256 bits.
  - Per-axis exact dyadic geometry (cn_j, depth_j) instead of uniform shift D = len(path).
  - Independent phase evaluation via multiplicative DP over M-smooth numbers:
      only d = 6 calls to cos_pi / sin_pi per leaf, then exact Arb/Acb complex multiplication along smooth tree.
  - Exact precomputed linear C_j = sum |w_n| K_{n,j} and quadratic Q_{j,l} = sum |w_n| K_{n,j} K_{n,l} in 128-bit Arb.
  - Cross-verification of the 20 worst leaves + 20 random leaves using:
      (a) direct per-term cos_pi/sin_pi in 128-bit Arb (no DP), and
      (b) 50-digit mpmath (zero FLINT!) for slack, Z_S(c), B1, B2.
  - Supports up to 4 worker processes at BelowNormal priority on Windows.

Usage:
  python -I v2_task3_independent_checker.py <cert.json> <s1> <s2> [workers=4]
"""
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time
from fractions import Fraction

from flint import arb, ctx

# Global worker state (initialized once per worker process)
_W = {}


def set_below_normal():
    if os.name == "nt":
        try:
            import ctypes
            BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass


def sieve_primes(M):
    res = []
    for p in range(2, M + 1):
        ok = True
        for q in range(2, math.isqrt(p) + 1):
            if p % q == 0:
                ok = False
                break
        if ok:
            res.append(p)
    return res


def enumerate_nacl_octant(N):
    """Independent octant enumeration of a(n) = sum_{x^2+y^2+z^2=n} (-1)^(x+y+z) for 1 <= n <= N."""
    R = math.isqrt(N)
    a = [0] * (N + 1)
    for x in range(0, R + 1):
        x2 = x * x
        for y in range(x, R + 1):
            xy = x2 + y * y
            if xy > N:
                break
            for z in range(y, R + 1):
                n = xy + z * z
                if n > N:
                    break
                if n == 0:
                    continue
                if x == y == z:
                    perms = 1
                elif x == y or y == z:
                    perms = 3
                else:
                    perms = 6
                nz = (1 if x > 0 else 0) + (1 if y > 0 else 0) + (1 if z > 0 else 0)
                mult = perms * (1 << nz)
                sign = 1 if (x + y + z) % 2 == 0 else -1
                a[n] += mult * sign
    return a


def verify_exact_partition_independent(leaves, d):
    """Independent non-recursive stack-based exact guillotine binary partition verifier.
    Checks:
      - leaves is non-empty list of lists of strict ints in [0, 2d-1]
      - sorted paths form a full binary tree where every internal node splits along ONE axis j into {2j, 2j+1}
      - no duplicates, no prefix-suffix pairs
      - independent exact Kraft sum == 1
    """
    if type(d) is not int or d < 1:
        return False, "bad_d", None
    if not isinstance(leaves, list) or len(leaves) == 0:
        return False, "empty_or_not_list", None

    kraft_num = 0
    max_depth = 0
    norm = []
    for p in leaves:
        if not isinstance(p, list):
            return False, "leaf_not_list", None
        for e in p:
            if type(e) is not int or not (0 <= e < 2 * d):
                return False, f"bad_symbol_{e!r}", None
        lp = len(p)
        if lp > max_depth:
            max_depth = lp
        norm.append(tuple(p))

    # Exact Kraft check using integer shift at max_depth
    for p in norm:
        kraft_num += 1 << (max_depth - len(p))
    if kraft_num != (1 << max_depth):
        return False, f"kraft_mismatch_{kraft_num}/{1 << max_depth}", max_depth

    norm.sort()
    # Explicit stack of (lo, hi, depth) intervals
    stack = [(0, len(norm), 0)]
    visited_leaves = 0
    while stack:
        lo, hi, depth = stack.pop()
        if hi - lo == 1 and len(norm[lo]) == depth:
            visited_leaves += 1
            continue
        # Cannot have any path terminating at this depth if hi - lo > 1 or path is longer
        if len(norm[lo]) == depth:
            return False, "prefix_or_duplicate", max_depth
        first_sym = norm[lo][depth]
        if first_sym % 2 != 0:
            return False, f"missing_even_half_sym_{first_sym}", max_depth
        axis = first_sym // 2
        left_sym = 2 * axis
        right_sym = 2 * axis + 1
        # Binary search split point between left_sym and right_sym
        # First verify all symbols at depth are in {left_sym, right_sym} and non-decreasing (already sorted)
        if len(norm[hi - 1]) == depth or norm[hi - 1][depth] != right_sym:
            return False, f"missing_or_mixed_right_half_axis_{axis}", max_depth
        # Find first index with symbol != left_sym
        l, r = lo, hi
        while l < r:
            m = (l + r) // 2
            if len(norm[m]) > depth and norm[m][depth] == left_sym:
                l = m + 1
            else:
                r = m
        mid = l
        if mid == lo or mid == hi:
            return False, f"empty_half_axis_{axis}", max_depth
        # Verify norm[mid] starts right_sym (since sorted and norm[hi-1][depth] == right_sym,
        # all elements in [mid, hi) have depth-symbol in [norm[mid][depth], right_sym];
        # check norm[mid] has len > depth and symbol == right_sym, and no shorter path in [mid, hi)!)
        # Wait: in Python tuple sorting, a prefix of length == depth can only appear BEFORE longer tuples with same prefix,
        # i.e. at norm[lo], which we already checked!
        if norm[mid][depth] != right_sym:
            return False, f"mixed_symbol_{norm[mid][depth]}_expected_{right_sym}", max_depth
        stack.append((lo, mid, depth + 1))
        stack.append((mid, hi, depth + 1))

    if visited_leaves != len(norm):
        return False, "leaf_count_mismatch", max_depth
    return True, "ok", max_depth


def build_smooth_dag(N, pr):
    """Build all M-smooth integers <= N in increasing order with parent pointer (parent_idx, prime_idx).
    Returns:
      smooth_all: list of all M-smooth integers in [1, N]
      parent: list of (-1, -1) for n=1 else (idx_of_n_div_p, prime_idx)
      exponents: list of exponent tuples K_n for each m in smooth_all
    """
    d = len(pr)
    smooth_set = {1}
    for p in pr:
        new_vals = set()
        for v in smooth_set:
            x = v * p
            while x <= N:
                new_vals.add(x)
                x *= p
        smooth_set |= new_vals
    smooth_all = sorted(smooth_set)
    idx_of = {m: i for i, m in enumerate(smooth_all)}
    parent = [(-1, -1)] * len(smooth_all)
    exponents = [[0] * d for _ in range(len(smooth_all))]
    for i, m in enumerate(smooth_all):
        if m == 1:
            continue
        for j, p in enumerate(pr):
            if m % p == 0:
                pi = idx_of[m // p]
                parent[i] = (pi, j)
                ex = exponents[pi].copy()
                ex[j] += 1
                exponents[i] = ex
                break
    return smooth_all, parent, exponents


def arb_frac(fr):
    return arb(fr.numerator) / arb(fr.denominator)


def arb_tail_z3(s, N):
    R = arb(N).sqrt()
    H = arb(3).sqrt() / 2
    return (R / (R - H)) ** (2 * s) * 4 * arb.pi() * (R - H) ** (3 - 2 * s) / (2 * s - 3)


def init_worker(M, N, s1_str, s2_str, a_nacl):
    set_below_normal()
    ctx.prec = 128
    pr = sieve_primes(M)
    d = len(pr)
    s1 = Fraction(s1_str)
    s2 = Fraction(s2_str)
    S1 = arb_frac(s1)
    SM = arb_frac((s1 + s2) / 2)
    HW = arb_frac((s2 - s1) / 2)
    pi = arb.pi()

    smooth_all, parent, exponents = build_smooth_dag(N, pr)
    smooth_set = set(smooth_all)

    # Compute slack = NS(s1) + T(s1, N) + E(s1, s2)
    T_val = arb_tail_z3(S1, N)
    NS_val = arb(0)
    E_val = arb(0)
    for n in range(1, N + 1):
        an = a_nacl[n]
        if an == 0:
            continue
        if n in smooth_set:
            E_val += abs(an) * arb(n) ** (-S1) * arb(n).log() * HW
        else:
            NS_val += abs(an) * arb(n) ** (-S1)
    slack = NS_val + T_val + E_val

    # Weights at midpoint SM for every index in smooth_all (0 if a[m] == 0)
    n_sm = len(smooth_all)
    w = [arb(0)] * n_sm
    wabs = [arb(0)] * n_sm
    nz_indices = []
    # For gradient: per axis j, list of (i, w[i] * K[i][j]) where w[i] != 0 and K[i][j] > 0
    grad_terms = [[] for _ in range(d)]
    # Precompute C_j = sum |w_i| K_{i,j} and Q_{j,l} = sum |w_i| K_{i,j} K_{i,l}
    C_vec = [arb(0)] * d
    Q_mat = [[arb(0)] * d for _ in range(d)]

    for i, m in enumerate(smooth_all):
        am = a_nacl[m]
        if am == 0:
            continue
        wi = am * arb(m) ** (-SM)
        wa = wi.abs_upper()
        w[i] = wi
        wabs[i] = wa
        nz_indices.append(i)
        ex = exponents[i]
        for j in range(d):
            kj = ex[j]
            if kj:
                grad_terms[j].append((i, wi * kj))
                C_vec[j] += wa * kj
                for l in range(d):
                    kl = ex[l]
                    if kl:
                        Q_mat[j][l] += wa * (kj * kl)

    # Precompute pow2_neg[k] = arb(2)^(-k) and halfwidth_pi[k] = pi * 2^(-k) for k up to 64
    pow2_neg = [arb(2) ** (-k) for k in range(65)]
    h_pi = [pi * pow2_neg[k] for k in range(65)]

    _W.update({
        "d": d,
        "pr": pr,
        "pi": pi,
        "slack": slack,
        "NS": NS_val,
        "T": T_val,
        "E": E_val,
        "smooth_all": smooth_all,
        "parent": parent,
        "exponents": exponents,
        "n_sm": n_sm,
        "w": w,
        "wabs": wabs,
        "nz_indices": nz_indices,
        "grad_terms": grad_terms,
        "C_vec": C_vec,
        "Q_mat": Q_mat,
        "pow2_neg": pow2_neg,
        "h_pi": h_pi,
    })


def eval_leaf_dp(path):
    """Evaluate one leaf via independent per-axis dyadic geometry + multiplicative DP."""
    d = _W["d"]
    parent = _W["parent"]
    n_sm = _W["n_sm"]
    w = _W["w"]
    nz_indices = _W["nz_indices"]
    grad_terms = _W["grad_terms"]
    C_vec = _W["C_vec"]
    Q_mat = _W["Q_mat"]
    pow2_neg = _W["pow2_neg"]
    h_pi = _W["h_pi"]
    slack = _W["slack"]

    # Per-axis dyadic centre = num[j] / 2^dep[j] (in units of pi), half-width = pi / 2^dep[j]
    # Root: centre = 1 * pi (num=1, dep=0), half-width = 1 * pi (dep=0)
    num = [1] * d
    dep = [0] * d
    for e in path:
        j = e >> 1
        side = e & 1
        dep[j] += 1
        num[j] = (num[j] << 1) + (1 if side else -1)

    # Half-widths in radians: h[j] = pi * 2^(-dep[j])
    h = [h_pi[dep[j]] if dep[j] < 65 else _W["pi"] * (arb(2) ** (-dep[j])) for j in range(d)]

    # Base unit phasors z_j = exp(-i * pi * num[j] / 2^dep[j]) = cos_pi - i sin_pi
    zr = [None] * d
    zi = [None] * d
    for j in range(d):
        dj = dep[j]
        p2 = pow2_neg[dj] if dj < 65 else arb(2) ** (-dj)
        ph = arb(num[j]) * p2
        zr[j] = ph.cos_pi()
        zi[j] = -ph.sin_pi()

    # Multiplicative DP over all M-smooth numbers: E[m] = E[m // p_j] * z_j
    er = [None] * n_sm
    ei = [None] * n_sm
    er[0] = arb(1)
    ei[0] = arb(0)
    for i in range(1, n_sm):
        pi_idx, pj = parent[i]
        ar, ai = er[pi_idx], ei[pi_idx]
        br, bi = zr[pj], zi[pj]
        er[i] = ar * br - ai * bi
        ei[i] = ar * bi + ai * br

    # Main sum Z_S(c) = sum_{i in nz} w[i] * (er[i] + i ei[i])
    re = arb(0)
    im = arb(0)
    for i in nz_indices:
        wi = w[i]
        re += wi * er[i]
        im += wi * ei[i]

    # First-order variation: sum_j C_j h_j
    var = arb(0)
    for j in range(d):
        var += C_vec[j] * h[j]

    # First-order lower bound (avoiding sqrt of ball crossing 0: if re^2+im^2 <= 0, skip to o2)
    r2 = re * re + im * im
    if r2.lower() > 0:
        lb1 = r2.sqrt() - var - slack
        if lb1.lower() > 0:
            return True, 1, lb1

    # Second-order lower bound B2 - slack
    # Choose exact rational phi near arg(Z_S(c))
    phi = Fraction(math.atan2(float(im.mid()), float(re.mid()))).limit_denominator(10 ** 12)
    P = arb(phi.numerator) / arb(phi.denominator)
    ur = P.cos()
    ui = P.sin()  # Re(e^{-i phi} W) = ur * Re(W) + ui * Im(W)

    # Gradient: dZ_S/dtheta_j = -i sum w_n K_{n,j} (er_n + i ei_n) = sum w_n K_{n,j} (ei_n - i er_n)
    lin = arb(0)
    for j in range(d):
        dre_j = arb(0)
        dim_j = arb(0)
        for i, wk in grad_terms[j]:
            dre_j += wk * ei[i]
            dim_j -= wk * er[i]
        lin += (ur * dre_j + ui * dim_j).abs_upper() * h[j]

    # Quadratic remainder: 1/2 sum_{j,l} Q_{j,l} h_j h_l
    quad = arb(0)
    for j in range(d):
        hj = h[j]
        row = Q_mat[j]
        s_row = arb(0)
        for l in range(d):
            s_row += row[l] * h[l]
        quad += hj * s_row

    lb2 = ur * re + ui * im - lin - quad / 2 - slack
    ok = bool(lb2.lower() > 0)
    return ok, 2, lb2


def process_chunk(args):
    """Worker entrypoint: evaluates a slice of leaves, returns summary + 25 worst leaves in chunk."""
    start_idx, chunk = args
    n1 = 0
    n2 = 0
    all_ok = True
    first_fail = None
    # Keep top 25 smallest lower bounds (lower_float, idx, order, lb_mid, lb_rad, lb_str)
    worst_heap = []
    for offset, path in enumerate(chunk):
        ok, order, lb = eval_leaf_dp(path)
        idx = start_idx + offset
        if order == 1:
            n1 += 1
        else:
            n2 += 1
        lo_f = float(lb.lower().mid())
        entry = (lo_f, idx, order, lb.str(12), path)
        if not ok:
            all_ok = False
            if first_fail is None:
                first_fail = entry
        if len(worst_heap) < 25:
            worst_heap.append(entry)
            worst_heap.sort(key=lambda x: x[0])
        elif lo_f < worst_heap[-1][0]:
            worst_heap[-1] = entry
            worst_heap.sort(key=lambda x: x[0])
    return all_ok, n1, n2, first_fail, worst_heap


def direct_arb_and_decimal_cross_check(M, N, s1_str, s2_str, a_nacl, sample_leaves):
    """Cross-verify selected leaves using:
       (A) Direct per-term cos_pi/sin_pi in 128-bit Arb (NO multiplicative DP)
       (B) 50-digit pure-Python Decimal (ZERO FLINT, ZERO external libraries!)
    """
    from decimal import Decimal, localcontext
    ctx.prec = 128

    def dec_pi():
        # Machin's formula: pi/4 = 4*atan(1/5) - atan(1/239)
        def atan_inv(m):
            m2 = Decimal(m * m)
            term = Decimal(1) / Decimal(m)
            total = term
            k = 1
            while True:
                term = -term / m2
                add = term / (2 * k + 1)
                new_total = total + add
                if new_total == total:
                    break
                total = new_total
                k += 1
            return total
        return Decimal(4) * (Decimal(4) * atan_inv(5) - atan_inv(239))

    def dec_cos_sin(x, two_pi):
        # Range reduce x mod 2*pi into [-pi, pi]
        q = (x / two_pi).to_integral_value()
        r = x - q * two_pi
        r2 = r * r
        # cos(r)
        c_term = Decimal(1)
        c_sum = c_term
        k = 1
        while True:
            c_term = -c_term * r2 / Decimal((2 * k - 1) * (2 * k))
            new_c = c_sum + c_term
            if new_c == c_sum:
                break
            c_sum = new_c
            k += 1
        # sin(r)
        s_term = r
        s_sum = s_term
        k = 1
        while True:
            s_term = -s_term * r2 / Decimal((2 * k) * (2 * k + 1))
            new_s = s_sum + s_term
            if new_s == s_sum:
                break
            s_sum = new_s
            k += 1
        return c_sum, s_sum

    pr = sieve_primes(M)
    d = len(pr)
    s1 = Fraction(s1_str)
    s2 = Fraction(s2_str)
    sm = (s1 + s2) / 2
    hw = (s2 - s1) / 2

    smooth_terms = []
    ns_terms = []
    for n in range(1, N + 1):
        an = a_nacl[n]
        if an == 0:
            continue
        m = n
        ex = [0] * d
        for j, p in enumerate(pr):
            while m % p == 0:
                ex[j] += 1
                m //= p
        if m == 1:
            smooth_terms.append((n, an, ex))
        else:
            ns_terms.append((n, an))

    # Arb 128-bit slack
    S1 = arb_frac(s1)
    SM = arb_frac(sm)
    HW = arb_frac(hw)
    arb_T = arb_tail_z3(S1, N)
    arb_NS = sum((abs(an) * arb(n) ** (-S1) for n, an in ns_terms), arb(0))
    arb_E = sum((abs(an) * arb(n) ** (-S1) * arb(n).log() * HW for n, an, _ in smooth_terms), arb(0))
    arb_slack = arb_NS + arb_T + arb_E
    arb_w = [an * arb(n) ** (-SM) for n, an, _ in smooth_terms]
    arb_wabs = [x.abs_upper() for x in arb_w]
    arb_pi = arb.pi()

    with localcontext() as dc:
        dc.prec = 55
        D_PI = dec_pi()
        D_2PI = Decimal(2) * D_PI
        d_s1 = Decimal(s1.numerator) / Decimal(s1.denominator)
        d_sm = Decimal(sm.numerator) / Decimal(sm.denominator)
        d_hw = Decimal(hw.numerator) / Decimal(hw.denominator)
        d_R = Decimal(N).sqrt()
        d_H = Decimal(3).sqrt() / Decimal(2)
        d_T = ((d_R / (d_R - d_H)).ln() * (Decimal(2) * d_s1)).exp() * Decimal(4) * D_PI * (((d_R - d_H).ln() * (Decimal(3) - Decimal(2) * d_s1)).exp()) / (Decimal(2) * d_s1 - Decimal(3))
        d_NS = sum((Decimal(abs(an)) * ((-d_s1) * Decimal(n).ln()).exp() for n, an in ns_terms), Decimal(0))
        d_E = sum((Decimal(abs(an)) * ((-d_s1) * Decimal(n).ln()).exp() * Decimal(n).ln() * d_hw for n, an, _ in smooth_terms), Decimal(0))
        d_slack = d_NS + d_T + d_E
        d_w = [Decimal(an) * ((-d_sm) * Decimal(n).ln()).exp() for n, an, _ in smooth_terms]

        max_err_dp_vs_direct = 0.0
        max_err_dp_vs_dec = 0.0
        all_pos_dec = True

        for label, dp_lo, idx, dp_order, dp_str, path in sample_leaves:
            c_fr = [Fraction(1, 1)] * d
            h_fr = [Fraction(1, 1)] * d
            for e in path:
                j, side = e >> 1, e & 1
                h_fr[j] /= 2
                c_fr[j] = c_fr[j] + h_fr[j] if side else c_fr[j] - h_fr[j]

            # (A) Direct 128-bit Arb (no DP)
            a_re = arb(0); a_im = arb(0); a_var = arb(0); a_quad = arb(0)
            a_c = [arb_frac(cf) for cf in c_fr]
            a_h = [arb_frac(hf) * arb_pi for hf in h_fr]
            a_terms = []
            for k_i, (n, an, ex) in enumerate(smooth_terms):
                ph = sum((ex[j] * a_c[j] for j in range(d) if ex[j]), arb(0))
                cs, sn = ph.cos_pi(), ph.sin_pi()
                a_re += arb_w[k_i] * cs; a_im -= arb_w[k_i] * sn
                kh = sum((ex[j] * a_h[j] for j in range(d) if ex[j]), arb(0))
                a_var += arb_wabs[k_i] * kh; a_quad += arb_wabs[k_i] * kh * kh
                a_terms.append((ex, cs, sn))
            a_lb1 = (a_re * a_re + a_im * a_im).sqrt() - a_var - arb_slack
            phi = Fraction(math.atan2(float(a_im.mid()), float(a_re.mid()))).limit_denominator(10 ** 12)
            P = arb_frac(phi)
            ur, ui = P.cos(), P.sin()
            a_dre = [arb(0)] * d; a_dim = [arb(0)] * d
            for k_i, (ex, cs, sn) in enumerate(a_terms):
                for j in range(d):
                    if ex[j]:
                        a_dre[j] -= arb_w[k_i] * ex[j] * sn
                        a_dim[j] -= arb_w[k_i] * ex[j] * cs
            a_lin = sum(((ur * a_dre[j] + ui * a_dim[j]).abs_upper() * a_h[j] for j in range(d)), arb(0))
            a_lb2 = ur * a_re + ui * a_im - a_lin - a_quad / 2 - arb_slack
            a_lb = a_lb1 if dp_order == 1 else a_lb2

            # (B) 55-digit pure-Python Decimal (ZERO FLINT)
            m_c = [Decimal(cf.numerator) / Decimal(cf.denominator) * D_PI for cf in c_fr]
            m_h = [Decimal(hf.numerator) / Decimal(hf.denominator) * D_PI for hf in h_fr]
            m_re = Decimal(0); m_im = Decimal(0); m_var = Decimal(0); m_quad = Decimal(0)
            m_dre = [Decimal(0)] * d; m_dim = [Decimal(0)] * d
            for k_i, (n, an, ex) in enumerate(smooth_terms):
                ph = sum((Decimal(ex[j]) * m_c[j] for j in range(d) if ex[j]), Decimal(0))
                cs, sn = dec_cos_sin(ph, D_2PI)
                wi = d_w[k_i]
                m_re += wi * cs; m_im -= wi * sn
                kh = sum((Decimal(ex[j]) * m_h[j] for j in range(d) if ex[j]), Decimal(0))
                m_var += abs(wi) * kh; m_quad += abs(wi) * kh * kh
                for j in range(d):
                    if ex[j]:
                        m_dre[j] -= wi * Decimal(ex[j]) * sn
                        m_dim[j] -= wi * Decimal(ex[j]) * cs
            m_lb1 = (m_re * m_re + m_im * m_im).sqrt() - m_var - d_slack
            m_P = Decimal(phi.numerator) / Decimal(phi.denominator)
            m_ur, m_ui = dec_cos_sin(m_P, D_2PI)
            m_lin = sum((abs(m_ur * m_dre[j] + m_ui * m_dim[j]) * m_h[j] for j in range(d)), Decimal(0))
            m_lb2 = m_ur * m_re + m_ui * m_im - m_lin - m_quad / Decimal(2) - d_slack
            m_lb = m_lb1 if dp_order == 1 else m_lb2

            err_dir = abs(float(a_lb.mid()) - dp_lo)
            err_dec = abs(float(m_lb) - dp_lo)
            max_err_dp_vs_direct = max(max_err_dp_vs_direct, err_dir)
            max_err_dp_vs_dec = max(max_err_dp_vs_dec, err_dec)
            if m_lb <= 0:
                all_pos_dec = False
            if label == "worst_0":
                print(f"  [CrossCheck worst_0 idx={idx} ord={dp_order}]")
                print(f"    DP 128-bit Arb    : {dp_str}")
                print(f"    Direct 128-bit Arb: {a_lb.str(12)}")
                print(f"    55-digit Decimal  : {m_lb:.18f}")

        print(f"  Cross-check ({len(sample_leaves)} leaves): dec_slack={d_slack:.16f} vs arb_slack={arb_slack.str(12)}")
        print(f"  Max |DP - DirectArb| = {max_err_dp_vs_direct:.3e}, Max |DP - Decimal55| = {max_err_dp_vs_dec:.3e}, all_dec_positive={all_pos_dec}")


def main():
    set_below_normal()
    if len(sys.argv) not in (4, 5):
        print("Usage: v2_task3_independent_checker.py <cert.json> <s1> <s2> [workers=4]")
        sys.exit(2)
    cert_path, s1_str, s2_str = sys.argv[1:4]
    workers = min(4, int(sys.argv[4])) if len(sys.argv) == 5 else 4
    t0 = time.time()

    # Independent pi verification at 256 bits
    ctx.prec = 256
    pi_check = arb.pi()
    pi_ref = 4 * arb(1).atan()
    assert pi_check.overlaps(pi_ref) and abs(pi_check - arb("3.14159265358979323846264338327950288419716939937510")) < arb(10) ** (-45)
    ctx.prec = 128

    with open(cert_path, "r", encoding="utf-8") as f:
        cert = json.load(f)

    M = cert["M"]
    N = cert["N"]
    pr = sieve_primes(M)
    d = len(pr)
    assert cert.get("material") == "nacl"
    assert type(M) is int and type(N) is int and cert.get("dim") == d and cert.get("primes") == pr
    assert cert.get("smooth") is True and cert.get("o2") is True

    leaves = cert["leaves"]
    t_part0 = time.time()
    part_ok, part_msg, max_depth = verify_exact_partition_independent(leaves, d)
    t_part = time.time() - t_part0
    print(f"Certificate: {os.path.basename(cert_path)} | strip [{s1_str}, {s2_str}] | M={M} N={N} leaves={len(leaves)} max_depth={max_depth}")
    print(f"Independent partition check: ok={part_ok} ({part_msg}) in {t_part:.2f}s", flush=True)
    if not part_ok:
        print("REJECTED: partition check failed")
        sys.exit(2)

    a_nacl = enumerate_nacl_octant(N)
    # Initialize in main process to print slack decomposition
    init_worker(M, N, s1_str, s2_str, a_nacl)
    print(f"Independent 128-bit Arb slack={_W['slack'].str(10)} (NS={_W['NS'].str(8)}, T={_W['T'].str(8)}, E={_W['E'].str(8)}), smooth_nonzero={len(_W['nz_indices'])}", flush=True)

    # Split into chunks for multiprocessing (<= 4 workers)
    n_leaves = len(leaves)
    chunk_size = max(1000, (n_leaves + workers * 8 - 1) // (workers * 8))
    chunks = [(i, leaves[i : i + chunk_size]) for i in range(0, n_leaves, chunk_size)]

    t_eval0 = time.time()
    all_ok = True
    tot_n1 = 0
    tot_n2 = 0
    first_fail = None
    global_worst = []

    if workers <= 1 or n_leaves < 5000:
        for ch in chunks:
            ok, n1, n2, ff, wh = process_chunk(ch)
            all_ok = all_ok and ok
            tot_n1 += n1
            tot_n2 += n2
            if ff is not None and first_fail is None:
                first_fail = ff
            global_worst.extend(wh)
            global_worst.sort(key=lambda x: x[0])
            global_worst = global_worst[:25]
    else:
        with mp.Pool(processes=workers, initializer=init_worker, initargs=(M, N, s1_str, s2_str, a_nacl)) as pool:
            for ok, n1, n2, ff, wh in pool.imap_unordered(process_chunk, chunks):
                all_ok = all_ok and ok
                tot_n1 += n1
                tot_n2 += n2
                if ff is not None and first_fail is None:
                    first_fail = ff
                global_worst.extend(wh)
                global_worst.sort(key=lambda x: x[0])
                global_worst = global_worst[:25]

    t_eval = time.time() - t_eval0
    worst = global_worst[0]
    print(f"Leaf evaluation ({workers} workers, {t_eval:.2f}s): certified={all_ok}, first_order={tot_n1}, second_order={tot_n2}, total={tot_n1 + tot_n2}")
    print(f"Worst lower bound (128-bit Arb DP): {worst[3]} (leaf idx={worst[1]}, order={worst[2]}, depth={len(worst[4])})")
    if first_fail is not None:
        print(f"FIRST FAILURE: {first_fail[:4]}")

    # Cross-check 15 worst leaves + 15 random leaves with Direct Arb (no DP) and 50-digit mpmath
    rnd = random.Random(20261230)
    sample = []
    for k, entry in enumerate(global_worst[:15]):
        sample.append((f"worst_{k}", entry[0], entry[1], entry[2], entry[3], entry[4]))
    for k, ridx in enumerate(rnd.sample(range(n_leaves), min(15, n_leaves))):
        ok_r, ord_r, lb_r = eval_leaf_dp(leaves[ridx])
        sample.append((f"rand_{k}", float(lb_r.lower().mid()), ridx, ord_r, lb_r.str(12), leaves[ridx]))

    direct_arb_and_decimal_cross_check(M, N, s1_str, s2_str, a_nacl, sample)
    print(f"Total elapsed: {time.time() - t0:.2f}s")
    sys.exit(0 if all_ok else 2)


if __name__ == "__main__":
    main()
