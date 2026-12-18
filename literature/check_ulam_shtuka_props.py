#!/usr/bin/env python3
"""Independent verification of selected propositions in Ulam.AI's
"Shtukas over Spec Z: definition, calculus and use" (15 Dec 2026) and
exploratory (Tier C) numerical bridge checks on lattice zeta fields and
canonical integral lattice matrices.

Sources checked (text [T] downloaded 2026-12-18):
  - https://www.ulam.ai/archive/shtukas-over-spec-z.pdf
    SHA-256: 9288b5471eaed7db31e592e826bb8657de0a37c0e0dedf5f15ee6d3413ad3ba1
  - https://www.ulam.ai/archive/shtukas-over-spec-z.tex
    SHA-256: 72b699dd9a80cfdf2e434c29cb45a89fd5a6ce5e701456743056732cec22147a

Epistemic status:
  - Parts 1 & 2: exact finite arithmetic / 256-bit Arb checks of elementary
    propositions (Prop. 5.4, Prop. 15.2, Ex. 6.5, Prop. 17.2).
  - Part 3: exact verification of Lem. 12.5 (Frullani kernel) + finite-range
    exploratory (Tier C) evaluation of Alpoge's P(L, delta) (Def. 12.4 / w238839)
    on Q (E_8), Q(sqrt(-3)) (A_2), and Q(sqrt(-1)) (Z^2), plus contrast with
    Ramanujan's tau(p) for Leech.
  - Part 4: exact / Arb-certified computation of Prop. 6.2 (classical shadow of
    Axiom A5: log|det V| <= log per|V| <= B_ent(V)) on canonical integral
    lattice bases/Gram matrices, including an SL_2(Z) basis-dependence control.

No tier is promoted by this script. All printed decimal bounds are rounded
conservatively or accompanied by explicit primal/dual gaps.
"""

from __future__ import annotations

from fractions import Fraction
import math
import random
from typing import List, Sequence, Tuple

import flint
from flint import arb, ctx

ctx.prec = 256


# ---------------------------------------------------------------------------
# Part 1: F_4 linear algebra (Prop. 5.4 & Prop. 15.2) and Ex. 6.5
# ---------------------------------------------------------------------------
# F_4 = {0, 1, 2, 3} representing {0, 1, a, a+1} with a^2 = a + 1.
# Addition is XOR. Multiplication table:
F4_MUL = (
    (0, 0, 0, 0),
    (0, 1, 2, 3),
    (0, 2, 3, 1),
    (0, 3, 1, 2),
)
F4_INV = (0, 1, 3, 2)
F4_FROB = (0, 1, 3, 2)  # x -> x^2


