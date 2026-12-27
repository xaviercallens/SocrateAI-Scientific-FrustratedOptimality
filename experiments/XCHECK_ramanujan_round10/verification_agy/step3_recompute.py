#!/usr/bin/env python3
"""Independent Step 3 verification script (Gemini 4 Carbon).

Uses ONLY /mnt/data/xdev-cache/venv-arb/bin/python3 (python-flint Arb + fmpz_poly)
and the lab's charge definitions (experiments/F32_dominance/E2_exact/coef.py for
NaCl, CsCl, ZnS; F31/bohr.py & H116.md for col and tri3; F41 for diamond).
Does NOT import round5_lib, round6_lib, round10_lib, or any h*.py under review.
"""
from __future__ import annotations

import importlib.util
import json
import math
import time
from fractions import Fraction
from pathlib import Path

from flint import arb, ctx, fmpq, fmpz_poly

ctx.prec = 256  # 256-bit ball arithmetic (twice the producer's 128-bit fixed-point)

REPO = Path(__file__).resolve().parents[3]
COEF_PATH = REPO / "experiments" / "F32_dominance" / "E2_exact" / "coef.py"

spec = importlib.util.spec_from_file_location("lab_coef", COEF_PATH)
assert spec is not None and spec.loader is not None
lab_coef = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab_coef)


def enumerate_3d_direct(nmax: int) -> dict[str, list[Fraction]]:
    """Literal point-by-point 3D ball enumeration for 0 <= n <= nmax calling coef.py's q()."""
    r = math.isqrt(nmax)
    a_nacl = [0] * (nmax + 1)
    a_col = [0] * (nmax + 1)
    a_tri3_x2 = [0] * (nmax + 1)
    a_cscl = [0] * (nmax + 1)
    a_zns = [0] * (nmax + 1)
    a_diam = [0] * (nmax + 1)

    q_lab = lab_coef.q
    for x in range(-r, r + 1):
        x2 = x * x
        px = x & 1
        for y in range(-r, r + 1):
            xy = x2 + y * y
            if xy > nmax:
                continue
            py = y & 1
            col_xy = -1 if ((x + y) & 1) else 1
            mz = math.isqrt(nmax - xy)
            for z in range(-mz, mz + 1):
                n = xy + z * z
                if n == 0:
                    continue
                a_nacl[n] += q_lab("nacl", x, y, z)
                a_cscl[n] += q_lab("cscl", x, y, z)
                a_zns[n] += q_lab("zns", x, y, z)
                a_col[n] += col_xy
                a_tri3_x2[n] += 2 if ((x + y + z) % 3 == 0) else -1
                pz = z & 1
                if (px == 0 and py == 0 and pz == 0 and (x + y + z) % 4 == 0) or (
                    px == 1 and py == 1 and pz == 1 and (x + y + z) % 4 == 3
                ):
                    a_diam[n] += 1

    return {
        "nacl": [Fraction(v) for v in a_nacl],
        "col": [Fraction(v) for v in a_col],
        "tri3": [Fraction(v, 2) for v in a_tri3_x2],
        "cscl": [Fraction(v) for v in a_cscl],
        "zns": [Fraction(v) for v in a_zns],
        "diamond": [Fraction(v) for v in a_diam],
    }


def trunc(p: fmpz_poly, length: int) -> fmpz_poly:
    return fmpz_poly([int(p[i]) for i in range(min(len(p), length))])


def mul_trunc(p: fmpz_poly, q: fmpz_poly, length: int) -> fmpz_poly:
    return trunc(p * q, length)


def cube_trunc(p: fmpz_poly, length: int) -> fmpz_poly:
    p2 = mul_trunc(p, p, length)
    return mul_trunc(p2, p, length)


def verify_periodicity_against_coef_py() -> None:
    """Verify on [-16, 16]^3 that lab_coef.q(kind, x, y, z) depends solely on (x%4, y%4, z%4)."""
    q_lab = lab_coef.q
    for kind in ("nacl", "cscl", "zns"):
        for x in range(-16, 17):
            for y in range(-16, 17):
                for z in range(-16, 17):
                    assert q_lab(kind, x, y, z) == q_lab(kind, x % 4, y % 4, z % 4)


