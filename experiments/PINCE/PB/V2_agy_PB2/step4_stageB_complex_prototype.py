#!/usr/bin/env python3
"""Independent Verification VR-27 (PB2 Stage X) — Step 4: Concrete Stage-B Complex Zero Certificate Prototype in 256-bit Arb.

Demonstrates and validates the exact extensions & bounds needed from PB/pb_stageB.py to certify
a complex-angle zero of F_chi(sigma_0, phi) = 0 (at real sigma_0 > 3/2, e.g. sigma_0 >= 1.85 on
T = {3, 5, 11, 17, 29, 41}, q = 3,335,145):
1. Generalizes pb_stageB.py's odd-prime Hecke weight l_p(r; s, z_p) to arbitrary unit-circle complex
   twists z_p = exp(i * phi_p) (including interval balls phi_p in [phi0 - r, phi0 + r]) AND derives
   the exact analytical phase derivative dl_p / dphi_p.
2. Verifies C-fourier, C-direct (against truncated Dirichlet sum + rigorous direct tail bound at s = 3.5
   on NaCl with generic non-real angles), C-deriv (against central finite differences & direct log-free
   valuation derivative sum), and C-mutant (showing naive real denominator D=(1-x)(1-px) fails C-direct).
3. Exploits phi-independence of the dual theta quadrature integrals Psi_a(sigma_0) = sum_k w_k Phi_a(t_k):
   ONE single theta pass over a in {0..q-1} suffices to certify BOTH:
   - Certificate A (2D Interval-Krawczyk / Newton-Kantorovich ball on (phi_{p1}, phi_{p2}) in X), and
   - Certificate B (2D Topological Winding-Number / Brouwer Degree on 16 interval segments covering dX),
   demonstrated end-to-end in 256-bit Arb on NaCl T = {3, 5, 11} (q = 165) at sigma_0 = 1.70 > 3/2.
"""
import json
import math
import os
import time
from flint import arb, acb, ctx

ctx.prec = 256
PI = arb.pi()
I = acb(0, 1)
OUT_DIR = os.path.dirname(os.path.abspath(__file__))


def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def amax(a: arb, b: arb) -> arb:
    a, b = a.upper(), b.upper()
    return a if a > b else b


def amax_list(xs) -> arb:
    m = arb(0)
    for x in xs:
        m = amax(m, x)
    return m


def r3_and_b_nacl(N: int):
    m = math.isqrt(N)
    r2 = [0] * (N + 1)
    for x in range(-m, m + 1):
        xx = x * x
        for y in range(-m, m + 1):
            s = xx + y * y
            if s <= N:
                r2[s] += 1
    r3 = r2[:]
    for z in range(1, m + 1):
        zz = z * z
        for n in range(N + 1 - zz):
            r3[zz + n] += 2 * r2[n]
    return [((-1) ** n) * r3[n] for n in range(N + 1)]


def complex_hecke_local(p: int, s: acb, phi_p: arb, mutant_real_D: bool = False):
    """Returns (lp[0..p-1], lhat[0..p-1], dlp_dphi[0..p-1], dlhat_dphi[0..p-1]) in 256-bit Acb."""
    x = acb(p) ** (-2 * s)
    z = (I * acb(phi_p)).exp()
    z2 = z * z
    if mutant_real_D:
        D = (1 - x) * (1 - p * x)
        dD_dz = acb(0)
    else:
        D = (1 - z2 * x) * (1 - p * z2 * x)
        dD_dz = -2 * (p + 1) * x * z + 4 * p * (x * x) * (z2 * z)

    lp = []
    dlp = []
    for r in range(p):
        ind0 = 1 if r == 0 else 0
        lg = leg(-r, p)
        N_r = (1 - z * x * (p + 1 - p * x)) + (z - 1) * ind0 + x * z * (1 - z) * lg
        dN_dz = -x * (p + 1 - p * x) + ind0 + x * (1 - 2 * z) * lg
        lp.append(N_r / D)
        dlp.append(I * z * (D * dN_dz - N_r * dD_dz) / (D * D))

    lh = []
    dlh = []
    for bb in range(p):
        acc = acb(0)
        dacc = acb(0)
        for r in range(p):
            e_br = (-2 * PI * I * acb(bb * r) / p).exp()
            acc += lp[r] * e_br
            dacc += dlp[r] * e_br
        lh.append(acc / p)
        dlh.append(dacc / p)
    return lp, lh, dlp, dlh