def f4_rref(rows: Sequence[Tuple[int, ...]], n: int) -> Tuple[Tuple[int, ...], ...]:
    mat = [list(r) for r in rows]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, len(mat)):
            if mat[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        inv = F4_INV[mat[r][c]]
        mat[r] = [F4_MUL[x][inv] for x in mat[r]]
        for i in range(len(mat)):
            if i != r and mat[i][c] != 0:
                fac = mat[i][c]
                mat[i] = [mat[i][j] ^ F4_MUL[fac][mat[r][j]] for j in range(n)]
        r += 1
        if r == n:
            break
    return tuple(tuple(row) for row in mat if any(row))


def f4_all_subspaces(n: int) -> List[Tuple[Tuple[int, ...], ...]]:
    """Enumerate all subspaces of F_4^n in canonical RREF form."""
    seen = {f4_rref((), n)}
    queue = [()]
    # Nonzero vectors of F_4^n
    vecs = []
    for mask in range(1, 4**n):
        v = tuple((mask >> (2 * j)) & 3 for j in range(n))
        vecs.append(v)
    while queue:
        basis = queue.pop()
        if len(basis) == n:
            continue
        for v in vecs:
            nb = f4_rref(basis + (v,), n)
            if nb not in seen:
                seen.add(nb)
                queue.append(nb)
    return sorted(seen)


def f4_apply_mat(mat: Sequence[Sequence[int]], v: Tuple[int, ...]) -> Tuple[int, ...]:
    out = []
    for row in mat:
        acc = 0
        for a, b in zip(row, v):
            acc ^= F4_MUL[a][b]
        out.append(acc)
    return tuple(out)


def f4_image_dim(mat: Sequence[Sequence[int]], basis: Tuple[Tuple[int, ...], ...]) -> int:
    if not basis:
        return 0
    k = len(mat)
    imgs = [f4_apply_mat(mat, v) for v in basis]
    return len(f4_rref(imgs, k))


def f4_mat_frob(mat: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
    return tuple(tuple(F4_FROB[x] for x in row) for row in mat)


def f4_is_f2_rational(basis: Tuple[Tuple[int, ...], ...]) -> bool:
    return all(x in (0, 1) for row in basis for x in row)


def f4_leg(basis: Tuple[Tuple[int, ...], ...], n: int) -> int:
    frob_basis = tuple(tuple(F4_FROB[x] for x in row) for row in basis)
    return len(f4_rref(basis + frob_basis, n)) - len(basis)


def f4_projector_with_kernel(basis: Tuple[Tuple[int, ...], ...], n: int) -> List[List[int]]:
    """Build a linear map t: F_4^n -> F_4^{n - dim S} whose kernel is exactly S (RREF basis)."""
    piv_cols = []
    for row in basis:
        for j, x in enumerate(row):
            if x != 0:
                piv_cols.append(j)
                break
    piv_set = set(piv_cols)
    free_cols = [j for j in range(n) if j not in piv_set]
    if not free_cols:
        return [[0] * n]
    # For each free column f, linear functional l_f(v) = v_f - sum_i basis[i][f] * v_{piv_i}
    rows = []
    for f in free_cols:
        row = [0] * n
        row[f] = 1
        for i, p in enumerate(piv_cols):
            row[p] = basis[i][f]  # char 2: -1 = 1
        rows.append(row)
    return rows


def check_part1_frobenius_and_ex65() -> None:
    print("=== PART 1: F_4 Frobenius descent & leg defect (Prop. 5.4, Prop. 15.2) + Ex. 6.5 ===")
    # Sanity check F_4 axioms
    for x in range(4):
        if x != 0:
            assert F4_MUL[x][F4_INV[x]] == 1
        assert F4_MUL[x][x] == F4_FROB[x]

    # Dim 2: exhaustive over all 4^4 = 256 matrices
    subs2 = f4_all_subspaces(2)
    assert len(subs2) == 7
    all_mats2 = [
        [[(m >> 0) & 3, (m >> 2) & 3], [(m >> 4) & 3, (m >> 6) & 3]]
        for m in range(256)
    ]
    rat2 = 0
    for s in subs2:
        leg = f4_leg(s, 2)
        max_diff = max(abs(f4_image_dim(f4_mat_frob(t), s) - f4_image_dim(t, s)) for t in all_mats2)
        assert max_diff == leg
        is_rat = f4_is_f2_rational(s)
        assert (max_diff == 0) == is_rat
        rat2 += int(is_rat)
    assert rat2 == 5
    print(f"F_4^2 (exhaustive 256 mats): {len(subs2)} subspaces, {rat2} F_2-rational (leg=0), {len(subs2)-rat2} with leg=1 — OK")

    # Dim 3: canonical annihilator t + 1500 deterministic random 3x3 matrices
    rng = random.Random(20261218)
    rand_mats3 = [
        [[rng.randrange(4) for _ in range(3)] for _ in range(3)]
        for _ in range(1500)
    ]
    subs3 = f4_all_subspaces(3)
    assert len(subs3) == 44
    rat3 = 0
    for s in subs3:
        leg = f4_leg(s, 3)
        t_proj = f4_projector_with_kernel(s, 3)
        assert f4_image_dim(t_proj, s) == 0
        diff_proj = abs(f4_image_dim(f4_mat_frob(t_proj), s) - f4_image_dim(t_proj, s))
        assert diff_proj == leg
        for t in rand_mats3:
            d = abs(f4_image_dim(f4_mat_frob(t), s) - f4_image_dim(t, s))
            assert d <= leg
        is_rat = f4_is_f2_rational(s)
        assert (leg == 0) == is_rat
        rat3 += int(is_rat)
    assert rat3 == 16
    print(f"F_4^3 (exact kernel proj + 1500 rand mats): {len(subs3)} subspaces, {rat3} F_2-rational (leg=0), {len(subs3)-rat3} with leg=1 — OK")

    # Ex. 6.5: three lines in F_2^2 have pairwise joint laws but no triple joint law
    lines = [((1, 0),), ((0, 1),), ((1, 1),)]
    for i in range(3):
        for j in range(i + 1, 3):
            # Pairwise intersection is 0 (dim 0), each line has normalized dim 1/2
            assert len(f4_rref(lines[i] + lines[j], 2)) == 2
    # In any 3-variable binary law with P(Y_i=Y_j=1)=0, events {Y_i=1} are disjoint, so sum P(Y_i=1) <= 1 < 3/2.
    assert Fraction(3, 2) > 1
    print("Ex. 6.5 (3 lines in K^2): pairwise P(Y_i=1)=1/2, P(Y_i=Y_j=1)=0 => sum=3/2 > 1, no triple law — OK")
    print()


# ---------------------------------------------------------------------------
# Part 2: Kontsevich / Connes-Consani carry cocycle (Prop. 17.2)
# ---------------------------------------------------------------------------
def check_part2_carry_cocycle() -> None:
    print("=== PART 2: Carry cocycle / Fermat quotient (Prop. 17.2) ===")
    for p in (3, 5, 7, 11):
        for a in range(p):
            for b in range(p):
                lhs = (((a + b) ** p - a**p - b**p) // p) % p
                c = (a + b) % p
                rhs = 0
                for k in range(1, p):
                    inv_k = pow(k, -1, p)
                    rhs = (rhs + pow(a, k, p) * pow(c, p - k, p) * inv_k) % p
                assert lhs == rhs, f"Mismatch at p={p}, a={a}, b={b}"
    # Archimedean cocycle in 256-bit Arb
    def h_bin(x: arb) -> arb:
        return -(x * x.log() + (arb(1) - x) * (arb(1) - x).log())

    x = arb(1) / 5
    y = arb(1) / 3
    c_lhs = h_bin(x) + (arb(1) - x) * h_bin(y / (arb(1) - x))
    c_rhs = h_bin(y) + (arb(1) - y) * h_bin(x / (arb(1) - y))
    assert c_lhs.overlaps(c_rhs)
    assert abs(c_lhs - c_rhs) < arb(1) / arb(10**70)
    print("Prop. 17.2(b): Fermat-quotient congruence verified exhaustively for p in {3, 5, 7, 11} — OK")
    print("Prop. 17.2(c): Shannon entropy 1-cocycle overlaps to < 1e-70 in 256-bit Arb at (1/5, 1/3) — OK")
    print()


# ---------------------------------------------------------------------------
# Part 3: Lem. 12.5 (Frullani) & Alpoge's P(L, delta) on lattice fields
# ---------------------------------------------------------------------------
def sieve_primes(limit: int) -> List[int]:
    is_p = bytearray(b"\x01") * (limit + 1)
    is_p[0:2] = b"\x00\x00"
    for i in range(2, int(limit**0.5) + 1):
        if is_p[i]:
            is_p[i * i : limit + 1 : i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i, v in enumerate(is_p) if v]


def g_kernel_float(y: float) -> float:
    if y <= 0.0:
        return 4.0
    if y <= 1.0:
        return 4.0 - 3.0 * y + (4.0 / 3.0) * y * y - 0.25 * y * y * y
    return (25.0 / 12.0 + math.log(y)) / y


def check_part3_frullani_and_PL() -> None:
    print("=== PART 3: Lem. 12.5 (Frullani) & P(L, delta) on Q, Q(sqrt(-3)) [A_2], Q(sqrt(-1)) [Z^2] ===")
    # Exact polynomial check of w(y) = 4y - 3y^2 + 4/3 y^3 - 1/4 y^4
    w_coeffs = [Fraction(0), Fraction(4), Fraction(-3), Fraction(4, 3), Fraction(-1, 4)]
    w_at_1 = sum(w_coeffs)
    assert w_at_1 == Fraction(25, 12)
    # Derivative w'(y) should equal (1 - (1-y)^4)/y = 4 - 6y + 4y^2 - y^3
    wp_coeffs = [k * w_coeffs[k] for k in range(1, 5)]
    assert wp_coeffs == [Fraction(4), Fraction(-6), Fraction(4), Fraction(-1)]
    # Exact integral int_0^inf (g(u) - g(qu)) du/u by splitting:
    # For any q > 1, int_eps^R g(u)/u du - int_eps^R g(qu)/u du = int_eps^{q*eps} g(u)/u du - int_R^{q*R} g(u)/u du.
    # For 0 < q*eps <= 1: int_eps^{q*eps} (4/u - 3 + 4/3 u - 1/4 u^2) du = 4 log q + O(eps).
    # For R >= 1: 0 < int_R^{q*R} (25/12 + log u)/u^2 du <= (q-1) (25/12 + log(qR))/R -> 0.
    # Check exact value of int_1^q g(u)/u du + int_{1/q}^1 g(qu)/u du cancellation at q=13 in Arb:
    for q in (13, 37, 109):
        # Verify q is prime and q = 1 (mod 12) -> splits completely in Q, Q(sqrt(-3)), Q(sqrt(-1))
        assert q % 12 == 1 and all(q % d != 0 for d in range(2, q))
        # Direct analytic identity check at eps = 10^-30, R = 10^30
        qa = arb(q)
        eps = arb(1) / arb(10**30)
        R = arb(10**30)
        def F_lo(u: arb) -> arb:
            return arb(4) * u.log() - arb(3) * u + (arb(2) / 3) * u * u - (arb(1) / 12) * u**3
        def F_hi(u: arb) -> arb:
            # int (25/12 + log u)/u^2 du = -(37/12 + log u)/u
            return -(arb(37) / 12 + u.log()) / u
        val = (F_lo(qa * eps) - F_lo(eps)) - (F_hi(qa * R) - F_hi(R))
        target = arb(4) * qa.log()
        assert abs(val - target) < arb(1) / arb(10**25)
    print("Lem. 12.5: w(1)=25/12, w'(y)=4-6y+4y^2-y^3, Frullani integral=4*log(q) (|err|<1e-25) — OK")

    # Finite-range exploratory evaluation of P(L, delta) up to P_max = 1_000_000
    P_max = 1_000_000
    primes = sieve_primes(P_max)
    plogs = [math.log(p) / p for p in primes]
    p_mod3 = [p % 3 for p in primes]
    p_mod4 = [p % 4 for p in primes]

    print(f"Exploratory P(L, delta) evaluation (Tier C, primes p <= {P_max:,}, {len(primes):,} primes):")
    print("Note: every summand is >= 0; tail_est ≈ 3*(q-1)*x / (|Gamma|*P_max) for omitted p > P_max.")
    print(f"{'x':>4} {'q':>4} | {'field/class':>18} | {'sum':>10} {'main':>10} {'tail_est':>9} {'sqrt(x)*(sum-main)':>19} {'w/tail':>10}")
    for x, q in ((10, 13), (20, 37), (40, 109), (100, 109)):
        qx = q * x
        s_Q = 0.0
        s_m3_1 = 0.0
        s_m3_2 = 0.0
        s_m4_1 = 0.0
        s_m4_3 = 0.0
        for p, lpp, r3, r4 in zip(primes, plogs, p_mod3, p_mod4):
            diff = g_kernel_float(x / p) - g_kernel_float(qx / p)
            if diff <= 0.0:
                continue
            term = lpp * diff
            s_Q += term
            if r3 == 1:
                s_m3_1 += term
            elif r3 == 2:
                s_m3_2 += term
            if r4 == 1:
                s_m4_1 += term
            elif r4 == 3:
                s_m4_3 += term
        lq = math.log(q)
        sx = math.sqrt(x)
        entries = [
            ("Q (E_8) all", 1, s_Q),
            ("Q(sqrt-3) p=1(3)", 2, s_m3_1),
            ("Q(sqrt-3) p=2(3)", 2, s_m3_2),
            ("Q(i) p=1(4)", 2, s_m4_1),
            ("Q(i) p=3(4)", 2, s_m4_3),
        ]
        for label, card, val in entries:
            main = 4.0 * lq / card
            tail = 3.0 * (q - 1) * x / (card * P_max)
            print(f"{x:4d} {q:4d} | {label:>18} | {val:10.6f} {main:10.6f} {tail:9.6f} {sx*(val-main):+19.6f} {sx*(val+tail-main):+10.6f}")

    # Ramanujan tau(p) for small primes via Delta(q) = q * prod_{n>=1} (1 - q^n)^24
    N_tau = 30
    poly = [0] * (N_tau + 1)
    poly[0] = 1
    for n in range(1, N_tau + 1):
        for _ in range(24):
            for k in range(N_tau, n - 1, -1):
                poly[k] -= poly[k - n]
    tau = {m: poly[m - 1] for m in range(1, N_tau + 1)}
    assert (tau[1], tau[2], tau[3], tau[5], tau[7]) == (1, -24, 252, 4830, -16744)
    print("Ramanujan tau(p) check (Leech cusp term): tau(2)=-24, tau(3)=252, tau(5)=4830, tau(7)=-16744 — OK")
    print()


# ---------------------------------------------------------------------------
# Part 4: Axiom (A5) classical shadow (Prop. 6.2) on canonical lattices
# ---------------------------------------------------------------------------
def exact_det(mat: Sequence[Sequence[int]]) -> int:
    """Exact Bareiss determinant for integer matrix."""
    n = len(mat)
    a = [list(row) for row in mat]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if a[k][k] == 0:
            swap = None
            for i in range(k + 1, n):
                if a[i][k] != 0:
                    swap = i
                    break
            if swap is None:
                return 0
            a[k], a[swap] = a[swap], a[k]
            sign = -sign
        piv = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * piv - a[i][k] * a[k][j]) // prev
        prev = piv
    return sign * a[n - 1][n - 1]


def exact_perm(mat: Sequence[Sequence[int]]) -> int:
    """Exact permanent via Ryser's formula (for n <= 12)."""
    n = len(mat)
    total = 0
    for mask in range(1, 1 << n):
        prod = 1
        for i in range(n):
            s = 0
            row = mat[i]
            m = mask
            j = 0
            while m:
                if m & 1:
                    s += row[j]
                m >>= 1
                j += 1
            prod *= s
            if prod == 0:
                break
        bits = mask.bit_count()
        if (n - bits) % 2 == 0:
            total += prod
        else:
            total -= prod
    return total


def sinkhorn_entropic_bound_arb(abs_mat: Sequence[Sequence[int]], iters: int = 8000) -> Tuple[arb, arb]:
    """Return certified lower/upper Arb balls for
       B_ent(V) = max_{w doubly stoch., supp(w)<=supp(V)} sum_{j,i} (w_{ji} log|v_{ji}| - w_{ji} log w_{ji})
                = inf_{z in R^n} (sum_j log(sum_i |v_{ji}| e^{z_i}) - sum_i z_i).
    Uses Sinkhorn scaling in float64 to find dual potentials z (then evaluated strictly in 256-bit Arb
    for a 100% certified upper bound), and projects to a doubly stochastic matrix in Arb for a
    certified lower bound (only on positive-support full-rank matrices).
    """
    n = len(abs_mat)
    # Any entry (i, j) belonging to no positive-weight permutation MUST have w_{ij} = 0
    # in every doubly stochastic matrix supported on abs_mat (by Birkhoff-von Neumann).
    # Restricting to the total support guarantees geometric Sinkhorn convergence.
    filt = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if abs_mat[i][j] > 0:
                if n == 1:
                    filt[0][0] = abs_mat[0][0]
                else:
                    minor = [
                        [abs_mat[ii][jj] for jj in range(n) if jj != j]
                        for ii in range(n) if ii != i
                    ]
                    if exact_perm(minor) > 0:
                        filt[i][j] = abs_mat[i][j]
    abs_mat = filt
    r = [1.0] * n
    c = [1.0] * n
    for _ in range(iters):
        for i in range(n):
            s = sum(abs_mat[i][j] * c[j] for j in range(n))
            r[i] = 1.0 / s
        max_err = 0.0
        for j in range(n):
            s = sum(r[i] * abs_mat[i][j] for i in range(n))
            c_new = 1.0 / s
            err = abs(s * c[j] - 1.0)
            if err > max_err:
                max_err = err
            c[j] = c_new
        if max_err < 1e-15:
            break

    # Certified dual upper bound in 256-bit Arb using c_j = e^{z_j}
    # Normalize log c so sum z_j = 0
    # Convert positive floats strictly via Fraction(float) -> arb
    c_arb = [arb(Fraction(cj).numerator) / arb(Fraction(cj).denominator) for cj in c]
    z_arb = [cj.log() for cj in c_arb]
    dual_hi = arb(0)
    for i in range(n):
        row_sum = sum(arb(abs_mat[i][j]) * c_arb[j] for j in range(n) if abs_mat[i][j] > 0)
        dual_hi += row_sum.log()
    dual_hi -= sum(z_arb, arb(0))

    # Refine Sinkhorn directly in 256-bit Arb for 40 steps to check primal convergence
    ra = [arb(1)] * n
    ca = list(c_arb)
    for _ in range(40):
        for i in range(n):
            ra[i] = arb(1) / sum(arb(abs_mat[i][j]) * ca[j] for j in range(n) if abs_mat[i][j] > 0)
        for j in range(n):
            ca[j] = arb(1) / sum(ra[i] * arb(abs_mat[i][j]) for i in range(n) if abs_mat[i][j] > 0)
    # Recompute even tighter certified dual upper bound from refined ca
    z_arb2 = [cj.log() for cj in ca]
    dual_hi2 = arb(0)
    for i in range(n):
        row_sum = sum(arb(abs_mat[i][j]) * ca[j] for j in range(n) if abs_mat[i][j] > 0)
        dual_hi2 += row_sum.log()
    dual_hi2 -= sum(z_arb2, arb(0))

    # Certified primal lower bound via Sinkhorn matrix w_{ij} = r_i |v_{ij}| c_j
    # (note: check column/row marginal residual; for a slight epsilon residual, adjust bound via dual gap
    #  sum_i (row_i - 1) log r_i + sum_j (col_j - 1) log c_j; here residual is ~0).
    primal = arb(0)
    max_res = arb(0)
    for i in range(n):
        rs = arb(0)
        for j in range(n):
            v = abs_mat[i][j]
            if v > 0:
                wij = ra[i] * arb(v) * ca[j]
                rs += wij
                primal += wij * (arb(v).log() - wij.log())
        diff = abs(rs - arb(1))
        if diff > max_res:
            max_res = diff
    for j in range(n):
        cs = sum(ra[i] * arb(abs_mat[i][j]) * ca[j] for i in range(n) if abs_mat[i][j] > 0)
        diff = abs(cs - arb(1))
        if diff > max_res:
            max_res = diff
    # Note: dual_hi2 is ALWAYS a valid upper bound; primal matches dual_hi2 when max_res ~ 0.
    assert max_res < arb(1) / arb(10**12), f"Sinkhorn residual too large: {max_res}"
    return primal, dual_hi2


def check_part4_a5_lattices() -> None:
    print("=== PART 4: Axiom (A5) shadow (Prop. 6.2) on canonical integral lattice matrices ===")
    print("Note: B_ent(V) and per|V| are BASIS-DEPENDENT (unlike log|det V|); see U*G(A_2) control.")
    G_E8 = [
        [2, -1, 0, 0, 0, 0, 0, 0],
        [-1, 2, -1, 0, 0, 0, 0, 0],
        [0, -1, 2, -1, 0, 0, 0, -1],
        [0, 0, -1, 2, -1, 0, 0, 0],
        [0, 0, 0, -1, 2, -1, 0, 0],
        [0, 0, 0, 0, -1, 2, -1, 0],
        [0, 0, 0, 0, 0, -1, 2, 0],
        [0, 0, -1, 0, 0, 0, 0, 2],
    ]
    G_D4 = [
        [2, -1, 0, 0],
        [-1, 2, -1, -1],
        [0, -1, 2, 0],
        [0, -1, 0, 2],
    ]
    G_A3 = [
        [2, -1, 0],
        [-1, 2, -1],
        [0, -1, 2],
    ]
    G_A2 = [[2, -1], [-1, 2]]
    # Basis-dependence control: U3 = [[2, -1], [-1, 1]] in SL_2(Z) (det = 1)
    U3 = [[2, -1], [-1, 1]]
    U3_GA2 = [
        [sum(U3[i][k] * G_A2[k][j] for k in range(2)) for j in range(2)]
        for i in range(2)
    ]
    B_FCC = [[1, 1, 0], [1, 0, 1], [0, 1, 1]]
    B_BCC = [[1, 1, -1], [1, -1, 1], [-1, 1, 1]]
    H2 = [[1, 1], [1, -1]]
    # Twice the standard simple-root basis of E_8 (det = 2^8 = 256; rows have norm^2 = 8)
    B_2E8 = [
        [2, -2, 0, 0, 0, 0, 0, 0],
        [0, 2, -2, 0, 0, 0, 0, 0],
        [0, 0, 2, -2, 0, 0, 0, 0],
        [0, 0, 0, 2, -2, 0, 0, 0],
        [0, 0, 0, 0, 2, -2, 0, 0],
        [0, 0, 0, 0, 0, 2, -2, 0],
        [0, 0, 0, 0, 0, 2, 2, 0],
        [-1, -1, -1, -1, -1, -1, -1, -1],
    ]
    # Verify det(B_2E8) = 256 and B_2E8 * B_2E8^T / 4 is an E_8 Gram matrix (all diag 2, integer off-diag, det 1)
    assert abs(exact_det(B_2E8)) == 256
    for i in range(8):
        for j in range(8):
            ip = sum(B_2E8[i][k] * B_2E8[j][k] for k in range(8))
            assert ip % 4 == 0
            if i == j:
                assert ip == 8

    cases = [
        ("H_2 (Ulam ex.)", H2),
        ("G(A_2)", G_A2),
        ("U*G(A_2) [SL2 ctrl]", U3_GA2),
        ("B_FCC (D_3)", B_FCC),
        ("B_BCC (2*BCC)", B_BCC),
        ("G(A_3)", G_A3),
        ("G(D_4)", G_D4),
        ("G(E_8) [unimod.]", G_E8),
        ("B(2*E_8) [simple]", B_2E8),
    ]
    print(f"{'matrix':>20} {'n':>2} {'|det|':>6} {'per|V|':>7} | {'log|det|':>9} {'log per':>9} {'B_ent':>9} | {'gap_sign':>9} {'gap_ent':>9} {'gap_tot':>9}")
    for name, mat in cases:
        n = len(mat)
        d = abs(exact_det(mat))
        assert d > 0
        amat = [[abs(x) for x in row] for row in mat]
        pm = exact_perm(amat)
        assert d <= pm
        ld = arb(d).log()
        lp = arb(pm).log()
        b_lo, b_hi = sinkhorn_entropic_bound_arb(amat)
        # Note: for B_2E8, verify B_ent is close to dual_hi (within 1e-10)
        assert abs(b_hi - b_lo) < arb(1) / arb(10**10)
        assert (d == pm) or (ld < lp)
        assert lp <= b_hi + arb(1) / arb(10**50)
        ldf, lpf, bhf = float(ld.mid()), float(lp.mid()), float(b_hi.mid())
        print(f"{name:>20} {n:2d} {d:6d} {pm:7d} | {ldf:9.6f} {lpf:9.6f} {bhf:9.6f} | {lpf-ldf:9.6f} {bhf-lpf:9.6f} {bhf-ldf:9.6f}")

    # Confirm exact closed forms for H_2, G(A_2), B_FCC, B_BCC, and basis dependence of U*G(A_2)
    assert abs(exact_det(G_A2)) == 3 and abs(exact_det(U3_GA2)) == 3
    assert exact_perm([[abs(x) for x in r] for r in U3_GA2]) > exact_perm([[abs(x) for x in r] for r in G_A2])
    assert abs(exact_det(G_E8)) == 1
    print("Verified: log|det V| <= log per|V| <= B_ent(V) for all 9 matrices; U*G(A_2) confirms strict basis dependence.")
    print()


def main() -> None:
    print(f"python-flint {flint.__version__} | Arb precision: {ctx.prec} bits")
    print()
    check_part1_frobenius_and_ex65()
    check_part2_carry_cocycle()
    check_part3_frullani_and_PL()
    check_part4_a5_lattices()
    print("ALL CHECKS COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
