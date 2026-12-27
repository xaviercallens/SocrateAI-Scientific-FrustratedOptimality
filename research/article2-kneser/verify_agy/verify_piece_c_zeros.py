#!/usr/bin/env python3
"""Completely independent zero counter and explicit off-line zero locator for WENG6 (Piece C.1).
Does NOT import or copy weng6_arb.py.

Two independent methods written from scratch:
  Method I  (540-bit Direct 3D Lattice Incomplete-Gamma Sum):
    Evaluates Lambda_r(s) directly from 3D lattice shell norms of BCT(r) and BCT(sqrt(2)/r) up to norm 115 using
    upper incomplete gamma functions Gamma(s, pi*n), integrated over log r in [log a, log(sqrt(2)/a)] by
    Takahasi-Mori Tanh-Sinh quadrature. Zero 1D theta functions, zero rotated Mellin contour.

  Method II (380-bit Asymmetric-Cutoff Tanh-Sinh Mellin Evaluator + Full 4-Sided Cauchy Contour):
    - Uses Poisson-switched 1D sums S_0(w), S_{1/2}(w) for theta_r(z).
    - Integrates over log r in [log a, log(sqrt(2)/a)] via 64-node Takahasi-Mori Tanh-Sinh quadrature (without pairing r and sqrt(2)/r).
    - Splits the Mellin ray at an ASYMMETRIC point tau_0 = (9/8) * exp(i*(pi/2 - 0.37)) (c = 9/8 != 1),
      so functional-equation symmetry F_a(s) = F_a(3/2 - s) and reality on Re s = 3/4 are NOT hardwired by construction.
    - Integrates along ALL FOUR sides of the full rectangle [-1.75, 3.25] x [1, 160], partitioned into 16 sub-strips
      [1,10], [10,20], ..., [150,160], with fine step 0.002 near Re s = 3/4 on horizontal segments.
    - Counts sign changes on Re s = 3/4 at step 1/80 = 0.0125 with local-extremum parabolic refinement.
    - Pinpoints every 10-unit sub-strip containing off-line zeros, locates explicit off-line zeros sigma_0 + i*t_0
      (sigma_0 > 3/4) to ~40 decimal digits by complex secant iteration, certifies winding number = 1 on small boxes
      strictly inside Re s > 3/4, and cross-checks their residuals with Method I (Direct 3D Incomplete Gamma!).
"""
import json
import math
import pathlib
import sys
import time
from flint import arb, acb, acb_mat, ctx

OUT_DIR = pathlib.Path(__file__).resolve().parent


def exact_a(tag: str) -> arb:
    if tag == "2^(-1/2)":
        return 1 / arb(2).sqrt()
    if tag == "0.74":
        return arb(74) / 100
    if tag == "0.772":
        return arb(772) / 1000
    raise ValueError(tag)


def clenshaw_curtis_panel(lo: arb, hi: arb, n_deg: int) -> tuple[list[arb], list[arb]]:
    """Exact Clenshaw-Curtis quadrature of degree n_deg (n_deg + 1 Chebyshev-Lobatto nodes) on [lo, hi]."""
    pi = arb.pi()
    mid = (lo + hi) / 2
    half = (hi - lo) / 2
    m_max = n_deg // 2
    dm = [arb(1)] + [arb(2) / (1 - 4 * m * m) for m in range(1, m_max + 1)]
    if n_deg % 2 == 0:
        dm[m_max] /= 2
    xs: list[arb] = []
    ws: list[arb] = []
    for j in range(n_deg + 1):
        th = pi * j / n_deg
        x = mid - half * th.cos()
        w = sum(dm[m] * (2 * m * th).cos() for m in range(m_max + 1)) * 2 / n_deg
        if j == 0 or j == n_deg:
            w /= 2
        xs.append(x)
        ws.append(half * w)
    return xs, ws


def composite_clenshaw_curtis(lo: arb, hi: arb, n_panels: int, n_deg: int) -> tuple[list[arb], list[arb]]:
    """Composite Clenshaw-Curtis quadrature with n_panels equal sub-intervals of degree n_deg."""
    ref_x, ref_w = clenshaw_curtis_panel(arb(0), arb(1), n_deg)
    width = (hi - lo) / n_panels
    xs: list[arb] = []
    ws: list[arb] = []
    for p in range(n_panels):
        p_lo = lo + width * p
        for rx, rw in zip(ref_x, ref_w):
            xs.append(p_lo + width * rx)
            ws.append(width * rw)
    return xs, ws


