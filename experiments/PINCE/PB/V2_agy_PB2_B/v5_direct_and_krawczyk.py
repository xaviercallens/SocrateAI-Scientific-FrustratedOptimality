"""Step 5: Completely independent recomputation of:
  1. Exact b(n) = (-1)^n r3(n) for n = 0..4589368 via FLINT fmpz_poly cubing (zero floats, zero numpy),
     cross-checked against brute-force triple loop (n <= 1000) and Legendre 3-square theorem (n <= 100000).
  2. Direct-side Mellin sum D(phi) in 160-bit Arb (4 below-normal workers).
  3. Table-side small-t sum from D:\\xdev\\optfrust-pb2b-run\\table (READ-ONLY, 4 below-normal workers).
  4. Independent QERR, TAIL_D, TAIL_U bounds and full 2D Krawczyk verification at:
     (a) Starting point from pb2_start_1.855.json (cross-check F_start & bounds_start).
     (b) Published 25-digit centre ball from pb2_cert_1.855.json at r = 1e-6 and r = 1e-5.
     (c) Exact 13-digit decimal centre stated in RESULT_PB2_B.md §1 at r = 1e-5.
Does NOT import pb2_stageB.py."""
import ctypes
import json
import math
import multiprocessing as mp
import os
import sys
import time
from array import array
from flint import arb, acb, ctx, fmpq, fmpz_poly

TABLE_DIR = r"D:\xdev\optfrust-pb2b-run\table"
CERT_JSON = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\PB2_B\pb2_cert_1.855.json"
OUT_JSON = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\V2_agy_PB2_B\v5_krawczyk_results.json"

T_STAR = [3, 5, 11, 17, 29, 41]
Q = 3 * 5 * 11 * 17 * 29 * 41  # 3335145
HALF = (Q - 1) // 2            # 1667572
T0 = 2.0 ** -16
GLN = 20
SIGMA_Q = fmpq(1855, 1000)     # exact 1.855 = 371/200
N_DIR = int(220 / (math.pi * T0)) + 2  # 4589368
PREC = 160
JOBS = 4

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000


def set_below_normal():
    if os.name == "nt":
        try:
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def safe_amax(a, b):
    assert a.is_finite() and b.is_finite(), f"Non-finite ball in safe_amax: {a}, {b}"
    au, bu = a.upper(), b.upper()
    return au if au > bu else bu


