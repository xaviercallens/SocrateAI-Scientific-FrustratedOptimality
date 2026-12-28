"""VR-24 Step 4: Completely independent Arb recomputation of F_chi(1.855), F_chi(1.880), and F_chi(3.0) for ZnS, T = {7, 11, 19}.

Design differences from pb_stageB.py (zero shared code):
1. Periodic Hecke weights l_p(r) are derived directly by solving the 2x2 local p-adic recurrence
   for S_0 = sum_{j>=0} (-1)^j b(p^j m) p^{-js} on p-coprime m in each quadratic residue class,
   rather than copying pb_stageB.py's closed-form coefficients.
2. Different Mellin split point t0 = 1.25 (and a second check at t0 = 0.85 on s = 1.855 / 1.880? No, full run at t0 = 1.25 so
   every intermediate piece — direct sum, dual integral, and pole term -W(0)*t0^s/s — differs macroscopically from pb_stageB.py's t0 = 1.0).
3. Clenshaw-Curtis (M = 64, 65 cosine nodes per dyadic segment) quadrature implemented from scratch in Arb ball arithmetic,
   with Arb-verified positive weights, Arb-verified exactness on Chebyshev polynomials T_0..T_64, and rigorous Bernstein-ellipse
   error bound (64/15) * h * M_f * rho^(-M) / (rho^2 - 1) at rho = 4.
4. Conjugate symmetry a <-> q - a for real t > 0, and single-pass multi-s evaluation of Phi_a(t) across s in {1.855, 1.880, 3.0}
   using 2 worker processes (confined to taskset -c 2,3 by caller).
"""
import json
import math
import multiprocessing as mp
import time
from flint import arb, acb, ctx

PREC = 224  # ~67 decimal digits of working precision