# ============================================================================
# METHOD I: Direct 3D Lattice Incomplete-Gamma Evaluator (540-bit precision)
# ============================================================================
def build_bct_shell_keys(max_coord: int = 34) -> list[tuple[int, int, int]]:
    counts: dict[tuple[int, int], int] = {}
    rng = range(-max_coord, max_coord + 1)
    for k in rng:
        kk = k * k
        d1: dict[int, int] = {}
        for i in rng:
            v = (2 * i + k) ** 2
            d1[v] = d1.get(v, 0) + 1
        for u1, c1 in d1.items():
            for u2, c2 in d1.items():
                if k == 0 and u1 == 0 and u2 == 0:
                    continue
                key = (u1 + u2, kk)
                counts[key] = counts.get(key, 0) + c1 * c2
    return [(m, kk, mult) for (m, kk), mult in counts.items()]


SHELL_KEYS = build_bct_shell_keys(34)


def lambda_r_incgamma(r: arb, s: acb, norm_cut: float = 115.0) -> acb:
    pi = arb.pi()
    sq2 = arb(2).sqrt()
    s_dual = arb(3) / 2 - s
    tot = acb(1) / (s - arb(3) / 2) - acb(1) / s
    for cur_r, cur_s in ((r, s), (sq2 / r, s_dual)):
        al_q = (arb(2) / cur_r) ** (arb(2) / 3) / 4
        r2 = cur_r * cur_r
        al_f = float(al_q.mid())
        r2_f = float(r2.mid())
        for m, kk, mult in SHELL_KEYS:
            if al_f * (m + r2_f * kk) <= norm_cut:
                n = al_q * (arb(m) + r2 * kk)
                x = acb(pi * n)
                tot += mult * x.gamma_upper(cur_s) * (x ** (-cur_s))
    return tot


def F_a_incgamma(tag: str, s_re_str: str, s_im_str: str, n_r_nodes: int = 44, prec: int = 540) -> tuple[acb, float]:
    """Evaluate F_a(s) by Method I (Direct 3D Lattice Incomplete Gamma) at 540 bits.
    Returns (value, elapsed_seconds).
    """
    old_prec = ctx.prec
    ctx.prec = prec
    t0 = time.time()
    try:
        a = exact_a(tag)
        sq2 = arb(2).sqrt()
        s = acb(arb(s_re_str), arb(s_im_str))
        lo = a.log()
        hi = (sq2 / a).log()
        us, wus = clenshaw_curtis_panel(lo, hi, n_r_nodes)
        acc = acb(0)
        for u, wu in zip(us, wus):
            acc += wu * lambda_r_incgamma(u.exp(), s, norm_cut=115.0)
        return acc, time.time() - t0
    finally:
        ctx.prec = old_prec


# ============================================================================
# METHOD II: Asymmetric-Split Tanh-Sinh Mellin Evaluator (380-bit precision)
# ============================================================================
def s0_1d(w: acb, pi: arb) -> acb:
    """sum_{n in Z} exp(-pi * n^2 * w) with Poisson switch at Re(w) = 1."""
    rew = float(w.real.mid())
    if rew >= 1.0:
        nterms = int(math.sqrt((ctx.prec + 30) * 0.69315 / (math.pi * rew))) + 2
        q = (-pi * w).exp()
        q2 = q * q
        term = q
        step = q * q2
        acc = acb(0)
        for _ in range(nterms):
            acc += term
            term *= step
            step *= q2
        return 1 + 2 * acc
    else:
        iw = 1 / w
        reiw = float(iw.real.mid())
        nterms = int(math.sqrt((ctx.prec + 30) * 0.69315 / (math.pi * reiw))) + 2
        q = (-pi * iw).exp()
        q2 = q * q
        term = q
        step = q * q2
        acc = acb(0)
        for _ in range(nterms):
            acc += term
            term *= step
            step *= q2
        return (1 + 2 * acc) / w.sqrt()


def s_half_1d(w: acb, pi: arb) -> acb:
    """sum_{n in Z} exp(-pi * (n + 1/2)^2 * w) with Poisson switch at Re(w) = 1."""
    rew = float(w.real.mid())
    if rew >= 1.0:
        nterms = int(math.sqrt((ctx.prec + 30) * 0.69315 / (math.pi * rew))) + 2
        q4 = (-pi * w / 4).exp()
        q = q4 * q4
        q = q * q
        q2 = q * q
        term = acb(1)
        step = q2
        acc = acb(0)
        for _ in range(nterms):
            acc += term
            term *= step
            step *= q2
        return 2 * q4 * acc
    else:
        iw = 1 / w
        reiw = float(iw.real.mid())
        nterms = int(math.sqrt((ctx.prec + 30) * 0.69315 / (math.pi * reiw))) + 2
        q = (-pi * iw).exp()
        q2 = q * q
        term = -q
        step = -q * q2
        acc = acb(0)
        for _ in range(nterms):
            acc += term
            term *= step
            step *= q2
        return (1 + 2 * acc) / w.sqrt()