def build_weight_tables(s, phis, dp=None):
    """Build factored local weights and CRT Fourier tables for T_STAR."""
    PI = arb.pi()
    I = acb(0, 1)
    l_mod = {}
    lh_mod = {}
    Wmax = arb(1)
    SAW = arb(1)
    for p, ph in zip(T_STAR, phis):
        assert ph.is_finite()
        x = acb(p) ** (-2 * s)
        z = (I * acb(ph)).exp()
        z2 = z * z
        D = (1 - z2 * x) * (1 - p * z2 * x)
        dD_dz = -2 * z * x * (1 - p * z2 * x) - 2 * p * z * x * (1 - z2 * x)
        vals = []
        for r in range(p):
            if r == 0:
                num = z * (1 - x) * (1 - p * x)
                dnum_dz = (1 - x) * (1 - p * x)
            else:
                eps = legendre(-r, p)
                num = 1 - eps * z2 * x - z * x * (p + 1 - eps - p * x)
                dnum_dz = -2 * eps * z * x - x * (p + 1 - eps - p * x)
            if dp == p:
                vals.append(I * z * (dnum_dz * D - num * dD_dz) / (D * D))
            else:
                vals.append(num / D)
        # DFT
        lh = [sum((vals[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
        ubar = pow(Q // p, -1, p)
        # Index lh directly by a % p
        lh_by_a = [lh[(r * ubar) % p] for r in range(p)]
        l_mod[p] = vals
        lh_mod[p] = lh_by_a

        m_p = arb(0)
        for v in vals:
            m_p = safe_amax(m_p, abs(v))
        Wmax *= m_p
        s_p = sum((abs(v) for v in lh), arb(0))
        assert s_p.is_finite()
        SAW *= s_p.upper()

    # Pairwise tables for fast evaluation (3*5=15, 11*17=187, 29*41=1189)
    W01 = [l_mod[3][r % 3] * l_mod[5][r % 5] for r in range(15)]
    W23 = [l_mod[11][r % 11] * l_mod[17][r % 17] for r in range(187)]
    W45 = [l_mod[29][r % 29] * l_mod[41][r % 41] for r in range(1189)]

    H01 = [lh_mod[3][r % 3] * lh_mod[5][r % 5] for r in range(15)]
    H23 = [lh_mod[11][r % 11] * lh_mod[17][r % 17] for r in range(187)]
    H45 = [lh_mod[29][r % 29] * lh_mod[41][r % 41] for r in range(1189)]

    W0 = W01[0] * W23[0] * W45[0]
    What0 = H01[0] * H23[0] * H45[0]
    return {
        "W": (W01, W23, W45),
        "H": (H01, H23, H45),
        "W0": W0,
        "What0": What0,
        "Wmax": Wmax.upper(),
        "SAW": SAW.upper(),
    }


def compute_unit_bounds():
    """Independently compute qerr_unit, tail_u_unit, tail_d_unit, pole, scale at 160-bit Arb."""
    ctx.prec = PREC
    PI = arb.pi()
    s = acb(arb(SIGMA_Q))
    t0 = arb(T0)
    sig = s.real.lower()
    sigU = s.real.upper()
    assert sig > arb("1.5") and s.imag == 0

    c = PI / (4 * Q * Q)
    U_exact = repr(float(160 * 4 * Q * Q / math.pi))
    U = arb(U_exact)
    assert c * U >= 1

    rho = arb(4)
    u1 = 1 / t0
    qerr_unit = arb(0)
    nseg = 0
    while u1 < U:
        u2 = u1 * 2 if (u1 * 2) < U else U
        h = (u2 - u1) / 2
        rez = u1 * arb("0.4375")
        absz = u2 * arb("1.28125")
        a1 = (PI / (c * rez)).sqrt() / 2
        den = 1 - (-3 * c * rez).exp()
        if den > 0:
            a2 = (-c * rez).exp() / den
            E = a2 if (a2.is_finite() and a2 < a1) else a1
        else:
            E = a1
        M = safe_amax(rez ** (-sig - 1), rez ** (-sigU - 1)) * 8 * absz ** arb("1.5") * E ** 3
        qerr_unit += arb(64) / 15 * M * rho ** (-2 * (GLN - 1)) / (rho ** 2 - 1) * h
        u1 = u2
        nseg += 1

    tail_u_unit = (arb(64) / c * (-c * U).exp()).upper()

    e = (-PI * t0).exp()
    ratio = e * (1 + arb(1) / N_DIR).sqrt()
    assert ratio < 1 and PI * N_DIR * t0 > 2 * (sigU - 1)
    tail_d_unit = (
        arb(108) / PI
        * safe_amax(t0 ** (sig - 1), t0 ** (sigU - 1))
        * arb(N_DIR + 1).sqrt()
        * (-PI * t0 * N_DIR).exp()
        / (1 - ratio)
    ).upper()

    scale = PI ** s * s.rgamma()
    pole = t0 ** s / s
    return {
        "qerr_unit": qerr_unit.upper(),
        "tail_u_unit": tail_u_unit,
        "tail_d_unit": tail_d_unit,
        "nseg": nseg,
        "U_exact": U_exact,
        "scale": scale,
        "pole": pole,
    }


def compute_b_table_flint(N):
    """Exact b(n) = (-1)^n r3(n) via FLINT fmpz_poly cubing, with independent sanity checks."""
    t0 = time.time()
    m = math.isqrt(N)
    c = [0] * (N + 1)
    c[0] = 1
    for k in range(1, m + 1):
        c[k * k] = 2
    P = fmpz_poly(c)
    P2 = P * P
    P2t = fmpz_poly([int(P2[i]) for i in range(N + 1)])
    P3 = P2t * P
    r3 = array("q", (int(P3[i]) for i in range(N + 1)))

    # Cross-check 1: brute-force triple loop for n <= 1000
    bf = [0] * 1001
    for x in range(-31, 32):
        x2 = x * x
        for y in range(-31, 32):
            xy = x2 + y * y
            if xy > 1000:
                continue
            for z in range(-31, 32):
                s = xy + z * z
                if s <= 1000:
                    bf[s] += 1
    for n in range(1001):
        assert r3[n] == bf[n], f"r3 mismatch at n={n}: {r3[n]} != {bf[n]}"

    # Cross-check 2: Legendre's three-square theorem for all 1 <= n <= 100000
    for n in range(1, 100001):
        tmp = n
        while (tmp & 3) == 0:
            tmp >>= 2
        should_be_zero = (tmp & 7) == 7
        assert (r3[n] == 0) == should_be_zero, f"Legendre mismatch at n={n}"

    b = array("q", (r3[n] if (n & 1) == 0 else -r3[n] for n in range(N + 1)))
    print(f"FLINT exact b(n) for N={N} computed & cross-checked in {time.time() - t0:.2f}s", flush=True)
    return b


def unpack_specs(specs_ser):
    """Unpack serialized specs [(name, [arb_str,...], dp), ...] into weight tables."""
    ctx.prec = PREC
    s = acb(arb(SIGMA_Q))
    tables = []
    for name, phi_strs, dp in specs_ser:
        phis = [arb(x) for x in phi_strs]
        tables.append((name, build_weight_tables(s, phis, dp)))
    return tables


def worker_direct(args):
    """Compute direct-side partial sums for n in [lo, hi) across all specs."""
    lo, hi, b_bytes, specs_ser = args
    set_below_normal()
    ctx.prec = PREC
    PI = arb.pi()
    s = acb(arb(SIGMA_Q))
    t0 = arb(T0)
    b_slice = array("q")
    b_slice.frombytes(b_bytes)
    tables = unpack_specs(specs_ser)
    accs = [acb(0) for _ in tables]
    W_list = [wt["W"] for _, wt in tables]
    nspecs = len(tables)

    for offset, bn in enumerate(b_slice):
        if bn == 0:
            continue
        n = lo + offset
        y = PI * n * t0
        term = bn * (PI * n) ** (-s) * acb(y).gamma_upper(s)
        r15 = n % 15
        r187 = n % 187
        r1189 = n % 1189
        for idx in range(nspecs):
            W01, W23, W45 = W_list[idx]
            accs[idx] += (W01[r15] * W23[r187] * W45[r1189]) * term

    return [(a.real.str(45, radius=True), a.imag.str(45, radius=True)) for a in accs]


def worker_table(args):
    """Read a subset of table chunk files (READ-ONLY) and accumulate small-t partial sums across all specs."""
    fnames, specs_ser = args
    set_below_normal()
    ctx.prec = PREC
    tables = unpack_specs(specs_ser)
    accs = [acb(0) for _ in tables]
    H_list = [wt["H"] for _, wt in tables]
    nspecs = len(tables)
    count = 0

    for fname in fnames:
        fpath = os.path.join(TABLE_DIR, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                sp = line.find(" ")
                a = int(line[:sp])
                rest = line[sp + 1:].strip()
                k = rest.index("]") + 1
                psi_a = acb(arb(rest[:k].strip()), arb(rest[k:].strip()))
                assert psi_a.real.is_finite() and psi_a.imag.is_finite(), f"Non-finite table entry at a={a}"
                count += 1
                if a == 0:
                    for idx in range(nspecs):
                        H01, H23, H45 = H_list[idx]
                        accs[idx] += (H01[0] * H23[0] * H45[0]) * psi_a
                else:
                    psi_conj = psi_a.conjugate()
                    r15 = a % 15
                    r187 = a % 187
                    r1189 = a % 1189
                    q15 = (-a) % 15
                    q187 = (-a) % 187
                    q1189 = (-a) % 1189
                    for idx in range(nspecs):
                        H01, H23, H45 = H_list[idx]
                        wh_a = H01[r15] * H23[r187] * H45[r1189]
                        wh_qa = H01[q15] * H23[q187] * H45[q1189]
                        accs[idx] += wh_a * psi_a + wh_qa * psi_conj

    return count, [(a.real.str(45, radius=True), a.imag.str(45, radius=True)) for a in accs]


def run_krawczyk_analysis(label, F0, J0_0, J0_1, JX_0, JX_1, r_q):
    """Independent 2D Krawczyk check with explicit contraction norm ||I - R J(X)||_inf < 1."""
    ctx.prec = PREC
    r_ball = arb(r_q)
    d = arb(0, r_ball)
    assert d.rad() >= r_ball.upper()

    det0 = J0_0.real * J0_1.imag - J0_1.real * J0_0.imag
    assert det0.is_finite() and not det0.contains(0)
    R = [
        [arb((J0_1.imag / det0).mid()), arb((-J0_1.real / det0).mid())],
        [arb((-J0_0.imag / det0).mid()), arb((J0_0.real / det0).mid())],
    ]
    # Check R invertibility directly
    detR = R[0][0] * R[1][1] - R[0][1] * R[1][0]
    assert detR.is_finite() and not detR.contains(0)

    y = [-(R[k][0] * F0.real + R[k][1] * F0.imag) for k in range(2)]
    JX = [JX_0, JX_1]
    M = [
        [(1 if k == l else 0) - (R[k][0] * JX[l].real + R[k][1] * JX[l].imag) for l in range(2)]
        for k in range(2)
    ]
    # Contraction norm ||I - R J(X)||_inf
    row0_norm = (abs(M[0][0]) + abs(M[0][1])).upper()
    row1_norm = (abs(M[1][0]) + abs(M[1][1])).upper()
    q_norm = safe_amax(row0_norm, row1_norm)

    K = [y[k] + M[k][0] * d + M[k][1] * d for k in range(2)]
    K_abs = [abs(K[0]).upper(), abs(K[1]).upper()]
    assert all(x.is_finite() for x in K_abs)

    detX = JX_0.real * JX_1.imag - JX_1.real * JX_0.imag
    assert detX.is_finite()

    ok = bool(K_abs[0] < r_ball and K_abs[1] < r_ball and q_norm < arb(1) and not detX.contains(0))
    return {
        "label": label,
        "r": str(r_q),
        "ok": ok,
        "F0_re": F0.real.str(12, radius=True),
        "F0_im": F0.imag.str(12, radius=True),
        "F0_abs_upper": abs(F0).upper().str(6),
        "y_abs_upper": [abs(y[0]).upper().str(6), abs(y[1]).upper().str(6)],
        "K_abs_upper": [K_abs[0].str(6), K_abs[1].str(6)],
        "contraction_norm_inf_upper": q_norm.str(6),
        "contraction_lt_1": bool(q_norm < arb(1)),
        "detJ_box": detX.str(10, radius=True),
        "detJ_box_excludes_0": bool(not detX.contains(0)),
    }


def main():
    set_below_normal()
    t_all = time.time()
    ctx.prec = PREC

    cert = json.load(open(CERT_JSON, "r", encoding="utf-8"))
    # Exact fixed phases from start/RESULT:
    fixed_q = [
        fmpq(3063003, 1000000),
        fmpq(3035994, 1000000),
        fmpq(3110900, 1000000),
        fmpq(3101266, 1000000),
    ]
    fixed_arb = [arb(x) for x in fixed_q]

    # 1. Start phases (exact rationals from start JSON)
    start_phis = [arb(fmpq(2218452, 1000000)), arb(fmpq(-3117487, 1000000))] + fixed_arb

    # 2. Published 25-digit centre balls from pb2_cert_1.855.json
    pub_phis = [arb(cert["phis_center"][0]), arb(cert["phis_center"][1])] + fixed_arb
    r6_q = fmpq(1, 1000000)
    r5_q = fmpq(1, 100000)
    pub_box6 = list(pub_phis); pub_box6[0] += arb(0, arb(r6_q)); pub_box6[1] += arb(0, arb(r6_q))
    pub_box5 = list(pub_phis); pub_box5[0] += arb(0, arb(r5_q)); pub_box5[1] += arb(0, arb(r5_q))

    # 3. Exact 13-digit decimal centre printed in RESULT_PB2_B.md §1
    res_phis = [arb(fmpq(22236327585565, 10**13)), arb(fmpq(-31188028080534, 10**13))] + fixed_arb
    res_box5 = list(res_phis); res_box5[0] += arb(0, arb(r5_q)); res_box5[1] += arb(0, arb(r5_q))

    specs = [
        ("start_F", start_phis, None),
        ("pub_F0", pub_phis, None),
        ("pub_J0_3", pub_phis, 3),
        ("pub_J0_5", pub_phis, 5),
        ("pub_JX6_3", pub_box6, 3),
        ("pub_JX6_5", pub_box6, 5),
        ("pub_JX5_3", pub_box5, 3),
        ("pub_JX5_5", pub_box5, 5),
        ("res_F0", res_phis, None),
        ("res_J0_3", res_phis, 3),
        ("res_J0_5", res_phis, 5),
        ("res_JX5_3", res_box5, 3),
        ("res_JX5_5", res_box5, 5),
    ]
    specs_ser = [(name, [x.str(50, radius=True) for x in phis], dp) for name, phis, dp in specs]

    # Step A: unit bounds
    ub = compute_unit_bounds()
    print(f"Unit bounds: nseg={ub['nseg']}, U={ub['U_exact']}, qerr_unit={ub['qerr_unit'].str(6)}, "
          f"tail_d_unit={ub['tail_d_unit'].str(6)}, tail_u_unit={ub['tail_u_unit'].str(6)}", flush=True)

    # Step B: exact b(n) and direct side (4 workers)
    b = compute_b_table_flint(N_DIR)
    t_dir = time.time()
    cuts = [1 + (N_DIR * k) // JOBS for k in range(JOBS + 1)]
    dir_tasks = [(cuts[k], cuts[k + 1], b[cuts[k]:cuts[k + 1]].tobytes(), specs_ser) for k in range(JOBS)]
    del b
    with mp.get_context("spawn").Pool(JOBS) as pool:
        dir_parts = pool.map(worker_direct, dir_tasks)
    direct_totals = [acb(0) for _ in specs]
    for part in dir_parts:
        for idx, (re_s, im_s) in enumerate(part):
            direct_totals[idx] += acb(arb(re_s), arb(im_s))
    print(f"Direct side ({len(specs)} specs, N={N_DIR}) done in {time.time() - t_dir:.1f}s", flush=True)

    # Step C: table side (4 workers, READ-ONLY on TABLE_DIR)
    t_tab = time.time()
    all_files = sorted(fn for fn in os.listdir(TABLE_DIR) if fn.startswith("psi_") and fn.endswith(".txt"))
    assert len(all_files) == 84
    file_slices = [all_files[k::JOBS] for k in range(JOBS)]
    with mp.get_context("spawn").Pool(JOBS) as pool:
        tab_parts = pool.map(worker_table, [(sl, specs_ser) for sl in file_slices])
    total_entries = sum(cnt for cnt, _ in tab_parts)
    assert total_entries == HALF + 1, f"Expected {HALF + 1} entries, got {total_entries}"
    small_totals = [acb(0) for _ in specs]
    for _, part in tab_parts:
        for idx, (re_s, im_s) in enumerate(part):
            small_totals[idx] += acb(arb(re_s), arb(im_s))
    print(f"Table side ({total_entries} entries, {len(specs)} specs) done in {time.time() - t_tab:.1f}s", flush=True)

    # Step D: assemble F / dF with rigorous bounds
    s = acb(arb(SIGMA_Q))
    vals = {}
    bounds_info = {}
    for idx, (name, phis, dp) in enumerate(specs):
        wt = build_weight_tables(s, phis, dp)
        qerr = (wt["SAW"] * ub["qerr_unit"]).upper()
        tail_d = (wt["Wmax"] * ub["tail_d_unit"]).upper()
        tail_u = (wt["SAW"] * ub["tail_u_unit"]).upper()
        tail = (tail_d + tail_u).upper()
        err = (qerr + tail).upper()
        lam = direct_totals[idx] + small_totals[idx] - wt["W0"] * ub["pole"]
        lam += acb(arb(0, err), arb(0, err))
        F_val = lam * ub["scale"]
        assert F_val.real.is_finite() and F_val.imag.is_finite()
        vals[name] = F_val
        bounds_info[name] = {
            "QERR": qerr.str(6),
            "TAIL_D": tail_d.str(6),
            "TAIL_U": tail_u.str(6),
            "TAIL": tail.str(6),
            "Wmax": wt["Wmax"].str(7),
            "SAW": wt["SAW"].str(7),
            "F_re": F_val.real.str(12, radius=True),
            "F_im": F_val.imag.str(12, radius=True),
        }

    # Check overlap of F_start against pb2_cert_1.855.json
    cert_fstart = acb(arb(cert["F_start"][0]), arb(cert["F_start"][1]))
    fstart_overlaps = bool(vals["start_F"].real.overlaps(cert_fstart.real) and vals["start_F"].imag.overlaps(cert_fstart.imag))
    print(f"\nF_start mine:   [{vals['start_F'].real.str(10, radius=True)}, {vals['start_F'].imag.str(10, radius=True)}]")
    print(f"F_start cert:   {cert['F_start']}  overlaps={fstart_overlaps}")
    print(f"bounds_start:   {bounds_info['start_F']}")

    # Step E: Krawczyk tests
    k_pub6 = run_krawczyk_analysis("pub_25digit_r1e-6", vals["pub_F0"], vals["pub_J0_3"], vals["pub_J0_5"],
                                   vals["pub_JX6_3"], vals["pub_JX6_5"], r6_q)
    k_pub5 = run_krawczyk_analysis("pub_25digit_r1e-5", vals["pub_F0"], vals["pub_J0_3"], vals["pub_J0_5"],
                                   vals["pub_JX5_3"], vals["pub_JX5_5"], r5_q)
    k_res5 = run_krawczyk_analysis("result_13digit_r1e-5", vals["res_F0"], vals["res_J0_3"], vals["res_J0_5"],
                                   vals["res_JX5_3"], vals["res_JX5_5"], r5_q)

    for kr in (k_pub6, k_pub5, k_res5):
        print(f"\nKrawczyk [{kr['label']}]: ok={kr['ok']}, |K|={kr['K_abs_upper']}, "
              f"||I-RJ||_inf={kr['contraction_norm_inf_upper']}, detJ={kr['detJ_box']}")

    out = {
        "prec": PREC,
        "jobs": JOBS,
        "N": N_DIR,
        "table_entries": total_entries,
        "elapsed_seconds": round(time.time() - t_all, 1),
        "unit_bounds": {
            "nseg": ub["nseg"],
            "U_exact": ub["U_exact"],
            "qerr_unit": ub["qerr_unit"].str(8),
            "tail_d_unit": ub["tail_d_unit"].str(8),
            "tail_u_unit": ub["tail_u_unit"].str(8),
        },
        "F_start_overlaps_cert": fstart_overlaps,
        "bounds_by_spec": bounds_info,
        "krawczyk": {
            "pub_25digit_r1e-6": k_pub6,
            "pub_25digit_r1e-5": k_pub5,
            "result_13digit_r1e-5": k_res5,
        },
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)

    print(f"\nTotal elapsed: {out['elapsed_seconds']}s")
    ok_all = fstart_overlaps and (not k_pub6["ok"]) and k_pub5["ok"] and k_res5["ok"]
    print("STEP 5 VERDICT:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