def enumerate_3d_poly(nmax: int) -> tuple[dict[str, list[Fraction]], list[int]]:
    """Exact 3D ball enumeration on [-R, R]^3 for n <= nmax via 1D coordinate residue polynomials."""
    verify_periodicity_against_coef_py()
    r = math.isqrt(nmax)
    length = nmax + 1

    c4 = [[0] * length for _ in range(4)]
    c3 = [[0] * length for _ in range(3)]
    for u in range(-r, r + 1):
        u2 = u * u
        if u2 <= nmax:
            c4[u % 4][u2] += 1
            c3[u % 3][u2] += 1

    P = [fmpz_poly(c4[j]) for j in range(4)]
    Q = [fmpz_poly(c3[j]) for j in range(3)]

    P_ev = P[0] + P[2]
    P_od = P[1] + P[3]
    P_all = P_ev + P_od
    P_alt = P_ev - P_od

    r3_poly = cube_trunc(P_all, length)
    nacl_poly = cube_trunc(P_alt, length)
    col_poly = mul_trunc(mul_trunc(P_alt, P_alt, length), P_all, length)
    cscl_poly = cube_trunc(P_ev, length) - cube_trunc(P_od, length)

    zns_ev = cube_trunc(P[0], length) + 3 * mul_trunc(P[0], mul_trunc(P[2], P[2], length), length)
    zns_od = cube_trunc(P[1], length) + 3 * mul_trunc(P[1], mul_trunc(P[3], P[3], length), length)
    zns_poly = zns_ev - zns_od
    diam_poly = zns_ev + zns_od

    S0 = (
        cube_trunc(Q[0], length)
        + cube_trunc(Q[1], length)
        + cube_trunc(Q[2], length)
        + 6 * mul_trunc(Q[0], mul_trunc(Q[1], Q[2], length), length)
    )
    tri3_x2_poly = 3 * S0 - r3_poly

    def to_fracs(poly: fmpz_poly, den: int = 1) -> list[Fraction]:
        out = [Fraction(0)] * length
        for n in range(1, length):
            out[n] = Fraction(int(poly[n]), den)
        return out

    r3 = [int(r3_poly[n]) for n in range(length)]
    r3[0] = 1
    coefs = {
        "nacl": to_fracs(nacl_poly),
        "col": to_fracs(col_poly),
        "tri3": to_fracs(tri3_x2_poly, 2),
        "cscl": to_fracs(cscl_poly),
        "zns": to_fracs(zns_poly),
        "diamond": to_fracs(diam_poly),
    }
    return coefs, r3