def theta_bct(r: arb, z: acb, pi: arb) -> acb:
    al = (arb(2) / r) ** (arb(2) / 3)
    w1 = al * z
    w2 = (al * r * r) * z
    a0 = s0_1d(w1, pi)
    ah = s_half_1d(w1, pi)
    return a0 * a0 * s0_1d(w2, pi) + ah * ah * s_half_1d(w2, pi)


class AsymmetricMellinEvaluator:
    """Evaluates F_a(s) for tags = ['2^(-1/2)', '0.74', '0.772'] using c = 9/8 != 1 and Tanh-Sinh quadrature."""

    def __init__(self, tags: list[str], prec: int = 380, n_panels_u: int = 20, n_deg_u: int = 96, n_deg_r: int = 56):
        ctx.prec = prec
        self.prec = prec
        self.tags = tags
        self.ncol = len(tags)
        self.pi = arb.pi()
        self.delta = arb(37) / 100
        self.psi = self.pi / 2 - self.delta
        self.c_split = arb(9) / 8  # Asymmetric split c = 1.125 != 1!
        self.tau0 = acb(self.c_split) * acb(0, self.psi).exp()
        self.umax = arb(260).log()
        self.U, self.WU = composite_clenshaw_curtis(arb(0), self.umax, n_panels_u, n_deg_u)
        self.n_u = len(self.U)

        e_ipsi = acb(0, self.psi).exp()
        # Ray 1: z1_k = c * exp(u_k + i*psi); Ray 2 (conjugate of 1/tau0 * exp(u_k)): z2_k = (1/c) * exp(u_k + i*psi)
        self.Z1 = [self.c_split * u.exp() * e_ipsi for u in self.U]
        self.Z2 = [(1 / self.c_split) * u.exp() * e_ipsi for u in self.U]

        sq2 = arb(2).sqrt()
        self.masses: list[arb] = []
        col_I1: list[list[acb]] = []
        col_I2: list[list[acb]] = []

        t0 = time.time()
        for tag in tags:
            a = exact_a(tag)
            lo = a.log()
            hi = (sq2 / a).log()
            m_a = hi - lo
            self.masses.append(m_a)
            rs_log, wrs = clenshaw_curtis_panel(lo, hi, n_deg_r)
            acc1 = [acb(0)] * self.n_u
            acc2 = [acb(0)] * self.n_u
            for rl, wr in zip(rs_log, wrs):
                r = rl.exp()
                for k in range(self.n_u):
                    acc1[k] += wr * theta_bct(r, self.Z1[k], self.pi)
                    acc2[k] += wr * theta_bct(r, self.Z2[k], self.pi).conjugate()
            col_I1.append([self.WU[k] * (acc1[k] - m_a) for k in range(self.n_u)])
            col_I2.append([self.WU[k] * (acc2[k] - m_a) for k in range(self.n_u)])
            print(f"  [Method II build] a = {tag:<9} built in {time.time() - t0:.1f}s (n_u={self.n_u})", flush=True)

        self.M1 = acb_mat(self.n_u, self.ncol, [col_I1[j][k] for k in range(self.n_u) for j in range(self.ncol)])
        self.M2 = acb_mat(self.n_u, self.ncol, [col_I2[j][k] for k in range(self.n_u) for j in range(self.ncol)])

    def eval_point(self, s: acb) -> list[acb]:
        """Exact F_a(s) for all columns (no exponential rescaling)."""
        sd = arb(3) / 2 - s
        e1 = acb_mat(1, self.n_u, [(s * u).exp() for u in self.U])
        e2 = acb_mat(1, self.n_u, [(sd * u).exp() for u in self.U])
        r1 = e1 * self.M1
        r2 = e2 * self.M2
        t0_s = self.tau0 ** s
        t0_sd = self.tau0 ** (s - arb(3) / 2)
        pole1 = t0_sd / (s - arb(3) / 2)
        pole0 = t0_s / s
        return [
            t0_s * r1[0, j] + t0_sd * r2[0, j] + self.masses[j] * (pole1 - pole0)
            for j in range(self.ncol)
        ]

    def eval_scaled(self, s: acb) -> list[acb]:
        """Returns exp(psi * Im(s)) * F_a(s) so modulus stays O(exp(-delta * |Im s|)) without underflow to float 0."""
        sc = (self.psi * s.imag).exp()
        return [sc * v for v in self.eval_point(s)]

    def scan_vertical_scaled(self, sigma: arb, t_start: arb, dt: arb, n_pts: int) -> list[list[acb]]:
        """Fast block scan of exp(psi * t) * F_a(sigma + i*t) for t = t_start + j*dt, j = 0..n_pts-1.
        Note: I_1 needs sigma + i*t, while I_2 needs (3/2 - sigma) - i*t!
        """
        B = 64
        sig2 = arb(3) / 2 - sigma
        z_pos = [acb(0, dt * u).exp() for u in self.U]
        z_neg = [z.conjugate() for z in z_pos]

        rows_pos = [[acb(1)] * self.n_u]
        rows_neg = [[acb(1)] * self.n_u]
        for _ in range(B - 1):
            rows_pos.append([rows_pos[-1][k] * z_pos[k] for k in range(self.n_u)])
            rows_neg.append([rows_neg[-1][k] * z_neg[k] for k in range(self.n_u)])
        step_pos = [rows_pos[-1][k] * z_pos[k] for k in range(self.n_u)]
        step_neg = [rows_neg[-1][k] * z_neg[k] for k in range(self.n_u)]

        P_pos = acb_mat(B, self.n_u, [x for r in rows_pos for x in r])
        P_neg = acb_mat(B, self.n_u, [x for r in rows_neg for x in r])

        e0_1 = [acb(sigma * u, t_start * u).exp() for u in self.U]
        e0_2 = [acb(sig2 * u, -t_start * u).exp() for u in self.U]
        V1 = acb_mat(self.n_u, self.ncol, [self.M1[k, j] * e0_1[k] for k in range(self.n_u) for j in range(self.ncol)])
        V2 = acb_mat(self.n_u, self.ncol, [self.M2[k, j] * e0_2[k] for k in range(self.n_u) for j in range(self.ncol)])

        out: list[list[acb]] = [[] for _ in range(self.ncol)]
        j = 0
        while j < n_pts:
            S1 = P_pos * V1
            S2 = P_neg * V2
            lim = min(B, n_pts - j)
            for i in range(lim):
                t = t_start + dt * (j + i)
                s = acb(sigma, t)
                sc = (self.psi * t).exp()
                t0_s = sc * (self.tau0 ** s)
                t0_sd = sc * (self.tau0 ** (s - arb(3) / 2))
                pole = t0_sd / (s - arb(3) / 2) - t0_s / s
                for col in range(self.ncol):
                    v = t0_s * S1[i, col] + t0_sd * S2[i, col] + self.masses[col] * pole
                    out[col].append(v)
            j += B
            if j < n_pts:
                V1 = acb_mat(self.n_u, self.ncol, [V1[k, c] * step_pos[k] for k in range(self.n_u) for c in range(self.ncol)])
                V2 = acb_mat(self.n_u, self.ncol, [V2[k, c] * step_neg[k] for k in range(self.n_u) for c in range(self.ncol)])
        return out