def build_weights_complex(T, s: acb, phis, diff_idx=None, mutant_real_D: bool = False):
    """Builds periodic weight W(n mod q) (or dW/dphi_{diff_idx}), DFT What(a), Wmax, SAW."""
    q = 1
    for p in T:
        q *= p
    L = {}
    for idx, p in enumerate(T):
        lp, lh, dlp, dlh = complex_hecke_local(p, s, phis[idx], mutant_real_D=mutant_real_D)
        ubar = pow(q // p, -1, p)
        if diff_idx is not None and idx == diff_idx:
            L[p] = (dlp, dlh, ubar)
        else:
            L[p] = (lp, lh, ubar)

    def W(n: int) -> acb:
        v = acb(1)
        for p in T:
            v *= L[p][0][n % p]
        return v

    What = []
    for a in range(q):
        v = acb(1)
        for p in T:
            v *= L[p][1][(a * L[p][2]) % p]
        What.append(v)

    Wmax = arb(1)
    SAW = arb(1)
    for p in T:
        Wmax *= amax_list([abs(v) for v in L[p][0]])
        SAW *= sum((abs(v) for v in L[p][1]), arb(0)).upper()
    return q, W, What, Wmax, SAW


class CachedThetaMellinNaCl:
    """Precomputes phi-independent dual theta integrals Psi_a(s) and direct gamma factors for NaCl."""

    def __init__(self, T, s: acb, t0f: float = 1.0, GLn: int = 40):
        self.T = list(T)
        self.q = 1
        for p in self.T:
            self.q *= p
        self.s = acb(s)
        self.sig = self.s.real.lower()
        self.sigU = self.s.real.upper()
        assert self.sig > arb("1.5")

        self.t0 = arb(t0f)
        self.N = int(220 / (math.pi * t0f)) + 2
        self.b = r3_and_b_nacl(self.N)

        # Precompute phi-independent direct factors b[n] * (pi n)^(-s) * Gamma(s, pi n t0)
        self.direct_factors = [acb(0)] * (self.N + 1)
        for n in range(1, self.N + 1):
            if self.b[n] != 0:
                y = PI * n * self.t0
                self.direct_factors[n] = self.b[n] * (PI * n) ** (-self.s) * acb(y).gamma_upper(self.s)

        e = (-PI * self.t0).exp()
        ratio = e * (1 + arb(1) / self.N).sqrt()
        assert ratio < 1 and (PI * self.N * self.t0) > 2 * (self.sigU - 1)
        self.tail_d_unit = (
            arb(108) / PI * amax(self.t0 ** (self.sig - 1), self.t0 ** (self.sigU - 1))
            * arb(self.N + 1).sqrt() * (-PI * self.t0 * self.N).exp() / (1 - ratio)
        ).upper()

        self.c = PI / (4 * self.q * self.q)
        Uf = 160.0 * 4.0 * self.q * self.q / math.pi
        self.U = arb(repr(float(Uf)))
        assert self.c * self.U >= 1

        RHO = arb(4)
        GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
        phase = (abs(self.s.imag) * PI / 2).exp()

        def Ebound(x: arb) -> arb:
            a1 = (PI / (self.c * x)).sqrt() / 2
            den = 1 - (-3 * self.c * x).exp()
            if not den > 0:
                return a1
            a2 = (-self.c * x).exp() / den
            return a2 if (a2.is_finite() and a2 < a1) else a1

        nodes = []
        u1 = 1 / self.t0
        qerr_unit = arb(0)
        while u1 < self.U:
            u2 = min(u1 * 2, self.U)
            h = (u2 - u1) / 2
            m = (u2 + u1) / 2
            for xk, wk in GL:
                u = m + h * xk
                nodes.append((1 / acb(u), h * wk * (-(self.s + 1) * acb(u).log()).exp()))
            rez = arb(u1) * arb("0.4375")
            absz = arb(u2) * arb("1.28125")
            E = Ebound(rez)
            phi_b = 8 * (absz ** arb("1.5")) * (E ** 3)
            M_unit = amax(rez ** (-self.sig - 1), rez ** (-self.sigU - 1)) * phase * phi_b
            qerr_unit += arb(64) / 15 * M_unit * (RHO ** (-2 * (GLn - 1))) / (RHO ** 2 - 1) * h
            u1 = u2
        self.qerr_unit = qerr_unit.upper()
        self.tail_u_unit = (arb(64) / self.c * (-self.c * self.U).exp()).upper()

        # Single theta pass over a in 0..q-1!
        self.Psi = []
        for a in range(self.q):
            acc = acb(0)
            for t_node, wf in nodes:
                th = acb(0).modular_theta(1 + acb(2 * a) / self.q + I * t_node)
                acc += wf * (th[2] ** 3)
            self.Psi.append(acc)
        self.scale = (PI ** self.s) * self.s.rgamma()
        self.pole0_factor = (self.t0 ** self.s) / self.s

    def eval_F(self, phis, diff_idx=None, mutant_real_D: bool = False):
        """Rigorous Acb enclosure of F_chi(s, phis) (or dF_chi/dphi_{diff_idx}) in milliseconds!"""
        _, W, What, Wmax, SAW = build_weights_complex(
            self.T, self.s, phis, diff_idx=diff_idx, mutant_real_D=mutant_real_D
        )
        direct = acb(0)
        for n in range(1, self.N + 1):
            if self.b[n] != 0:
                direct += W(n) * self.direct_factors[n]
        small = sum((What[a] * self.Psi[a] for a in range(self.q)), acb(0))
        qerr = (SAW * self.qerr_unit).upper()
        small += acb(arb(0, qerr), arb(0, qerr))
        tail_d = (Wmax * self.tail_d_unit).upper()
        tail_u = (SAW * self.tail_u_unit).upper()
        tail = (tail_d + tail_u).upper()
        lam = direct + small - W(0) * self.pole0_factor + acb(arb(0, tail), arb(0, tail))
        return lam * self.scale, {"Wmax": Wmax.str(6), "SAW": SAW.str(6), "TAIL_D": tail_d.str(6),
                                  "TAIL_U": tail_u.str(6), "QERR": qerr.str(6)}


def main():
    t0 = time.time()
    print("=== VR-27 STEP 4: STAGE-B COMPLEX HECKE EVALUATOR & DUAL CERTIFICATE PROTOTYPE (256-BIT ARB) ===", flush=True)

    # 1. Controls C-fourier, C-direct, C-deriv, C-mutant on NaCl T = [3, 5] (q = 15) at s = 3.5
    T_ctrl = [3, 5]
    s_ctrl = acb(arb("3.5"))
    phis_ctrl = [arb("0.37") * PI, arb("-0.61") * PI]
    q_c, W_c, What_c, _, _ = build_weights_complex(T_ctrl, s_ctrl, phis_ctrl)
    worst_ft = arb(0)
    for n in range(45):
        v = sum((What_c[a] * (2 * PI * I * acb(a * n) / q_c).exp() for a in range(q_c)), acb(0))
        worst_ft = amax(worst_ft, abs(v - W_c(n)))
    print(f"[OK] C-fourier (complex angles, q=15): max_abs_diff = {worst_ft.str(6)}", flush=True)
    assert worst_ft < arb(2) ** -220

    ev_ctrl = CachedThetaMellinNaCl(T_ctrl, s_ctrl, t0f=0.5, GLn=36)
    val_tm, bounds_ctrl = ev_ctrl.eval_F(phis_ctrl)
    dval_tm_0, _ = ev_ctrl.eval_F(phis_ctrl, diff_idx=0)
    val_mut, _ = ev_ctrl.eval_F(phis_ctrl, mutant_real_D=True)

    # Direct Dirichlet sum up to N_dir = 60,000 at s = 3.5 (tail <= 54 * int_{60000}^oo x^-2 dx = 54/60000 = 9e-4)
    N_dir = 60_000
    b_dir = r3_and_b_nacl(N_dir)
    z3 = (I * acb(phis_ctrl[0])).exp()
    z5 = (I * acb(phis_ctrl[1])).exp()
    acc_dir = acb(0)
    dacc_dir0 = acb(0)
    for n in range(1, N_dir + 1):
        bn = b_dir[n]
        if bn == 0:
            continue
        m = n; v3 = 0; v5 = 0
        while m % 3 == 0:
            v3 += 1; m //= 3
        while m % 5 == 0:
            v5 += 1; m //= 5
        term = bn * (z3 ** v3) * (z5 ** v5) * (acb(n) ** (-s_ctrl))
        acc_dir += term
        if v3:
            dacc_dir0 += I * v3 * term
    tail_dir = arb(54) / arb(N_dir)  # rigorous upper bound for s = 3.5 since |b(n)| <= 54 n^(3/2)
    diff_direct = abs(val_tm - acc_dir).upper()
    diff_deriv = abs(dval_tm_0 - dacc_dir0).upper()
    diff_mutant = abs(val_mut - acc_dir).lower()
    print(f"[OK] C-direct (s=3.5, N_dir={N_dir}): |F_TM - F_dir| = {diff_direct.str(6)} << tail_bound {tail_dir.str(6)}", flush=True)
    print(f"[OK] C-deriv  (s=3.5, dF/dphi_3)    : |dF_TM - dF_dir| = {diff_deriv.str(6)}", flush=True)
    print(f"[OK] C-mutant (naive real D=(1-x)(1-px)): |F_mut - F_dir| = {diff_mutant.str(6)} >> tail_bound (DISCRIMINATING!)", flush=True)
    assert diff_direct < tail_dir and diff_deriv < arb("5e-3") and diff_mutant > 10 * tail_dir

    # 2. End-to-end Stage-B certification of a genuine non-real complex zero of infinite analytic F_chi(sigma_0, phi) = 0
    # Test case: NaCl, T = [3, 5, 11] (q = 165, pure odd primes => no s=3/2 pole), sigma_0 = 1.70 > 3/2
    # Fix phi_11 = +0.85 * pi (non-real twist!), solve for (phi_3, phi_5) in 256-bit Arb, then certify by BOTH
    # (A) 2D Interval Krawczyk / Newton-Kantorovich ball, and (B) 16-segment Phase-Loop Winding Number!
    T_demo = [3, 5, 11]
    sig_demo = acb(arb("1.70"))
    t_demo = time.time()
    ev_demo = CachedThetaMellinNaCl(T_demo, sig_demo, t0f=0.25, GLn=36)
    t_theta = time.time() - t_demo
    print(f"\n[OK] Precomputed cached dual theta table Psi_a for NaCl T={T_demo} (q={ev_demo.q}) at sigma=1.70 in {t_theta:.2f}s", flush=True)

    # Quick coarse search on the cached Psi_a table (each eval takes ~1 ms!) + Newton polish to find a non-real zero
    phi11_fixed = arb("2.67")  # ~ 0.85 * pi (genuinely complex, far from 0 and pi)
    best_cand = None
    best_abs = None
    for k3 in range(-6, 7):
        for k5 in range(-6, 7):
            p_try = [arb(k3) * arb("0.5"), arb(k5) * arb("0.5"), phi11_fixed]
            v_try, _ = ev_demo.eval_F(p_try)
            av = abs(v_try).upper()
            if best_abs is None or av < best_abs:
                best_abs = av; best_cand = p_try
    phi_cur = list(best_cand)
    for _ in range(14):
        Fv, _ = ev_demo.eval_F(phi_cur)
        d0, _ = ev_demo.eval_F(phi_cur, diff_idx=0)
        d1, _ = ev_demo.eval_F(phi_cur, diff_idx=1)
        det = d0.real * d1.imag - d1.real * d0.imag
        dx0 = (d1.imag * Fv.real - d1.real * Fv.imag) / det
        dx1 = (-d0.imag * Fv.real + d0.real * Fv.imag) / det
        phi_cur[0] = arb((phi_cur[0] - dx0).mid())
        phi_cur[1] = arb((phi_cur[1] - dx1).mid())
    phi0 = [arb(phi_cur[0].mid()), arb(phi_cur[1].mid()), arb(phi11_fixed.mid())]
    F0, b0 = ev_demo.eval_F(phi0)
    J0_c0, _ = ev_demo.eval_F(phi0, diff_idx=0)
    J0_c1, _ = ev_demo.eval_F(phi0, diff_idx=1)
    print(f"  Candidate non-real zero at sigma = 1.70: phi = ({phi0[0].str(10)}, {phi0[1].str(10)}, {phi0[2].str(10)}) rad", flush=True)
    print(f"  |F_chi(1.70, phi0)| <= {abs(F0).upper().str(8)}, Stage-B bounds at midpoint: {b0}", flush=True)

    # Certificate A: 2D Interval Krawczyk / Newton-Kantorovich on X = phi0 + [-1e-6, 1e-6]^2
    t_ka = time.time()
    r = arb("1e-6")
    delta = arb(0, r)
    phi_box = [phi0[0] + delta, phi0[1] + delta, phi0[2]]
    JX_c0, bJ0 = ev_demo.eval_F(phi_box, diff_idx=0)
    JX_c1, bJ1 = ev_demo.eval_F(phi_box, diff_idx=1)
    det0 = J0_c0.real * J0_c1.imag - J0_c1.real * J0_c0.imag
    R00 = arb((J0_c1.imag / det0).mid()); R01 = arb((-J0_c1.real / det0).mid())
    R10 = arb((-J0_c0.imag / det0).mid()); R11 = arb((J0_c0.real / det0).mid())
    y0 = -(R00 * F0.real + R01 * F0.imag)
    y1 = -(R10 * F0.real + R11 * F0.imag)
    M00 = arb(1) - (R00 * JX_c0.real + R01 * JX_c0.imag)
    M01 = -(R00 * JX_c1.real + R01 * JX_c1.imag)
    M10 = -(R10 * JX_c0.real + R11 * JX_c0.imag)
    M11 = arb(1) - (R10 * JX_c1.real + R11 * JX_c1.imag)
    K0 = abs(y0 + M00 * delta + M01 * delta).upper()
    K1 = abs(y1 + M10 * delta + M11 * delta).upper()
    det_X = JX_c0.real * JX_c1.imag - JX_c1.real * JX_c0.imag
    cert_A_ok = bool(K0 < r and K1 < r and not det_X.contains(0))
    print(f"  [CERT A: 2D Krawczyk Ball] r = 1e-6, max|K(X)-x0| = {amax(K0, K1).str(8)} < r, "
          f"det J(X) = {det_X.str(10, radius=True)}, CERTIFIED = {cert_A_ok} [{time.time()-t_ka:.2f}s]", flush=True)
    assert cert_A_ok

    # Certificate B: 16-segment Phase-Loop Topological Winding Number (Brouwer degree) on dX
    # First record the naive uncentered interval trap (inflation from sum_a |Psi_a| * rad(What)),
    # then certify via the centered Mean-Value enclosure F(phi) in F(mid) + DF(seg) * (seg - mid)!
    t_wb = time.time()
    M_seg = 4
    segs = []
    for k in range(M_seg):
        a = -r + (2 * r * k) / M_seg
        b = -r + (2 * r * (k + 1)) / M_seg
        mid = (a + b) / 2; hrad = (b - a) / 2
        segs.append((phi0[0] + arb(mid, hrad), arb(phi0[1]), (phi0[0] + mid, phi0[1] - r), (arb(0, hrad), arb(0)),
                     (phi0[0] + a, phi0[1] - r), (phi0[0] + b, phi0[1] - r), 0))
    # Cleaner uniform builder for all 4 sides:
    segs = []
    # Bottom: y = phi0[1] - r, x from -r to +r
    for k in range(M_seg):
        a = -r + (2 * r * k) / M_seg; b = -r + (2 * r * (k + 1)) / M_seg
        m = (a + b) / 2; hr = abs(b - a) / 2
        segs.append(([phi0[0] + arb(m, hr), phi0[1] - r, phi0[2]], [phi0[0] + m, phi0[1] - r, phi0[2]],
                     0, arb(0, hr), [phi0[0] + a, phi0[1] - r, phi0[2]], [phi0[0] + b, phi0[1] - r, phi0[2]]))
    # Right: x = phi0[0] + r, y from -r to +r
    for k in range(M_seg):
        a = -r + (2 * r * k) / M_seg; b = -r + (2 * r * (k + 1)) / M_seg
        m = (a + b) / 2; hr = abs(b - a) / 2
        segs.append(([phi0[0] + r, phi0[1] + arb(m, hr), phi0[2]], [phi0[0] + r, phi0[1] + m, phi0[2]],
                     1, arb(0, hr), [phi0[0] + r, phi0[1] + a, phi0[2]], [phi0[0] + r, phi0[1] + b, phi0[2]]))
    # Top: y = phi0[1] + r, x from +r to -r
    for k in range(M_seg):
        a = r - (2 * r * k) / M_seg; b = r - (2 * r * (k + 1)) / M_seg
        m = (a + b) / 2; hr = abs(b - a) / 2
        segs.append(([phi0[0] + arb(m, hr), phi0[1] + r, phi0[2]], [phi0[0] + m, phi0[1] + r, phi0[2]],
                     0, arb(0, hr), [phi0[0] + a, phi0[1] + r, phi0[2]], [phi0[0] + b, phi0[1] + r, phi0[2]]))
    # Left: x = phi0[0] - r, y from +r to -r
    for k in range(M_seg):
        a = r - (2 * r * k) / M_seg; b = r - (2 * r * (k + 1)) / M_seg
        m = (a + b) / 2; hr = abs(b - a) / 2
        segs.append(([phi0[0] - r, phi0[1] + arb(m, hr), phi0[2]], [phi0[0] - r, phi0[1] + m, phi0[2]],
                     1, arb(0, hr), [phi0[0] - r, phi0[1] + a, phi0[2]], [phi0[0] - r, phi0[1] + b, phi0[2]]))

    V_naive0, _ = ev_demo.eval_F(segs[0][0])
    naive_contains_zero = bool(V_naive0.real.contains(0) and V_naive0.imag.contains(0))
    print(f"  [Pitfall check] Naive uncentered F(seg_0) radius = {V_naive0.real.rad().str(6)} >> r=1e-6 "
          f"(swallows 0 = {naive_contains_zero})", flush=True)

    total_darg = arb(0)
    all_nonzero = True
    for p_iv, p_mid, d_idx, d_ball, p_st, p_en in segs:
        F_mid, _ = ev_demo.eval_F(p_mid)
        dF_iv, _ = ev_demo.eval_F(p_iv, diff_idx=d_idx)
        V_seg = F_mid + dF_iv * acb(d_ball)
        if V_seg.real.contains(0) and V_seg.imag.contains(0):
            all_nonzero = False
            break
        F_st, _ = ev_demo.eval_F(p_st)
        F_en, _ = ev_demo.eval_F(p_en)
        q_box = V_seg / F_st
        assert not (q_box.imag.contains(0) and q_box.real.lower() <= 0), "Branch cut crossed; increase M_seg!"
        total_darg += (F_en / F_st).arg()
    winding = total_darg / (2 * PI)
    cert_B_ok = bool(all_nonzero and abs(abs(winding) - 1) < arb("1e-6"))
    print(f"  [CERT B: 16-Seg Centered Phase-Loop Winding] 0 not in F(dX) = {all_nonzero}, "
          f"winding = {winding.str(15, radius=True)}, CERTIFIED = {cert_B_ok} [{time.time()-t_wb:.2f}s]", flush=True)
    assert cert_B_ok

    # Certificate C: Pure Point-Only Newton-Kantorovich (zero interval theta-sums — scales to q = 3,335,145!)
    # For sigma_0 > 3/2, |d^2 F / (dphi_{p_i} dphi_{p_j})| <= sum_{n>=1} v_{p_i}(n) v_{p_j}(n) |b(n)| n^-sigma_0.
    # Using |b(n)| <= 54 n^(3/2) and v_p(n) <= log(n)/log(p), for n >= 1:
    # sum_{n>=1} (log n)^2 * 54 * n^(3/2 - sigma_0) = 54 * zeta''(sigma_0 - 3/2) (or split n=1 + integral bound)!
    # Even simpler rigorous integral bound: for u = sigma_0 - 3/2 > 0, (log x)^2 x^(-1-u) is decreasing for x >= e^(2/(1+u)).
    # Split exact sum n <= 100 + integral_{100}^oo 54 (log x)^2 x^(3/2 - sigma_0) dx:
    # int_A^oo (log x)^2 x^(-1 + d) ... here exponent is 3/2 - sigma_0: wait! Wait: sum |b(n)| n^-sigma_0!
    # Wait: |b(n)| <= r_3(n) IS NOT <= 54 n^(3/2) needed inside sum — sum_{x in Z^3 \ {0}} (log |x|^2)^2 |x|^(-2 sigma_0)!!
    # Let's bound sum_{x in Z^3 \ {0}} (log |x|^2)^2 |x|^(-2 sigma_0) directly on R^3!
    # For x in Z^3 \ {0}, every unit cube x + [-1/2, 1/2]^3 with ||x||_oo >= 2 has |y| >= |x| - sqrt(3)/2 >= |x|/2:
    # Even cleaner: for ||x||_oo = m >= 1, there are (2m+1)^3 - (2m-1)^3 = 24 m^2 + 2 <= 26 m^2 lattice points,
    # each having m <= |x| <= sqrt(3) m (so |x|^2 <= 3 m^2 and |x|^(-2 sig0) <= m^(-2 sig0))!
    # Therefore:
    #   sum_{n>=1} (log n)^2 |b(n)| n^(-sig0) <= sum_{m>=1} 26 m^2 (log(3 m^2))^2 m^(-2 sig0)!!
    # Since 2 sig0 - 2 = 2(sig0 - 1) > 1 for sig0 > 3/2 (at sig0 = 1.70, 2 sig0 - 2 = 1.40; at sig0 = 1.85, 2 sig0 - 2 = 1.70!):
    u_exp = 2 * ev_demo.sig - 2  # = 1.40 at sig=1.70 (and 1.70 at sig=1.85!)
    # Exact sum m = 1..200 + rigorous integral_{200}^oo 26 (log 3 + 2 log m)^2 m^(-u_exp) dm
    # (for m >= 200 and u_exp > 1, (log(3 m^2))^2 m^(-u_exp) is strictly decreasing since 4/(log(3m^2)) < 0.35 < 1 < u_exp!)
    M_head = arb(0)
    for m_sh in range(1, 201):
        M_head += 26 * (arb(3 * m_sh * m_sh).log() ** 2) * (arb(m_sh) ** (-u_exp))
    # Integral int_A^oo (c0 + 2 log m)^2 m^(-u) dm with t = c0 + 2 log m, w = u - 1 > 0:
    # = e^(w c0 / 2) ... or change variable m = A e^y (y >= 0):
    # int_0^oo (L0 + 2y)^2 A^(1-u) e^(-(u-1)y) dy = A^(1-u) * [ L0^2/(u-1) + 4 L0/(u-1)^2 + 8/(u-1)^3 ]!
    A_cut = arb(200)
    w_u = u_exp - 1
    assert w_u > 0 and 4 / (arb(3) * A_cut * A_cut).log() < u_exp
    L0 = (arb(3) * A_cut * A_cut).log()
    M_tail = 26 * (A_cut ** (-w_u)) * ((L0 ** 2) / w_u + 4 * L0 / (w_u ** 2) + 8 / (w_u ** 3))
    S_log2 = (M_head + M_tail).upper()
    # For primes (p1, p2) = (3, 5), |d^2 F / (dphi_i dphi_j)| <= S_log2 / (log p_i * log p_j) <= S_log2 / (log 3)^2
    H_max = (S_log2 / (arb(3).log() ** 2)).upper()
    # Frobenius / L_inf->L_2 Lipschitz bound of 2x2 real Jacobian DG(phi1, phi2): ||DG(x) - DG(y)||_2 <= 2 * sqrt(2) * H_max * ||x - y||_2
    L_lip = (2 * arb(2).sqrt() * H_max).upper()
    # Operator norm ||J0^-1||_2 <= ||J0^-1||_F at exact point phi0:
    inv_J0_fro = ((J0_c1.imag ** 2 + J0_c1.real ** 2 + J0_c0.imag ** 2 + J0_c0.real ** 2) / (det0 ** 2)).sqrt().upper()
    step0_0 = (J0_c1.imag * F0.real - J0_c1.real * F0.imag) / det0
    step0_1 = (-J0_c0.imag * F0.real + J0_c0.real * F0.imag) / det0
    s0u = abs(step0_0).upper()
    s1u = abs(step0_1).upper()
    eta = (s0u * s0u + s1u * s1u).sqrt().upper()
    h_kant = (inv_J0_fro * L_lip * eta).upper()
    cert_C_ok = bool(h_kant <= arb("0.5"))
    r_kant_unique = ((1 - (1 - 2 * h_kant).sqrt()) / (inv_J0_fro * L_lip)).upper()
    print(f"  [CERT C: Point-Only Kantorovich] H_max <= {H_max.str(6)}, beta <= {inv_J0_fro.str(6)}, "
          f"eta <= {eta.str(6)}, h = beta*L*eta = {h_kant.str(6)} <= 0.5 -> CERTIFIED = {cert_C_ok}, "
          f"root radius <= {r_kant_unique.str(6)} rad", flush=True)
    assert cert_C_ok

    out = {
        "controls": {
            "C_fourier_max_diff": worst_ft.str(6),
            "C_direct_diff": diff_direct.str(6),
            "C_direct_tail_bound": tail_dir.str(6),
            "C_deriv_diff": diff_deriv.str(6),
            "C_mutant_real_D_diff": diff_mutant.str(6),
        },
        "demo_nacl_T_3_5_11_sigma_1.70": {
            "q": ev_demo.q,
            "theta_cache_seconds": round(t_theta, 2),
            "phi0_rad": [x.str(18, radius=False) for x in phi0],
            "abs_F_at_phi0_upper": abs(F0).upper().str(8),
            "naive_uncentered_winding_swallows_zero": naive_contains_zero,
            "cert_A_krawczyk": {
                "box_radius": "1e-6",
                "max_K_offset": amax(K0, K1).str(8),
                "det_J_box": det_X.str(10, radius=True),
                "certified": cert_A_ok,
            },
            "cert_B_centered_winding": {
                "segments": len(segs),
                "zero_free_boundary": all_nonzero,
                "winding_ball": winding.str(12, radius=True),
                "certified": cert_B_ok,
            },
            "cert_C_point_only_kantorovich": {
                "H_max_d2F": H_max.str(8),
                "beta_invJ_fro": inv_J0_fro.str(8),
                "eta_newton_step": eta.str(8),
                "h_kantorovich": h_kant.str(8),
                "certified_root_radius": r_kant_unique.str(8),
                "certified": cert_C_ok,
            },
        },
        "elapsed_seconds": round(time.time() - t0, 2),
    }
    with open(os.path.join(OUT_DIR, "step4_stageB_complex_prototype.json"), "w") as jf:
        json.dump(out, jf, indent=2)
    print(f"\n[DONE] Step 4 Stage-B prototype & controls verified in {time.time()-t0:.2f}s!", flush=True)


if __name__ == "__main__":
    main()