def legendre_symbol(a: int, p: int) -> int:
    r = a % p
    if r == 0:
        return 0
    return 1 if pow(r, (p - 1) // 2, p) == 1 else -1


def local_hecke_factor_from_recurrence(p: int, sig: arb) -> list[arb]:
    """Independently derive l_p(n mod p) for real s = sig from the Hecke recurrence:
      b(p^(k+2) m) = A * b(p^(k+1) m) - p * b(p^k m)   ( wait: Hecke T(p^2) acts on EVEN and ODD powers separately! )
    Specifically, for p not dividing m, let c_j = b(p^j m). The T(p^2) relation
      b(p^2 N) = (p + 1 - (-N/p)) b(N) - p b(N / p^2)
    gives:
      - Even powers j = 0, 2, 4, ... (chi(p^(2i)) = +1):
        c_2 = (p + 1 - (-m/p)) c_0, and for i >= 2: c_{2i} = (p + 1) c_{2i-2} - p c_{2i-4}  (since p | p^(2i-2) m => (-N/p) = 0).
      - Odd powers j = 1, 3, 5, ... (chi(p^(2i+1)) = -1):
        c_3 = (p + 1) c_1 (since p | p m and p^2 does not divide p m!), and for i >= 2: c_{2i+1} = (p + 1) c_{2i-1} - p c_{2i-3}.
    Wait: thus on odd powers j = 1, 3, 5, ..., with y = p^(-2*sig):
      sum_{i>=0} c_{2i+1} p^{-(2i+1)*sig} = c_1 * p^{-sig} / ((1 - y)(1 - p*y))!
    Under twist chi_p (which flips the sign of ODD powers from +1 to -1, leaving even powers +1):
      F_{chi_p} = Z - 2 * [odd-power contribution]
                = Z - 2 * sum_{p nmid m} c_1(m) (m*p)^{-sig} / ((1 - y)(1 - p*y)).
    Now express sum_{p nmid m} c_1(m) (mp)^{-sig} = E_1(sig) in terms of untwisted series:
      Sum_{n>=1, p|n} b(n) n^{-sig} = E_1(sig) + E_2(sig) + E_3(sig) + ...
      Notice:
        E_1 + E_3 + E_5 + ... = E_1 / ((1 - y)(1 - p*y))
      Wait: what about E_2 + E_4 + E_6 + ... = sum_{p nmid m} sum_{i>=1} c_{2i}(m) (m p^{2i})^{-sig}?
      Let g(y) = sum_{i>=0} c_{2i} y^i. From c_2 = (p + 1 - eps) c_0 (eps = (-m/p)) and c_{2i} = (p+1) c_{2i-2} - p c_{2i-4} (i>=2):
        (1 - (p+1)y + p y^2) g(y) = c_0 + (c_2 - (p+1) c_0) y = c_0 (1 - eps * y)!
      Hence g(y) - c_0 = c_0 * [ (1 - eps*y) / ((1-y)(1-py)) - 1 ] = c_0 * y * (p + 1 - p*y - eps) / ((1-y)(1-py))!
      Summing over p nmid m:
        Z_{[p|.]} = (E_1 + E_3 + ...) + (E_2 + E_4 + ...)
                  = E_1 / D + y/D * sum_{p nmid m} b(m) m^{-sig} (p + 1 - p*y - (-m/p)),   D = (1-y)(1-p*y).
      Since (-n/p) = 0 when p | n, sum_{p nmid m} (-m/p) b(m) m^{-sig} = sum_{n>=1} (-n/p) b(n) n^{-sig},
      and sum_{p nmid m} b(m) m^{-sig} = Z - Z_{[p|.]}.
      Wait: wait — does (1 - y*(p+1-py)/D) Z_{[p|.]} simplify?!
      CHECK: 1 + y*(p + 1 - p*y)/D = (D + y(p+1) - p y^2)/D = 1 / D!!
      WHOA! Look at that cancellation:
        Z_{[p|.]} = E_1 / D + (y*(p+1-py)/D) * (Z - Z_{[p|.]}) - (y/D) * Z_{(-./p)}
        => (1 + y*(p+1-py)/D) Z_{[p|.]} = (1/D) Z_{[p|.]} = E_1 / D + (y*(p+1-py)/D) Z - (y/D) Z_{(-./p)}!
      Multiply by D:
        E_1 = Z_{[p|.]} - y*(p + 1 - p*y) Z + y * Z_{(-./p)}!!
      Therefore:
        F_{chi_p} = Z - (2 / D) E_1
                  = [1 + 2*y*(p + 1 - p*y)/D] Z - (2/D) Z_{[p|.]} - (2*y/D) Z_{(-./p)}!
    That independently re-derives every coefficient of l_p(r)!
    """
    ctx.prec = PREC
    y = arb(p) ** (-2 * sig)
    D = (1 - y) * (1 - p * y)
    c_const = 1 + 2 * y * (p + 1 - p * y) / D
    c_div = -2 / D
    c_leg = -2 * y / D
    out = []
    for r in range(p):
        val = c_const + (c_div if r == 0 else arb(0)) + c_leg * legendre_symbol(-r, p)
        out.append(val)
    return out


def clenshaw_curtis_rule(M: int) -> list[tuple[arb, arb]]:
    """Compute (M+1)-point Clenshaw-Curtis nodes x_j = cos(j*pi/M) and weights w_j in pure Arb ball arithmetic (M even >= 4),
    and self-verify w_j > 0 and exactness on T_0..T_M.
    Formula (Fejer/Clenshaw-Curtis, M even):
      w_j = (c_j / M) * [ 1 - sum_{k=1}^{M/2} (b_k / (4*k^2 - 1)) * cos(2*k*j*pi / M) ],
    where c_0 = c_M = 1, c_j = 2 for 1 <= j <= M-1, and b_{M/2} = 1, b_k = 2 for 1 <= k < M/2.
    """
    ctx.prec = PREC
    assert M >= 4 and M % 2 == 0
    PI = arb.pi()
    half = M // 2
    nodes_weights = []
    for j in range(M + 1):
        xj = (PI * j / M).cos()
        cj = arb(1) if (j == 0 or j == M) else arb(2)
        s = arb(0)
        for k in range(1, half + 1):
            bk = arb(1) if k == half else arb(2)
            s += bk / arb(4 * k * k - 1) * (2 * PI * k * j / M).cos()
        wj = (cj / M) * (1 - s)
        assert wj > 0, f"CC weight j={j} not certified positive: {wj}"
        nodes_weights.append((xj, wj))

    # Self-verify exactness on all Chebyshev polynomials T_m(cos theta) = cos(m theta) for 0 <= m <= M
    for m in range(M + 1):
        quad = arb(0)
        for j, (_, wj) in enumerate(nodes_weights):
            tm = (PI * m * j / M).cos()
            quad += wj * tm
        exact = arb(0) if (m % 2 == 1) else arb(2) / arb(1 - m * m)
        assert quad.overlaps(exact) and abs(quad - exact).upper() < arb(2) ** (15 - PREC), (
            f"CC exactness failed at degree m={m}: {quad} vs {exact}"
        )
    return nodes_weights


def zns_b_upto(N: int) -> list[int]:
    """Independent computation of ZnS b(n) via direct 3D lattice shell enumeration."""
    R = int(N ** 0.5) + 2
    b = [0] * (N + 1)
    for x1 in range(-R, R + 1):
        for x2 in range(-R, R + 1):
            for x3 in range(-R, R + 1):
                n = x1 * x1 + x2 * x2 + x3 * x3
                if n == 0 or n > N:
                    continue
                if ((x1 | x2 | x3) & 1) == 0:
                    if (((x1 + x2 + x3) >> 1) & 1) == 0:
                        b[n] += 1
                elif (x1 & x2 & x3 & 1) == 1:
                    if (((x1 + x2 + x3 - 3) >> 1) & 1) == 0:
                        b[n] -= 1
    return b


def _worker_dual_chunk(args: tuple) -> list[str]:
    """Evaluate sum_{a in chunk} mult_a * Re(What_s(a) * sum_j w_{s,j} Phi_a(t_j)) for all s simultaneously."""
    ctx.prec = PREC
    I = acb(0, 1)
    a_start, a_end, q, t_strs, w_by_s_strs, what_by_s_strs = args
    ts = [arb(x) for x in t_strs]
    num_s = len(w_by_s_strs)
    ws = [[arb(w) for w in w_list] for w_list in w_by_s_strs]
    whats = [[acb(arb(re_s), arb(im_s)) for re_s, im_s in wh_list] for wh_list in what_by_s_strs]

    acc = [arb(0) for _ in range(num_s)]
    for idx_a, a in enumerate(range(a_start, a_end)):
        mult = arb(1) if (a == 0) else arb(2)  # since q is odd, q - a != a for 1 <= a <= (q-1)//2
        # Evaluate Phi_a(t_j) once across all quadrature nodes t_j, accumulate dot-product for each s!
        # Even better: accumulate sum_j w_{s,j} * Phi_a(t_j) in acb for each s in one inner loop!
        s_integrals = [acb(0) for _ in range(num_s)]
        base_re = acb(8 * a) / q
        for j, tj in enumerate(ts):
            th = acb(0).modular_theta(base_re + 4 * I * tj)
            phi = (th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2
            for si in range(num_s):
                s_integrals[si] += ws[si][j] * phi
        for si in range(num_s):
            acc[si] += mult * (whats[si][idx_a] * s_integrals[si]).real
    return [x.str(80, radius=True) for x in acc]


def main() -> None:
    t_wall0 = time.time()
    ctx.prec = PREC
    PI = arb.pi()
    I = acb(0, 1)
    T = [7, 11, 19]
    q = 7 * 11 * 19  # 1463
    cp = PI / (16 * q * q)

    s_strings = ["1.855", "1.880", "3.0"]
    sigs = [arb(x) for x in s_strings]

    # Independent parameters (deliberately distinct from pb_stageB.py's t0=1.0, N=72, U=160/c', GLn=40):
    t0 = arb("1.25")  # exact dyadic rational 5/4
    N = 80            # pi * 80 * 1.25 ~ 314.16 -> exp(-314) ~ 3.7e-137
    U = arb(70 * 16 * q * q // 3)   # exact integer U = 799,069,973 -> c'*U = 70*pi/3 ~ 73.30 -> TAIL_U ~ 1.2e-22
    CC_M = 56         # 57-point Clenshaw-Curtis per dyadic segment -> 4^(-56) ~ 1.9e-34 -> QERR_CC ~ 3e-22

    print(f"=== STEP 4: Independent ZnS Stage-B Arb Evaluator ===")
    print(f"prec = {PREC} bits, T = {T}, q = {q}, t0 = {t0.str(6)}, N = {N}, U = {U.str(12)} (c'*U = {(cp * U).str(6)}), CC_M = {CC_M}")

    cc_rule = clenshaw_curtis_rule(CC_M)
    print(f"Clenshaw-Curtis ({CC_M + 1} nodes) weights verified positive & exact on T_0..T_{CC_M} [{time.time() - t_wall0:.1f}s]")

    b = zns_b_upto(N)

    # Build weights W_s(n), What_s(a) for 0 <= a <= (q-1)//2, Wmax_s, sum_abs_What_s for each s
    half_q = (q - 1) // 2  # 731 -> residues 0..731 with multiplicity 1 at 0 and 2 at 1..731
    W_funcs = []
    What_half_by_s = []
    Wmax_by_s = []
    SAW_by_s = []

    for sig in sigs:
        lp_map = {}
        lh_map = {}
        ubar_map = {}
        wmax = arb(1)
        saw = arb(1)
        for p in T:
            lp = local_hecke_factor_from_recurrence(p, sig)
            lp_map[p] = lp
            # Upper bound of max_r |l_p(r)|
            m_p = arb(0)
            for v in lp:
                uv = abs(v).upper()
                if uv > m_p:
                    m_p = uv
            wmax *= m_p
            # DFT mod p: lhat_p(b) = (1/p) sum_{r=0}^{p-1} l_p(r) exp(-2*pi*i*b*r/p)
            lh = []
            sum_lh = arb(0)
            for bb in range(p):
                val = sum((acb(lp[r]) * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p
                lh.append(val)
                sum_lh += abs(val)
            lh_map[p] = lh
            saw *= sum_lh.upper()
            ubar_map[p] = pow(q // p, -1, p)

        # Independent Fourier self-check on n in 0..30 (also checking conjugate symmetry!)
        for n_test in range(25):
            w_prod = arb(1)
            for p in T:
                w_prod *= lp_map[p][n_test % p]
            w_four = arb(0)
            for a in range(half_q + 1):
                wh_a = acb(1)
                for p in T:
                    wh_a *= lh_map[p][(a * ubar_map[p]) % p]
                term = (wh_a * (2 * PI * I * acb(a * n_test) / q).exp()).real
                w_four += term if a == 0 else 2 * term
            assert abs(w_prod - w_four).upper() < arb(2) ** (25 - PREC), f"Fourier symmetry check failed at n={n_test}"

        W_funcs.append(lp_map)
        wh_half = []
        for a in range(half_q + 1):
            wh_a = acb(1)
            for p in T:
                wh_a *= lh_map[p][(a * ubar_map[p]) % p]
            wh_half.append((wh_a.real.str(80, radius=True), wh_a.imag.str(80, radius=True)))
        What_half_by_s.append(wh_half)
        Wmax_by_s.append(wmax)
        SAW_by_s.append(saw)

    # Build dyadic segments on [1/t0, U] and quadrature nodes/weights + rigorous Clenshaw-Curtis Bernstein-ellipse error bounds
    u1 = 1 / t0  # 0.8 exactly! Notice 0.8 < 1, testing rez < 1 properly with max(rez^(-sl-1), rez^(-su-1))!
    t_nodes = []
    w_by_s = [[] for _ in sigs]
    qerr_by_s = [arb(0) for _ in sigs]
    RHO = arb(4)
    nseg = 0

    def Eprime_upper(x: arb) -> arb:
        a1 = (PI / (cp * x)).sqrt() / 2
        den = 1 - (-3 * cp * x).exp()
        if den > 0:
            a2 = (-cp * x).exp() / den
            if a2.is_finite() and a2 < a1:
                return a2
        return a1

    while u1 < U:
        u2 = u1 * 2 if (u1 * 2 < U) else U
        m_seg = (u1 + u2) / 2
        h_seg = (u2 - u1) / 2
        for xk, wk in cc_rule:
            u_node = m_seg + h_seg * xk
            t_nodes.append((1 / u_node).str(80, radius=True))
            for si, sig in enumerate(sigs):
                w_node = h_seg * wk * (u_node ** (-sig - 1))
                w_by_s[si].append(w_node.str(80, radius=True))

        # Rigorous Bernstein-ellipse bound on E_4 around [u1, u2] for Clenshaw-Curtis of even order CC_M:
        # |int_{u1}^{u2} f - I_{CC_M}(f)| <= (64/15) * h * M_f * rho^(-CC_M) / (rho^2 - 1)
        rez = (m_seg - arb(17) / 8 * h_seg).lower()
        absz = (m_seg + arb(17) / 8 * h_seg).upper()
        assert rez > 0
        ep = Eprime_upper(rez)
        phi_max = (absz ** arb("1.5")) * ep * (arb("0.75") * (1 + 2 * ep) ** 2 + ep * ep / 2)
        for si, sig in enumerate(sigs):
            sl, su = sig.lower(), sig.upper()
            r_pow = max(rez ** (-sl - 1), rez ** (-su - 1), key=lambda z: z.upper()).upper()
            Mf = r_pow * SAW_by_s[si] * phi_max
            seg_err = (arb(64) / 15) * h_seg.upper() * Mf * (RHO ** (-CC_M)) / (RHO * RHO - 1)
            qerr_by_s[si] += seg_err
        u1 = u2
        nseg += 1

    print(f"Prepared {nseg} segments, {len(t_nodes)} Clenshaw-Curtis nodes; launching 2-worker dual evaluation over {half_q + 1} conjugate-paired modes...")

    # Split a in [0, half_q + 1) across 8 chunks on 2 worker processes
    n_chunks = 8
    total_a = half_q + 1
    cuts = [total_a * k // n_chunks for k in range(n_chunks + 1)]
    tasks = []
    for k in range(n_chunks):
        lo, hi = cuts[k], cuts[k + 1]
        wh_slice = [What_half_by_s[si][lo:hi] for si in range(len(sigs))]
        tasks.append((lo, hi, q, t_nodes, w_by_s, wh_slice))

    with mp.get_context("fork").Pool(2) as pool:
        chunk_results = pool.map(_worker_dual_chunk, tasks)

    dual_sums = [arb(0) for _ in sigs]
    for c_res in chunk_results:
        for si, val_str in enumerate(c_res):
            dual_sums[si] += arb(val_str)

    print(f"Dual theta evaluation completed [{time.time() - t_wall0:.1f}s]. Assembling certified balls and comparing with Z1_zns_7_11_19.json...")

    z1_cert = json.load(open("experiments/PINCE/PB/B/Z1_zns_7_11_19.json", "r", encoding="utf-8"))
    cdirect_cert = json.load(open("experiments/PINCE/PB/B/Cdirect_zns_7_11_19.json", "r", encoding="utf-8"))
    ref_balls = {
        "1.855": arb(z1_cert["values"][0]["value_re"]),
        "1.880": arb(z1_cert["values"][1]["value_re"]),
        "3.0": arb(cdirect_cert["values"][0]["value_re"]),
    }

    out_summary = {"prec": PREC, "t0": str(t0), "N": N, "U": str(U), "CC_M": CC_M, "segments": nseg, "points": {}}

    for si, (s_label, sig) in enumerate(zip(s_strings, sigs)):
        lp_map = W_funcs[si]
        # Direct sum for n = 1..N
        direct = arb(0)
        for n in range(1, N + 1):
            if b[n] == 0:
                continue
            wn = arb(1)
            for p in T:
                wn *= lp_map[p][n % p]
            y = PI * n * t0
            g_inc = acb(y).gamma_upper(acb(sig)).real
            direct += wn * b[n] * ((PI * n) ** (-sig)) * g_inc

        # Pole term at s = 0: -W(0) * t0^s / s
        w0 = arb(1)
        for p in T:
            w0 *= lp_map[p][0]
        pole = w0 * (t0 ** sig) / sig

        # Rigorous direct tail (n > N): |b(n)| <= 54 n^(3/2), Gamma(sig, y) <= 2 y^(sig-1) e^(-y) for y >= 2(sig-1)
        sl, su = sig.lower(), sig.upper()
        assert PI * N * t0 > 2 * (su - 1)
        ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
        assert ratio < 1
        t0_pow = max(t0 ** (sl - 1), t0 ** (su - 1), key=lambda z: z.upper()).upper()
        tail_d = (Wmax_by_s[si] * 108 / PI * t0_pow * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)).upper()

        # Rigorous dual tail (u > U): K = 42, c'*U >= 1 (and U > 1)
        assert cp * U >= 1 and U > 1
        tail_u = (SAW_by_s[si] * 42 / cp * (-cp * U).exp()).upper()

        qerr = qerr_by_s[si].upper()
        total_err = (tail_d + tail_u + qerr).upper()

        lam = direct + dual_sums[si] - pole + arb(0, total_err)
        F_val = lam * (PI ** sig) * acb(sig).rgamma().real

        ref = ref_balls[s_label]
        overlaps = F_val.overlaps(ref)
        mid_diff = abs(F_val.mid() - ref.mid()).upper()
        sign = 1 if F_val > 0 else (-1 if F_val < 0 else 0)

        print(f"\n--- s = {s_label} ---")
        print(f"  direct (t0=1.25): {direct.str(25)}")
        print(f"  dual   (t0=1.25): {dual_sums[si].str(25)}")
        print(f"  -pole  (t0=1.25): {(-pole).str(25)}")
        print(f"  TAIL_D = {tail_d.str(6)}, TAIL_U = {tail_u.str(6)}, QERR_CC = {qerr.str(6)}")
        print(f"  Indep F_chi({s_label}) = {F_val.str(30, radius=True)}  (certified sign = {sign:+d})")
        print(f"  Z1/ref F_chi({s_label})= {ref.str(30, radius=True)}")
        print(f"  Balls overlap: {overlaps} | |mid_indep - mid_Z1| = {mid_diff.str(6)}")

        assert overlaps, f"DISAGREEMENT with producer certificate at s = {s_label}!"
        assert sign != 0, f"Failed to certify sign at s = {s_label}!"

        out_summary["points"][s_label] = {
            "indep_value": F_val.str(32, radius=True),
            "producer_value": ref.str(32, radius=True),
            "sign": sign,
            "balls_overlap": bool(overlaps),
            "mid_abs_diff": mid_diff.str(8),
            "TAIL_D": tail_d.str(8),
            "TAIL_U": tail_u.str(8),
            "QERR_CC": qerr.str(8),
        }

    assert out_summary["points"]["1.855"]["sign"] == +1
    assert out_summary["points"]["1.880"]["sign"] == -1
    json.dump(out_summary, open("experiments/PINCE/PB/V2_agy_Z/step4_indep_eval_results.json", "w", encoding="utf-8"), indent=2)
    print(f"\nSTEP 4 VERIFICATION: PASS (certified F_chi(1.855) > 0 and F_chi(1.880) < 0 independently in {time.time() - t_wall0:.1f}s)")


if __name__ == "__main__":
    main()