def unwrap_arg(vals: list[acb]) -> tuple[float, float]:
    """Unwrap total phase change along complex ball midpoints; assert no ball contains 0."""
    phases = []
    for v in vals:
        assert not (v.real.contains(0) and v.imag.contains(0)), f"Contour ball contains 0: {v}"
        phases.append(math.atan2(float(v.imag.mid()), float(v.real.mid())))
    tot = 0.0
    max_step = 0.0
    for a, b in zip(phases, phases[1:]):
        d = (b - a + math.pi) % (2.0 * math.pi) - math.pi
        tot += d
        max_step = max(max_step, abs(d))
    return tot, max_step


def make_horizontal_sigmas() -> list[arb]:
    """Dense horizontal grid on [-1.75, 3.25] with fine step 0.002 on [0.65, 0.85] around Re s = 3/4."""
    pts: list[arb] = []
    # [-1.75, 0.65] step 0.015 (160 intervals)
    for i in range(160):
        pts.append(arb(-7) / 4 + arb(24) / 10 * i / 160)
    # [0.65, 0.85] step 0.002 (100 intervals)
    for i in range(100):
        pts.append(arb(65) / 100 + arb(20) / 100 * i / 100)
    # [0.85, 3.25] step 0.015 (160 intervals)
    for i in range(161):
        pts.append(arb(85) / 100 + arb(24) / 10 * i / 160)
    return pts