def producer_closed_abs(r3: list[int], nmax: int) -> dict[str, list[Fraction]]:
    """Closed formulas for |a_X(n)| stated in the docstrings/code of h116.py and h117.py."""
    kcol = (Fraction(1), Fraction(1, 3), Fraction(1, 3), Fraction(1))

    def nine(n: int) -> int:
        return r3[n // 9] if n % 9 == 0 else 0

    out: dict[str, list[Fraction]] = {k: [Fraction(0)] * (nmax + 1) for k in ("nacl", "col", "tri3", "cscl", "zns")}
    for n in range(1, nmax + 1):
        out["nacl"][n] = Fraction(r3[n])
        out["col"][n] = Fraction(r3[n]) * kcol[n % 4]
        if n % 3 == 1:
            out["tri3"][n] = Fraction(r3[n], 2)
        elif n % 3 == 2:
            out["tri3"][n] = Fraction(r3[n], 4)
        else:
            out["tri3"][n] = abs(Fraction(9 * nine(n) - r3[n], 8))
        out["cscl"][n] = Fraction((r3[n // 4] if n % 4 == 0 else 0) + (r3[n] if n % 8 == 3 else 0))
        out["zns"][n] = Fraction(r3[n // 4] if n % 8 == 0 else 0) + (Fraction(r3[n], 2) if n % 8 == 3 else Fraction(0))
    return out


def build_spf(nmax: int) -> list[int]:
    spf = list(range(nmax + 1))
    for i in range(2, math.isqrt(nmax) + 1):
        if spf[i] == i:
            for j in range(i * i, nmax + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf


def arb_pow_table(nmax: int, spf: list[int], sigma_str: str) -> list[arb]:
    """Rigorous 256-bit Arb table of n^(-sigma) for 1 <= n <= nmax."""
    qf = Fraction(sigma_str)
    neg_s = -arb(fmpq(qf.numerator, qf.denominator))
    pw = [arb(0)] * (nmax + 1)
    pw[1] = arb(1)
    for n in range(2, nmax + 1):
        p = spf[n]
        if p == n:
            pw[n] = arb(n) ** neg_s
        else:
            pw[n] = pw[p] * pw[n // p]
    return pw


def arb_from_frac(q: Fraction) -> arb:
    if q.denominator == 1:
        return arb(q.numerator)
    return arb(fmpq(q.numerator, q.denominator))


def partial_and_blocks_arb(
    abs_a: list[Fraction], n1: int, n_mid1: int, n_mid2: int, n_hi: int, pw: list[arb]
) -> tuple[arb, arb, arb, arb]:
    """Single-pass rigorous Arb computation of:
      - normalized partial S up to n_mid2 (= 142^2),
      - normalized partial S up to n_hi (= 400^2),
      - unnormalized block sum over (n_mid1, n_mid2] (= (71^2, 142^2]),
      - unnormalized block sum over (n_mid2, n_hi] (= (142^2, 400^2]).
    """
    acc = arb(0)
    b_71_142 = arb(0)
    b_142_400 = arb(0)
    p_mid2 = arb(0)
    for n in range(n1 + 1, n_hi + 1):
        an = abs_a[n]
        if an:
            term = arb_from_frac(an) * pw[n]
            acc += term
            if n_mid1 < n <= n_mid2:
                b_71_142 += term
            elif n > n_mid2:
                b_142_400 += term
        if n == n_mid2:
            p_mid2 = acc
    first = arb_from_frac(abs_a[n1]) * pw[n1]
    return p_mid2 / first, acc / first, b_71_142, b_142_400


def leech_counts_independent(mmax: int) -> list[int]:
    """Compute Leech shell counts N(2m) for 0 <= m <= mmax via TWO independent routes:
    Route 1: Theta_Leech(q) = E_4(q)^3 - 720 * Delta(q),
    Route 2: (65520 / 691) * (sigma_11(m) - tau(m)).
    """
    length = mmax + 1
    e_coeffs = [0] * length
    k = 0
    while True:
        e1 = k * (3 * k - 1) // 2
        e2 = k * (3 * k + 1) // 2
        if e1 >= length:
            break
        sgn = -1 if (k & 1) else 1
        e_coeffs[e1] += sgn
        if k > 0 and e2 < length:
            e_coeffs[e2] += sgn
        k += 1
    ep = fmpz_poly(e_coeffs)
    ep2 = mul_trunc(ep, ep, length)
    ep3 = mul_trunc(ep2, ep, length)
    ep6 = mul_trunc(ep3, ep3, length)
    ep12 = mul_trunc(ep6, ep6, length)
    ep24 = mul_trunc(ep12, ep12, length)
    tau = [0] + [int(ep24[m - 1]) for m in range(1, length)]

    sig3 = [0] * length
    sig11 = [0] * length
    for d in range(1, length):
        d3 = d ** 3
        d11 = d ** 11
        for m in range(d, length, d):
            sig3[m] += d3
            sig11[m] += d11

    e4_poly = fmpz_poly([1] + [240 * sig3[m] for m in range(1, length)])
    e4_cubed = cube_trunc(e4_poly, length)

    nv = [0] * length
    nv[0] = 1
    for m in range(1, length):
        c_theta = int(e4_cubed[m]) - 720 * tau[m]
        num = 65520 * (sig11[m] - tau[m])
        assert num % 691 == 0, f"691 divisibility failed at m={m}"
        c_formula = num // 691
        assert c_theta == c_formula, f"Leech mismatch at m={m}"
        assert c_theta >= 0
        nv[m] = c_theta
    assert nv[1] == 0 and nv[2] == 196560 and nv[3] == 16773120
    return nv


def partial_D_leech_arb(nv: list[int], m_hi: int, sigma_str: str) -> arb:
    qf = Fraction(sigma_str)
    s = arb(fmpq(qf.numerator, qf.denominator))
    acc = arb(0)
    half = arb(1) / arb(2)
    for m in range(3, m_hi + 1):
        acc += arb(nv[m]) * ((arb(m) * half) ** (-s))
    return acc / arb(196560)


def main() -> None:
    t0 = time.time()
    N_LITERAL = 3600       # 60^2: 3x producer's n<=1200 check, 9x n<=400 check (literal coef.py q() call per point)
    N_PROD = 142 * 142     # 20164: producer's cutoff
    N_POLY = 400 * 400     # 160000: 7.93x producer's N, 133x producer's n<=1200 check
    M_LEECH = 10000

    print(f"[1/4] Literal 3D point-by-point enumeration calling coef.py q() up to N = {N_LITERAL}...", flush=True)
    c_direct = enumerate_3d_direct(N_LITERAL)
    print(f"      done in {time.time() - t0:.2f}s", flush=True)

    t1 = time.time()
    print(f"[2/4] Exact fmpz_poly 3D enumeration up to N_POLY = {N_POLY}...", flush=True)
    c_poly, r3 = enumerate_3d_poly(N_POLY)
    print(f"      done in {time.time() - t1:.2f}s", flush=True)

    for kind in ("nacl", "col", "tri3", "cscl", "zns", "diamond"):
        for n in range(1, N_LITERAL + 1):
            assert c_direct[kind][n] == c_poly[kind][n], f"Mismatch for {kind} at n={n}"
    print(f"      Internal cross-check (literal 3D loop == fmpz_poly on 1..{N_LITERAL}): ALL 6 EXACT", flush=True)

    first_diam_zns_diff = next(
        (n for n in range(1, N_POLY + 1) if abs(c_poly["diamond"][n]) != abs(c_poly["zns"][n])),
        None,
    )
    print(f"      |a_diamond(n)| vs |a_zns(n)| on 1..{N_POLY}: first disagreement = {first_diam_zns_diff}", flush=True)

    closed = producer_closed_abs(r3, N_POLY)
    formula_checks = {}
    for kind in ("nacl", "col", "tri3", "cscl", "zns"):
        first_diff = None
        for n in range(1, N_POLY + 1):
            if abs(c_poly[kind][n]) != closed[kind][n]:
                first_diff = {
                    "n": n,
                    "enumerated_abs": str(abs(c_poly[kind][n])),
                    "producer_formula": str(closed[kind][n]),
                }
                break
        formula_checks[kind] = {
            "range_checked": [1, N_POLY],
            "first_disagreement": first_diff,
        }
        print(f"      Formula check {kind:5s} on 1..{N_POLY}: first_disagreement = {first_diff}", flush=True)

    t2 = time.time()
    print(f"[3/4] Computing certified 256-bit Arb partial sums and block sums...", flush=True)
    spf = build_spf(N_POLY)
    abs_poly = {k: [abs(v) for v in c_poly[k]] for k in ("nacl", "col", "tri3", "cscl", "zns")}
    abscissas = [
        ("nacl", 1, "2.289", "> 1"),
        ("nacl", 1, "2.290", "< 1"),
        ("col", 1, "2.530", "> 1"),
        ("col", 1, "2.531", "< 1"),
        ("tri3", 1, "1.945", "> 1"),
        ("tri3", 1, "1.955", "< 1"),
        ("cscl", 3, "2.361", "> 1"),
        ("cscl", 3, "2.362", "< 1"),
        ("zns", 3, "2.195", "> 1"),
        ("zns", 3, "2.196", "< 1"),
    ]
    pw_cache: dict[str, list[arb]] = {}
    s_results = []
    block_tests: dict[str, dict] = {k: {} for k in ("nacl", "col", "tri3", "cscl", "zns")}

    for kind, n1, sig, claim in abscissas:
        if sig not in pw_cache:
            pw_cache[sig] = arb_pow_table(N_POLY, spf, sig)
        p_20164, p_160000, b_71_142, b_142_400 = partial_and_blocks_arb(
            abs_poly[kind], n1, 71 * 71, N_PROD, N_POLY, pw_cache[sig]
        )
        gt1_20164 = bool(p_20164 > arb(1))
        gt1_160000 = bool(p_160000 > arb(1))
        gap_20164 = arb(1) - p_20164
        gap_160000 = arb(1) - p_160000
        row = {
            "quantity": f"S_{kind}({sig})",
            "claim": claim,
            "partial_N20164_str": p_20164.str(12),
            "partial_N20164_lo_hi": [float(p_20164.lower()), float(p_20164.upper())],
            "certified_gt_1_by_partial_N20164": gt1_20164,
            "one_minus_partial_N20164_str": gap_20164.str(8),
            "partial_N160000_str": p_160000.str(12),
            "partial_N160000_lo_hi": [float(p_160000.lower()), float(p_160000.upper())],
            "certified_gt_1_by_partial_N160000": gt1_160000,
            "one_minus_partial_N160000_str": gap_160000.str(8),
        }
        s_results.append(row)
        block_tests[kind][sig] = {
            "sum_71sq_to_142sq_str": b_71_142.str(12),
            "sum_71sq_to_142sq_lo_hi": [float(b_71_142.lower()), float(b_71_142.upper())],
            "sum_142sq_to_400sq_str": b_142_400.str(12),
            "sum_142sq_to_400sq_lo_hi": [float(b_142_400.lower()), float(b_142_400.upper())],
        }
        print(
            f"      S_{kind}({sig}) [claim {claim}]: "
            f"partial(20164)={p_20164.str(10)} (>1: {gt1_20164}) | "
            f"partial(160000)={p_160000.str(10)} (>1: {gt1_160000}) | "
            f"1 - partial(160000) = {gap_160000.str(7)}",
            flush=True,
        )

    # Also compute block sums at the producer's consistency abscissas (2.29, 2.53, 1.95, 2.36, 2.2)
    for kind, n1, sig in (
        ("nacl", 1, "2.29"),
        ("col", 1, "2.53"),
        ("tri3", 1, "1.95"),
        ("cscl", 3, "2.36"),
        ("zns", 3, "2.2"),
    ):
        if sig not in pw_cache:
            pw_cache[sig] = arb_pow_table(N_POLY, spf, sig)
        _, _, b_71_142, b_142_400 = partial_and_blocks_arb(
            abs_poly[kind], n1, 71 * 71, N_PROD, N_POLY, pw_cache[sig]
        )
        block_tests[kind][sig] = {
            "sum_71sq_to_142sq_str": b_71_142.str(12),
            "sum_71sq_to_142sq_lo_hi": [float(b_71_142.lower()), float(b_71_142.upper())],
            "sum_142sq_to_400sq_str": b_142_400.str(12),
            "sum_142sq_to_400sq_lo_hi": [float(b_142_400.lower()), float(b_142_400.upper())],
        }
    print(f"      Arb partial sums done in {time.time() - t2:.2f}s", flush=True)

    t3 = time.time()
    print(f"[4/4] Computing Leech counts up to M = {M_LEECH} and partial sums of D...", flush=True)
    nv = leech_counts_independent(M_LEECH)
    d_results = []
    for sig, claim in (("13.411", "> 1"), ("13.412", "< 1")):
        d_4000 = partial_D_leech_arb(nv, 4000, sig)
        d_10000 = partial_D_leech_arb(nv, M_LEECH, sig)
        gap_4000 = arb(1) - d_4000
        gap_10000 = arb(1) - d_10000
        qf = Fraction(sig)
        s = arb(fmpq(qf.numerator, qf.denominator))
        c_tail = (arb(65520) / arb(691)) * (arb(11).zeta() + arb(2) / (arb(M_LEECH) ** 5))
        tail_up_10000 = c_tail * (arb(2) ** s) * (arb(M_LEECH) ** (arb(12) - s)) / ((s - arb(12)) * arb(196560))
        upper_with_tail = d_10000 + tail_up_10000
        row = {
            "quantity": f"D_Leech({sig})",
            "claim": claim,
            "partial_M4000_str": d_4000.str(12),
            "partial_M4000_lo_hi": [float(d_4000.lower()), float(d_4000.upper())],
            "certified_gt_1_by_partial_M4000": bool(d_4000 > arb(1)),
            "one_minus_partial_M4000_str": gap_4000.str(8),
            "partial_M10000_str": d_10000.str(12),
            "partial_M10000_lo_hi": [float(d_10000.lower()), float(d_10000.upper())],
            "certified_gt_1_by_partial_M10000": bool(d_10000 > arb(1)),
            "one_minus_partial_M10000_str": gap_10000.str(8),
            "upper_bound_with_Arb_Deligne_tail_M10000_str": upper_with_tail.str(12),
            "certified_lt_1_with_Arb_Deligne_tail_M10000": bool(upper_with_tail < arb(1)),
        }
        d_results.append(row)
        print(
            f"      D_Leech({sig}) [claim {claim}]: "
            f"partial(4000)={d_4000.str(10)} (>1: {bool(d_4000 > arb(1))}) | "
            f"partial(10000)={d_10000.str(10)} | "
            f"1 - partial(10000) = {gap_10000.str(7)} | "
            f"partial+tail_up(10000) = {upper_with_tail.str(10)}",
            flush=True,
        )
    print(f"      Leech done in {time.time() - t3:.2f}s", flush=True)

    out_path = Path(__file__).resolve().parent / "step3_results.json"
    summary = {
        "prec_bits": 256,
        "N_literal_3d_coef_py": N_LITERAL,
        "N_producer": N_PROD,
        "N_poly_3d": N_POLY,
        "M_leech": M_LEECH,
        "internal_direct_eq_poly_on_1_to_3600": True,
        "diamond_abs_eq_zns_abs_first_disagreement_1_to_160000": first_diam_zns_diff,
        "formula_checks": formula_checks,
        "S_partial_sums": s_results,
        "D_leech_partial_sums": d_results,
        "block_sums_for_step4": block_tests,
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {out_path} in {summary['elapsed_seconds']}s", flush=True)


if __name__ == "__main__":
    main()