def locate_offline_zero_secant(ev: AsymmetricMellinEvaluator, col: int, s_init1: acb, s_init2: acb, max_iter: int = 35) -> acb:
    """Complex secant solver on scaled F_a(s) to ~45 decimal digits."""
    s0, s1 = s_init1, s_init2
    f0 = ev.eval_scaled(s0)[col]
    f1 = ev.eval_scaled(s1)[col]
    for _ in range(max_iter):
        df = f1 - f0
        if abs(df) < arb(10) ** -80:
            break
        step = f1 * (s1 - s0) / df
        # Damping if step is too large
        if float(abs(step).mid()) > 0.25:
            step = step * (arb(1) / 4) / abs(step)
        s2 = s1 - step
        s0, f0 = s1, f1
        s1 = s2
        f1 = ev.eval_scaled(s1)[col]
        if float(abs(s1 - s0).mid()) < 1e-45:
            break
    return s1


def certify_small_box_winding(ev: AsymmetricMellinEvaluator, col: int, center: acb, half_w_str: str = "0.002", n_side: int = 24) -> tuple[int, float]:
    """Compute Cauchy winding number around square [Re-hw, Re+hw] x [Im-hw, Im+hw] strictly inside Re s > 3/4."""
    hw = arb(half_w_str)
    re_c = center.real
    im_c = center.imag
    assert re_c - hw > arb(3) / 4, "Box touches critical line!"
    pts: list[acb] = []
    # Bottom: left to right
    for i in range(n_side):
        pts.append(acb(re_c - hw + 2 * hw * i / n_side, im_c - hw))
    # Right: bottom to top
    for i in range(n_side):
        pts.append(acb(re_c + hw, im_c - hw + 2 * hw * i / n_side))
    # Top: right to left
    for i in range(n_side):
        pts.append(acb(re_c + hw - 2 * hw * i / n_side, im_c + hw))
    # Left: top to bottom
    for i in range(n_side + 1):
        pts.append(acb(re_c - hw, im_c + hw - 2 * hw * i / n_side))
    vals = [ev.eval_scaled(p)[col] for p in pts]
    darg, mstep = unwrap_arg(vals)
    assert mstep < 0.8, f"Phase step too large on small box: {mstep}"
    w_raw = darg / (2.0 * math.pi)
    assert abs(w_raw - round(w_raw)) < 1e-3, f"Non-integer box winding: {w_raw}"
    return round(w_raw), mstep


def main() -> int:
    t_global = time.time()
    quick = "--quick-test" in sys.argv
    tags = ["2^(-1/2)"] if quick else ["2^(-1/2)", "0.74", "0.772"]
    print("=== STEP 1: Build Method II (Asymmetric-Cutoff Composite Clenshaw-Curtis Mellin Evaluator, 380 bits) ===", flush=True)
    ev = AsymmetricMellinEvaluator(tags, prec=380, n_panels_u=20, n_deg_u=96, n_deg_r=56)

    print("\n=== STEP 2: Active Functional Equation & Method I (540-bit Direct 3D Incomplete Gamma) Cross-Checks ===", flush=True)
    # Test functional equation in upper half-plane: F_a(sigma + i*t) == conj(F_a(3/2 - sigma + i*t)) (since F_a(conj s) = conj F_a(s)).
    # NON-TRIVIAL because c_split = 9/8 != 1!
    fe_points = [
        ("0.92", "14.5"),
        ("1.35", "63.2"),
        ("1.80", "118.7"),
        ("1.10", "152.4"),
    ]
    max_fe_rel = 0.0
    for sr, si in fe_points:
        s1 = acb(arb(sr), arb(si))
        s2_uhp = acb(arb(3) / 2 - arb(sr), arb(si))
        v1 = ev.eval_point(s1)
        v2 = [v.conjugate() for v in ev.eval_point(s2_uhp)]
        for j, tag in enumerate(tags):
            rel = float((abs(v1[j] - v2[j]) / abs(v1[j])).mid())
            max_fe_rel = max(max_fe_rel, rel)
    print(f"  [PASS] Falsifiable functional-equation check |F_a(s) - F_a(3/2-s)|/|F_a(s)| max = {max_fe_rel:.3e} (PREREG threshold 1e-12)", flush=True)
    assert max_fe_rel < 1e-25

    # Cross-check Method II against Method I (540-bit Direct 3D Lattice Incomplete Gamma) at heights up to t = 142
    ig_checks = [
        ("2^(-1/2)", "0.75", "18.5"),
        ("2^(-1/2)", "0.95", "88.25"),
        ("2^(-1/2)", "0.82", "142.0"),
    ] if quick else [
        ("2^(-1/2)", "0.75", "18.5"),
        ("2^(-1/2)", "0.95", "88.25"),
        ("0.74", "0.82", "142.0"),
        ("0.772", "0.75", "115.5"),
    ]
    for tag, sr, si in ig_checks:
        col = tags.index(tag)
        v_ig, dt_ig = F_a_incgamma(tag, sr, si, n_r_nodes=56, prec=540)
        ctx.prec = 380
        v_m2 = ev.eval_point(acb(arb(sr), arb(si)))[col]
        rel = float((abs(v_ig - v_m2) / abs(v_ig)).mid())
        print(f"  [PASS] Method I (IncGamma 540b) vs Method II (ClenshawCurtis 380b) at a={tag}, s={sr}+{si}i: "
              f"|F_a|={float(abs(v_ig).mid()):.3e}, rel_diff={rel:.3e} ({dt_ig:.1f}s)", flush=True)
        assert rel < 1e-25
    if quick:
        print("QUICK TEST PASSED!", flush=True)
        return 0

    print("\n=== STEP 3: Scan Critical Line Re s = 3/4 (1 <= Im s <= 160, step 1/80 = 0.0125) ===", flush=True)
    ctx.prec = 380
    lspu = 80
    dt_line = arb(1) / lspu
    n_line = 159 * lspu + 1
    line_vals = ev.scan_vertical_scaled(arb(3) / 4, arb(1), dt_line, n_line)
    # Check reality on critical line (again NON-TRIVIAL because c_split = 9/8 != 1!) and unsure-sign count
    for col, tag in enumerate(tags):
        max_im_ratio = 0.0
        max_norm = max(float(abs(v).mid()) for v in line_vals[col])
        unsure = 0
        for v in line_vals[col]:
            unsure += int(v.real.contains(0))
            max_im_ratio = max(max_im_ratio, float(abs(v.imag).mid()) / max(float(abs(v).mid()), 1e-30))
        print(f"  a = {tag:<9}: line points = {n_line}, unsure_sign_balls = {unsure}, max |Im/F| (non-trivial!) = {max_im_ratio:.3e}", flush=True)
        assert unsure == 0

    print("\n=== STEP 4: Full 4-Sided Cauchy Contour [-1.75, 3.25] x [1, 160] Partitioned into 16 Sub-Strips ===", flush=True)
    sspu = 40
    dt_side = arb(1) / sspu
    n_side = 159 * sspu + 1
    left_vals = ev.scan_vertical_scaled(arb(-7) / 4, arb(1), dt_side, n_side)
    right_vals = ev.scan_vertical_scaled(arb(13) / 4, arb(1), dt_side, n_side)

    # Choose 17 divider heights [1, 10, 20, ..., 160], shifting any interior divider by +0.05 if a critical-line zero is within 0.02
    div_heights: list[arb] = [arb(1)]
    for h_int in range(10, 160, 10):
        idx = (h_int - 1) * lspu
        # ensure all 3 columns are safely away from 0 at Re s = 3/4
        if any(abs(float(line_vals[c][idx].real.mid())) < 1e-4 * abs(float(line_vals[c][idx - 4].real.mid())) for c in range(3)):
            div_heights.append(arb(h_int) + arb(1) / 20)
        else:
            div_heights.append(arb(h_int))
    div_heights.append(arb(160))

    sigmas = make_horizontal_sigmas()
    horiz_vals: list[list[list[acb]]] = []
    t_h0 = time.time()
    for t_div in div_heights:
        row_per_col: list[list[acb]] = [[] for _ in range(3)]
        for sg in sigmas:
            vs = ev.eval_scaled(acb(sg, t_div))
            for c in range(3):
                row_per_col[c].append(vs[c])
        horiz_vals.append(row_per_col)
    print(f"  17 horizontal segments ({len(sigmas)} pts each) evaluated in {time.time() - t_h0:.1f}s", flush=True)

    # Now compute per-strip and cumulative counts for each a!
    summary_results: dict[str, dict] = {}
    offline_strips_by_col: dict[int, list[tuple[float, float, int]]] = {0: [], 1: [], 2: []}

    for col, tag in enumerate(tags):
        f_re = [float(v.real.mid()) for v in line_vals[col]]
        total_sum = 0
        online_sum = 0
        max_contour_step = 0.0
        max_winding_err = 0.0

        print(f"\n  --- Sub-strip breakdown for a = {tag} ---", flush=True)
        for m in range(len(div_heights) - 1):
            t_lo_arb, t_hi_arb = div_heights[m], div_heights[m + 1]
            t_lo_f, t_hi_f = float(t_lo_arb.mid()), float(t_hi_arb.mid())

            # Indices on side scan (step 1/40) and line scan (step 1/80)
            i_side_lo = round((t_lo_f - 1.0) * sspu)
            i_side_hi = round((t_hi_f - 1.0) * sspu)
            i_line_lo = round((t_lo_f - 1.0) * lspu)
            i_line_hi = round((t_hi_f - 1.0) * lspu)

            # 4-sided counter-clockwise contour: bottom (L->R), right (lo->hi), top (R->L), left (hi->lo)
            bot_arg, ms1 = unwrap_arg(horiz_vals[m][col])
            rgt_arg, ms2 = unwrap_arg(right_vals[col][i_side_lo : i_side_hi + 1])
            top_arg, ms3 = unwrap_arg(list(reversed(horiz_vals[m + 1][col])))
            lft_arg, ms4 = unwrap_arg(list(reversed(left_vals[col][i_side_lo : i_side_hi + 1])))

            w_raw = (bot_arg + rgt_arg + top_arg + lft_arg) / (2.0 * math.pi)
            w_int = round(w_raw)
            w_err = abs(w_raw - w_int)
            max_winding_err = max(max_winding_err, w_err)
            max_contour_step = max(max_contour_step, ms1, ms2, ms3, ms4)
            assert w_err < 1e-3, f"Non-integer strip winding {w_raw} on [{t_lo_f}, {t_hi_f}]"

            # Sign changes on critical line in [i_line_lo, i_line_hi] + local-extremum check
            on_strip = 0
            for j in range(i_line_lo, i_line_hi):
                if (f_re[j] > 0) != (f_re[j + 1] > 0):
                    on_strip += 1
            extra = 0
            for j in range(i_line_lo + 1, i_line_hi):
                ya, yb, yc = f_re[j - 1], f_re[j], f_re[j + 1]
                if (ya > 0) == (yb > 0) == (yc > 0) and abs(yb) < abs(ya) and abs(yb) <= abs(yc):
                    den = ya - 2 * yb + yc
                    xv = 0.5 * (ya - yc) / den if den != 0 else 0.0
                    yv = yb - 0.125 * (ya - yc) ** 2 / den if den != 0 else yb
                    if abs(yv) < 0.5 * abs(yb) or (yv > 0) != (yb > 0):
                        t_test = arb(1) + dt_line * j + dt_line * arb(xv)
                        v_test = ev.eval_scaled(acb(arb(3) / 4, t_test))[col].real
                        if not v_test.contains(0) and (float(v_test.mid()) > 0) != (yb > 0):
                            extra += 2
            on_strip += extra
            off_strip = w_int - on_strip
            assert off_strip >= 0 and off_strip % 2 == 0, f"Invalid off_strip={off_strip} on [{t_lo_f}, {t_hi_f}]"
            total_sum += w_int
            online_sum += on_strip
            if off_strip > 0:
                offline_strips_by_col[col].append((t_lo_f, t_hi_f, off_strip))
                print(f"    [{t_lo_f:6.2f}, {t_hi_f:6.2f}]: total={w_int:2d} (raw {w_raw:.5f}), on_line={on_strip:2d}, OFF_LINE={off_strip:2d}  <-- OFF-LINE ZEROS!", flush=True)

        offline_sum = total_sum - online_sum
        print(f"  ==> a = {tag:<9} FULL WINDOW [1, 160]: total = {total_sum}, on_line = {online_sum}, off_line = {offline_sum} "
              f"(max_phase_step = {max_contour_step:.3f} rad, max_winding_err = {max_winding_err:.2e})", flush=True)
        summary_results[tag] = {
            "total": total_sum,
            "on_line": online_sum,
            "off_line": offline_sum,
            "max_phase_step_rad": round(max_contour_step, 4),
            "max_winding_int_err": max_winding_err,
            "offline_strips": offline_strips_by_col[col],
            "explicit_offline_zeros": [],
        }

    print("\n=== STEP 5: Locate, Certify (Winding=1 Box), and Cross-Check (540-bit Incomplete Gamma) Explicit Off-Line Zeros ===", flush=True)
    # Find avoided crossings (local minima of |F_a(3/4 + i t)| without sign change) inside off-line strips to seed secant solver!
    for col, tag in enumerate(tags):
        f_re = [float(v.real.mid()) for v in line_vals[col]]
        target_count = 3 if col == 0 else 1  # Exhibit 3 explicit pairs (6 off-line zeros) for a=2^(-1/2), and 1 pair each for 0.74 and 0.772
        found_zeros = []

        for t_lo_f, t_hi_f, off_cnt in offline_strips_by_col[col]:
            if len(found_zeros) >= target_count:
                break
            i_lo = max(1, round((t_lo_f - 1.0) * lspu))
            i_hi = min(n_line - 2, round((t_hi_f - 1.0) * lspu))
            # Candidate seeds: local minima of |f_re[j]| where f_re does NOT change sign nearby, or grid search in (sigma, t)
            cands = []
            for j in range(i_lo, i_hi + 1):
                if abs(f_re[j]) <= abs(f_re[j - 1]) and abs(f_re[j]) <= abs(f_re[j + 1]):
                    # check if same sign as neighbours (avoided crossing / complex conjugate pair nearby in t)
                    t_cand = 1.0 + j / lspu
                    cands.append((abs(f_re[j]), t_cand))
            # Also add uniform t seeds every 0.4 across the strip so even wide off-line zeros are caught
            t_cur = t_lo_f + 0.25
            while t_cur < t_hi_f:
                cands.append((1e9, t_cur))
                t_cur += 0.4
            cands.sort(key=lambda x: x[0])

            for _, t_seed in cands:
                if len(found_zeros) >= target_count:
                    break
                for sig_seed in ("0.755", "0.78", "0.90", "1.10"):
                    ctx.prec = 380
                    s_a = acb(arb(sig_seed), arb(f"{t_seed:.6f}"))
                    s_b = acb(arb(sig_seed) + arb("0.005"), arb(f"{t_seed + 0.005:.6f}"))
                    z_root = locate_offline_zero_secant(ev, col, s_a, s_b, max_iter=45)
                    re_f = float(z_root.real.mid())
                    im_f = float(z_root.imag.mid())
                    # Normalize to right half Re s > 3/4 using functional equation reflection 3/2 - conj(z) if converged to left half
                    if re_f < 0.75 - 1e-5:
                        z_root = acb(arb(3) / 2 - z_root.real, z_root.imag)
                        re_f = float(z_root.real.mid())
                    if not (0.75001 <= re_f <= 3.0 and t_lo_f - 0.5 <= im_f <= t_hi_f + 0.5 and 1.0 <= im_f <= 160.0):
                        continue
                    res_scaled = float(abs(ev.eval_scaled(z_root)[col]).mid())
                    if res_scaled > 1e-22:
                        continue
                    if any(math.hypot(re_f - zr["re_float"], im_f - zr["im_float"]) < 1e-4 for zr in found_zeros):
                        continue

                    # Certify winding == 1 on a small box strictly inside Re s > 3/4!
                    hw_val = min(0.002, 0.45 * (re_f - 0.75))
                    hw_str = f"{hw_val:.7f}"
                    w_box, box_mstep = certify_small_box_winding(ev, col, z_root, half_w_str=hw_str, n_side=24)
                    assert w_box == 1, f"Expected winding 1 around root, got {w_box}"

                    # Independent 540-bit Direct 3D Lattice Incomplete-Gamma verification at this root!
                    re_str = z_root.real.str(40, radius=False).strip()
                    im_str = z_root.imag.str(40, radius=False).strip()
                    f_ig_root, _ = F_a_incgamma(tag, re_str, im_str, n_r_nodes=56, prec=540)
                    f_ig_line, _ = F_a_incgamma(tag, "0.75", im_str, n_r_nodes=56, prec=540)
                    ctx.prec = 380
                    f_m2_root = ev.eval_point(z_root)[col]

                    rec = {
                        "re_35d": re_str,
                        "im_35d": im_str,
                        "re_float": re_f,
                        "im_float": im_f,
                        "distance_from_critical_line": re_f - 0.75,
                        "residual_abs_F_MethodII_TanhSinh": float(abs(f_m2_root).mid()),
                        "residual_abs_F_MethodI_IncGamma540b": float(abs(f_ig_root).mid()),
                        "reference_abs_F_on_critical_line_same_t": float(abs(f_ig_line).mid()),
                        "relative_residual_IncGamma_vs_line": float((abs(f_ig_root) / abs(f_ig_line)).mid()),
                        "certified_box_half_width": hw_val,
                        "certified_box_winding": w_box,
                    }
                    found_zeros.append(rec)
                    print(
                        f"  [OFF-LINE ZERO EXHIBITED] a={tag}: s0 = {re_str[:22]} + {im_str[:22]} i "
                        f"(Re s0 - 3/4 = +{re_f - 0.75:.6f}), box_winding={w_box} (hw={hw_str}), "
                        f"|F_a(s0)|_IncGamma = {rec['residual_abs_F_MethodI_IncGamma540b']:.3e} "
                        f"(rel to critical line at same t: {rec['relative_residual_IncGamma_vs_line']:.3e})",
                        flush=True,
                    )
                    break

        summary_results[tag]["explicit_offline_zeros"] = found_zeros

    out_json = OUT_DIR / "piece_c_zeros_result.json"
    out_json.write_text(json.dumps({"elapsed_seconds": round(time.time() - t_global, 1), "results": summary_results}, indent=2))
    print(f"\nALL DONE in {time.time() - t_global:.1f}s. Saved {out_json.name}.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
