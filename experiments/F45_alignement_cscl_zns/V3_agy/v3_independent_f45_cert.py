#!/usr/bin/env python3
"""Independent V3 Ball-Arithmetic Certifier for F45 Stage B (ZnS full + all 20 boxes + CsCl sub-rectangles).

Verifier: Antigravity / Gemini (2026-12-23), Linux devbox (4 vCPUs, nice -n 19 sequential).
Strict blind order: written and executed BEFORE reading B/out_fine/f45b_results.json or RESULT.md (fine section).
Zero producer code imported or reused. Adapted from our own v2_gemini_2026-12-21/table3_closure/v2_independent_f37e_full.py.

Algorithmic independence from experiments/F45_alignement_cscl_zns/B/f45b_fine.py:
  1. Zero degree-24 Taylor derivative integrals (no lam_coeffs, no acb_series).
  2. Uses exponential substitution v = e^u, t = e^u in the Mellin-theta representation with pure j = 0
     evaluations and exact-key memoization of G1(v) and G2(t).
  3. Uses degree D = 10 Chebyshev-Lobatto polynomial interpolation (x_k = -cos(pi*k/10)) combined with
     the Cauchy-Hermite contour remainder bound:
       |g(w) - P_D(w)| <= M_eff * R * h^(D+1) / (2^(D-1) * (R - h) * prod_{k=0}^D (R - h|x_k|)).
  4. On Re(s) < 1.55 (left edge sigma = 1.55), certifies |Z_X(s)| <= M(sigma_lo, T_max) via the
     Maximum Modulus Principle on compact rectangles [-0.05, 1.55] x [t* - 60, t* + 60] applied to
     F(s) = Z_X(s) * exp((s - s*)^2 / 3) * M0^(-(1.55-s)/1.60) * M1^(-(s+0.05)/1.60), using the exact
     Jacobi functional equation Z_X(s) = 4^(-s) pi^(2s-3/2) (Gamma(3/2-s)/Gamma(s)) Ztilde_X(3/2-s)
     with every boundary factor certified directly in Arb ball arithmetic.
  5. Half-plane certification theorem: if Re((P_D(w) + Ball(0, eps_CH)) / g(0)) > 0 across 16 Taylor-shifted
     subintervals covering [-1, 1], then g never vanishes on [-h, h] and the continuous argument variation
     equals EXACTLY Arg(g(0)/g(-h)) + Arg(g(+h)/g(0)) with zero truncation error leaking into the winding.
"""
import datetime
from fractions import Fraction as Fr
import json
import math
import os
import re
import sys
import time

from flint import arb, acb, ctx
import mpmath as mp

WT = "/home/antigravity/wt_v3_crosscheck"
XOUT = os.path.join(WT, "experiments/F45_alignement_cscl_zns/X/x_output.txt")
V3_DIR = os.path.join(WT, "experiments/F45_alignement_cscl_zns/V3_agy")

DEG = 10  # even, so x_{DEG/2} = 0 is an exact Chebyshev-Lobatto node
EXTRA_BITS = 70
TOL_GUARD = 35
BOX_HALF = Fr(1, 100)
WIN = {
    "zns":  (Fr("1.55"), Fr("2.20"), Fr(200), Fr(360)),
    "cscl": (Fr("1.55"), Fr("2.31"), Fr(200), Fr(500)),
}

# Exact integer Chebyshev polynomials T_n(x) = sum_k T_COEF[n][k] x^k for n = 0..10
T_COEF = [
    [1],
    [0, 1],
    [-1, 0, 2],
    [0, -3, 0, 4],
    [1, 0, -8, 0, 8],
    [0, 5, 0, -20, 0, 16],
    [-1, 0, 18, 0, -48, 0, 32],
    [0, -7, 0, 56, 0, -112, 0, 64],
    [1, 0, -32, 0, 160, 0, -256, 0, 128],
    [0, 9, 0, -120, 0, 432, 0, -576, 0, 256],
    [-1, 0, 50, 0, -400, 0, 1120, 0, -1280, 0, 512],
]


def fr_to_arb(f: Fr) -> arb:
    return arb(f.numerator) / arb(f.denominator)


def bkey(z: acb):
    return (
        z.real.mid().man_exp(),
        z.real.rad().man_exp(),
        z.imag.mid().man_exp(),
        z.imag.rad().man_exp(),
    )


def parse_stage_x_zeros():
    z = {"cscl": [], "zns": []}
    cur = None
    for line in open(XOUT):
        m = re.match(r"== (cscl|zns) ", line)
        if m:
            cur = m.group(1)
        m = re.match(r"\s+zero ([0-9.]+) \+ ([0-9.]+)i", line)
        if m and cur:
            z[cur].append((Fr(m.group(1)), Fr(m.group(2))))
    return z


def eval_z3_real_upper(sig_str: str) -> arb:
    old = ctx.prec
    ctx.prec = 260
    try:
        PI = arb.pi()
        s = arb(sig_str)
        def f(t, an):
            lt = t.log(analytic=an)
            q = acb(0).modular_theta(acb(0, 1) * t)
            return (((acb(s) - 1) * lt).exp() + ((acb(1) / 2 - acb(s)) * lt).exp()) * (q[2] ** 3 - 1)
        I = acb.integral(f, acb(1), acb(70), rel_tol=arb(2) ** -180, abs_tol=arb(2) ** -200).real
        tail = arb(16) * arb(70) * (-PI * 70).exp()
        lam = -1 / s - 1 / (arb(3) / 2 - s) + I + arb(0, tail.upper())
        val = lam * (PI ** s) * s.rgamma()
        return arb(val.upper())
    finally:
        ctx.prec = old


def certify_mmp_bounds(kind: str, t_min: float, t_max: float):
    """Certify rigorous upper bounds |Z_X(s)| <= M for Re(s) >= sigma_lo, t in [t_min, t_max]
    using:
      - direct Dirichlet bound |Z_X(s)| <= zeta_{Z^3}(sigma_lo) for sigma_lo > 1.5;
      - Maximum Modulus Principle on compact rectangle [-0.05, 1.55] x [t* - 60, t* + 60]
        for sigma_lo in {0.95, 1.15, 1.35}, with EVERY edge factor certified in Arb!
    Returns list of (sigma_lo_str, M_upper_str) pairs.
    """
    old = ctx.prec
    ctx.prec = 260
    try:
        PI = arb.pi()
        M1 = eval_z3_real_upper("1.55")  # ~129.501
        assert M1 < arb("129.51")

        # 1. Left edge sigma = -0.05, t in [t_min - 60, t_max + 60]:
        # Z_X(s) = 4^(-s) * pi^(2s - 3/2) * (Gamma(3/2 - s) / Gamma(s)) * Ztilde_X(3/2 - s)
        # |Ztilde_X(1.55 - it)| <= dual_mult * zeta_{Z^3}(1.55)
        dual_mult = arb(2) if kind == "cscl" else (arb(1) + (arb(1) / 2) * (arb(4) ** arb("1.55")))
        t_lo = max(10.0, t_min - 62.0)
        t_hi = t_max + 62.0
        n_sub = 80
        dt = (arb(t_hi) - arb(t_lo)) / n_sub
        pref = (arb(4) ** arb("0.05")) * (PI ** arb("-1.60")) * dual_mult * M1
        max_left = arb(0)
        for i in range(n_sub):
            ti = arb(t_lo) + dt * i + arb(0, dt.upper())  # covers [t_lo + i*dt, t_lo + (i+1)*dt]
            # Actually center + half-width:
            tc = arb(t_lo) + dt * (i + arb("0.5"))
            tb = tc + arb(0, (dt / 2).upper())
            s_b = acb(arb("-0.05"), tb)
            w_b = acb(arb("1.55"), -tb)
            gr = abs(w_b.gamma() * s_b.rgamma())
            bound_i = pref * gr
            if arb(bound_i.upper()) > max_left:
                max_left = arb(bound_i.upper())
        M0 = arb(max_left.upper())
        assert M0.is_finite() and M0 > M1

        # 2. Top & bottom edges: sigma in [-0.05, 1.55], |t - t*| = 60, t in [t_lo, t_hi]
        # Crude uniform bound on |Lambda_X(s)| for sigma in [-0.05, 1.55], |t| >= 10:
        #   |-1/s| <= 1/10
        #   |I1| <= 4^0.05 * (int_{1/4}^1 4^1.05 * C1 * exp(-a1/4) dv + int_1^inf v^0.55 * C1 * exp(-a1*v) dv) < 120
        #   |I2| <= int_1^inf t^0.55 * C2 * exp(-3*pi*t) dt < 1
        # Verify rigorously in Arb:
        C1 = arb("14.2") if kind == "cscl" else arb("7.3")
        a1 = PI if kind == "cscl" else (arb(3) / 4) * PI
        C2 = arb("8.4") if kind == "cscl" else arb("4.3")
        # For v in [1/4, 1]: |v^(1/2 - sigma)| <= 4^(1.55 - 0.5) = 4^1.05, |G1(v)| <= max on [1/4, 1]
        # Even simpler: G1(v) >= 0 and decreasing? Use exact theta3(1/4)^3 <= (1 + 2/(1-exp(-pi/4)) * exp(-pi/4))^3?
        # Compute rigorous upper bound on G1(v) for v in [1/4, 1] directly in Arb on 16 subintervals!
        g1_max_small = arb(0)
        for i in range(16):
            vc = arb("0.25") + arb("0.75") * (i + arb("0.5")) / 16
            vb = acb(vc + arb(0, (arb("0.75") / 32).upper()))
            q = acb(0).modular_theta(acb(0, 1) * vb)
            g1v = abs(q[2] ** 3 - q[3] ** 3) if kind == "cscl" else abs((q[2] ** 3 + q[1] ** 3 - q[3] ** 3) / 2)
            if arb(g1v.upper()) > g1_max_small:
                g1_max_small = arb(g1v.upper())
        # int_{1/4}^1 <= 0.75 * 4^1.05 * g1_max_small
        # int_1^inf v^0.55 * C1 * e^{-a1 v} dv <= C1 * e^{-a1} / (a1 - 0.55)  (since v^0.55 <= e^{0.55(v-1)})
        # int_1^inf t^0.55 * C2 * e^{-3 pi t} dt <= C2 * e^{-3 pi} / (3 pi - 0.55)
        B_lam = (
            arb("0.1")
            + (arb(4) ** arb("0.05"))
            * (arb("0.75") * (arb(4) ** arb("1.05")) * g1_max_small + C1 * (-a1).exp() / (a1 - arb("0.55")))
            + C2 * (-3 * PI).exp() / (3 * PI - arb("0.55"))
        )
        # On top/bottom edges: |F(s)| <= |Z_X(s)| * exp((1.60^2 - 60^2)/3) * M1^{-1} (since M0 > M1 => M0^{-(1.55-s)/1.6} M1^{-(s+0.05)/1.6} <= M1^{-1})
        # Check max |pi^s / Gamma(s)| over sigma in [-0.05, 1.55] and t in [t_lo, t_hi] via Arb on a 16x40 grid!
        # Wait: |1/Gamma(sigma + it)| grows monotonically with t ~ e^{pi t / 2}, so evaluate at t in [t_lo, t_hi] on 20 intervals of t and 8 of sigma:
        max_tb_F = arb(0)
        gauss_tb = ((arb("1.60") ** 2 - arb(60) ** 2) / 3).exp()
        dt_tb = (arb(t_hi) - arb(t_lo)) / 20
        ds_tb = arb("1.60") / 8
        for it_i in range(20):
            tb = arb(t_lo) + dt_tb * (it_i + arb("0.5")) + arb(0, (dt_tb / 2).upper())
            for is_i in range(8):
                sb = arb("-0.05") + ds_tb * (is_i + arb("0.5")) + arb(0, (ds_tb / 2).upper())
                s_box = acb(sb, tb)
                z_crude = abs((acb(PI) ** s_box) * s_box.rgamma()) * B_lam
                f_tb = z_crude * gauss_tb / M1
                if arb(f_tb.upper()) > max_tb_F:
                    max_tb_F = arb(f_tb.upper())
        # Verify top/bottom edges are negligible (< 1e-50 << 1)!
        assert max_tb_F < arb("1e-50"), f"Top/bottom MMP edge too large: {max_tb_F}"

        # 3. Maximum on vertical edges: exp(1.60^2 / 3) < 2.348 (actually on left edge exp((sigma*+0.05)^2/3), on right exp((1.55-sigma*)^2/3))
        gauss_lr = ((arb("1.60") ** 2) / 3).exp()
        m_table = []
        for sig_s in ("0.95", "1.15", "1.35"):
            sig = arb(sig_s)
            # For sigma_* in [sig, 1.55]: M0^((1.55-sigma_*)/1.6) * M1^((sigma_*+0.05)/1.6) is decreasing in sigma_* (since M0 > M1),
            # so its max over [sig, 1.55] is at sigma_* = sig!
            w0 = (arb("1.55") - sig) / arb("1.60")
            w1 = (sig + arb("0.05")) / arb("1.60")
            m_sig = gauss_lr * (M0 ** w0) * (M1 ** w1)
            m_table.append((sig_s, arb(m_sig.upper()).str(12, radius=False)))
        for sig_s in ("1.51", "1.55", "1.60", "1.75", "2.00"):
            m_sig = eval_z3_real_upper(sig_s)
            m_table.append((sig_s, m_sig.str(12, radius=False)))
        return m_table, {
            "M1_1.55": M1.str(10),
            "M0_neg0.05": M0.str(10),
            "B_lam": B_lam.str(8),
            "max_tb_F": max_tb_F.str(6),
            "gauss_lr": gauss_lr.str(8),
        }
    finally:
        ctx.prec = old


class IndepCertifier:
    """Self-contained Chebyshev-Lobatto + Cauchy-Hermite + half-plane certifier for Z_CsCl and Z_ZnS."""

    def __init__(self, kind: str, t_hi_hint: float, m_table_strs, planted=None):
        self.kind = kind
        self.planted = planted  # None or (s0_fr_pair, s1_fr_pair)
        self.prec = int(math.pi * (t_hi_hint + 1.0) / (2 * math.log(2))) + EXTRA_BITS
        ctx.prec = self.prec
        self.PI = arb.pi()
        self.LN4 = arb(4).log()
        nat_need = (self.prec - TOL_GUARD) * math.log(2) + 12.0
        a1_num = 1.0 if kind == "cscl" else 0.75
        self.Tc1 = max(12, math.ceil((t_hi_hint + 1.0) / 2 + 30), math.ceil(nat_need / (a1_num * math.pi)))
        self.Tc2 = max(12, math.ceil((t_hi_hint + 1.0) / 2 + 30), math.ceil(nat_need / (3.0 * math.pi)))
        self.tol = arb(2) ** (-(self.prec - TOL_GUARD))
        self.a1 = self.PI if kind == "cscl" else (arb(3) / 4) * self.PI
        self.a2 = 3 * self.PI
        self.C1 = arb("14.2") if kind == "cscl" else arb("7.3")
        self.C2 = arb("8.4") if kind == "cscl" else arb("4.3")
        self.u1_a = acb(-self.LN4)
        self.u1_b = acb(arb(self.Tc1).log())
        self.u2_a = acb(0)
        self.u2_b = acb(arb(self.Tc2).log())
        self.nan_acb = acb(arb("nan"), arb("nan"))
        self.g1_cache = {}
        self.g2_cache = {}
        self.evals = 0
        self.m_table = [(arb(s_lo), arb(m_hi)) for s_lo, m_hi in m_table_strs]
        self.nodes = [-(self.PI * k / DEG).cos() for k in range(DEG + 1)]
        self.cos_mat = []
        for n in range(DEG + 1):
            gn = 2 if n in (0, DEG) else 1
            row = []
            for k in range(DEG + 1):
                gk = 2 if k in (0, DEG) else 1
                tn_xk = ((-1) ** n) * (self.PI * n * k / DEG).cos()
                row.append(acb(arb(2) * tn_xk / (DEG * gn * gk)))
            self.cos_mat.append(row)
        self.sub_int = [(arb(2 * j + 1 - 16) / 16, arb(1) / 16) for j in range(16)]

    def _get_g1(self, v: acb) -> acb:
        k = bkey(v)
        r = self.g1_cache.get(k)
        if r is None:
            if not (v.real > 0):
                r = self.nan_acb
            else:
                q = acb(0).modular_theta(acb(0, 1) * v)
                r = q[2] ** 3 - q[3] ** 3 if self.kind == "cscl" else (q[2] ** 3 + q[1] ** 3 - q[3] ** 3) / 2
            self.g1_cache[k] = r
        return r

    def _get_g2(self, t: acb) -> acb:
        k = bkey(t)
        r = self.g2_cache.get(k)
        if r is None:
            if not (t.real > 0):
                r = self.nan_acb
            else:
                q = acb(0).modular_theta(acb(0, 1) * (4 * t))
                r = q[2] ** 3 - q[1] ** 3 - 1 if self.kind == "cscl" else (q[2] ** 3 + q[3] ** 3 - q[1] ** 3) / 2 - 1
            self.g2_cache[k] = r
        return r

    def eval_fn(self, s: acb) -> acb:
        ctx.prec = self.prec
        self.evals += 1
        e2 = arb((s.real - 1).upper())
        LN4 = self.LN4
        nan_a = self.nan_acb
        get_g1 = self._get_g1
        get_g2 = self._get_g2

        def f1(u, an):
            v = u.exp()
            if not (v.real > 0):
                return nan_a
            return ((acb(3) / 2 - s) * u - s * LN4).exp() * get_g1(v)

        def f2(u, an):
            t = u.exp()
            if not (t.real > 0):
                return nan_a
            return (s * u).exp() * get_g2(t)

        I1 = acb.integral(f1, self.u1_a, self.u1_b, abs_tol=self.tol, rel_tol=self.tol)
        I2 = acb.integral(f2, self.u2_a, self.u2_b, abs_tol=self.tol, rel_tol=self.tol)
        # Rigorous j=0 tail bounds
        t1 = self.C1 * (-self.a1 * self.Tc1).exp() / (8 * self.a1)
        b2 = e2 / self.Tc2
        assert self.a2 - b2 > 1
        t2 = self.C2 * (arb(self.Tc2) ** e2) * (-self.a2 * self.Tc2).exp() / (self.a2 - b2)
        rad = (t1 + t2).upper()
        lam = -1 / s + I1 + I2 + acb(arb(0, rad), arb(0, rad))
        z = lam * (acb(self.PI) ** s) * s.rgamma()
        if self.planted is not None:
            (s0r, s0i), (s1r, s1i) = self.planted
            s0 = acb(fr_to_arb(s0r), fr_to_arb(s0i))
            s1 = acb(fr_to_arb(s1r), fr_to_arb(s1i))
            z = z * (s - s0) / (s - s1)
        return z

    def _poly_shift_eval(self, mono, xc: arb, rad: arb) -> acb:
        b = list(mono)
        xc_c = acb(xc)
        for k in range(DEG):
            for i in range(DEG - 1, k - 1, -1):
                b[i] = b[i] + b[i + 1] * xc_c
        dt = acb(arb(0, rad))
        res = b[DEG]
        for k in range(DEG - 1, -1, -1):
            res = res * dt + b[k]
        return res

    def _best_cauchy_rem(self, m_pt, h_arb: arb):
        sm = fr_to_arb(m_pt[0])
        tm = fr_to_arb(m_pt[1])
        best = None
        dist_s0 = dist_s1 = None
        if self.planted is not None:
            (s0r, s0i), (s1r, s1i) = self.planted
            m_c = acb(sm, tm)
            dist_s0 = abs(m_c - acb(fr_to_arb(s0r), fr_to_arb(s0i)))
            dist_s1 = abs(m_c - acb(fr_to_arb(s1r), fr_to_arb(s1i)))
        for s_lo, m_hi in self.m_table:
            R = sm - s_lo
            if self.planted is not None:
                r_lim = arb(dist_s1.lower()) / 2
                if R.lower() > r_lim:
                    R = r_lim
            if not (R > arb("2.2") * h_arb):
                continue
            R_pt = arb(R.lower())
            if not (R_pt > arb("2.1") * h_arb):
                continue
            m_eff = m_hi
            if self.planted is not None:
                if not (dist_s1 > R_pt):
                    continue
                m_eff = m_hi * (dist_s0 + R_pt) / (dist_s1 - R_pt)
            denom = R_pt - h_arb
            for xk in self.nodes:
                denom *= R_pt - h_arb * abs(xk)
            if not (denom > 0):
                continue
            eps = m_eff * R_pt * (h_arb ** (DEG + 1)) / (arb(2 ** (DEG - 1)) * denom)
            eps_u = arb(eps.upper())
            if best is None or eps_u < best:
                best = eps_u
        return best

    def cert_subseg(self, p, q, gp, gq, depth: int):
        if depth > 14:
            raise RuntimeError(f"Max depth 14 exceeded on {p} -> {q}")
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = abs(dx) + abs(dy)
        h_fr = L / 2
        h_arb = fr_to_arb(h_fr)
        m_pt = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        u = acb(1 if dx > 0 else -1) if dx != 0 else acb(0, 1 if dy > 0 else -1)
        m_c = acb(fr_to_arb(m_pt[0]), fr_to_arb(m_pt[1]))

        eps_ch = self._best_cauchy_rem(m_pt, h_arb)
        gm = None
        if eps_ch is not None:
            g_vals = [None] * (DEG + 1)
            g_vals[0] = gp
            g_vals[DEG] = gq
            gm = self.eval_fn(m_c)
            g_vals[DEG // 2] = gm
            # Quick pre-check at midpoint before evaluating remaining interior nodes
            if abs(gm) > 3 * eps_ch:
                for k in range(1, DEG):
                    if k == DEG // 2:
                        continue
                    g_vals[k] = self.eval_fn(m_c + acb(h_arb * self.nodes[k]) * u)
                # Chebyshev coefficients via DCT-I
                c_cheb = []
                for n in range(DEG + 1):
                    acc = acb(0)
                    row = self.cos_mat[n]
                    for k in range(DEG + 1):
                        acc += row[k] * g_vals[k]
                    c_cheb.append(acc)
                # Convert to monomial basis P(x) = sum_{j=0}^D mono[j] x^j on [-1, 1]
                mono = [acb(0)] * (DEG + 1)
                for n in range(DEG + 1):
                    cn = c_cheb[n]
                    for j, coef in enumerate(T_COEF[n]):
                        if coef:
                            mono[j] += cn * coef
                # Half-plane certification theorem on 16 subintervals of [-1, 1]:
                # Check Re((P(x) + Ball(0, eps_CH)) / gm) > 0 everywhere on [-1, 1]
                inv_gm = acb(1) / gm
                err_ball = acb(arb(0, eps_ch), arb(0, eps_ch)) * inv_gm
                ok = True
                for xc, rad in self.sub_int:
                    pv = self._poly_shift_eval(mono, xc, rad) * inv_gm + err_ball
                    if not (pv.real > 0):
                        ok = False
                        break
                if ok:
                    d1 = (gm / gp).arg()
                    d2 = (gq / gm).arg()
                    darg = d1 + d2
                    if darg.is_finite():
                        return darg, 1, depth
        if gm is None:
            gm = self.eval_fn(m_c)
        a1, n1, d1 = self.cert_subseg(p, m_pt, gp, gm, depth + 1)
        a2, n2, d2 = self.cert_subseg(m_pt, q, gm, gq, depth + 1)
        return a1 + a2, n1 + n2, max(d1, d2)

    def cert_segment(self, p, q, init_step: Fr):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = abs(dx) + abs(dy)
        n_steps = max(1, int(math.ceil(float(L / init_step))))
        pts = [
            (p[0] + dx * i / n_steps, p[1] + dy * i / n_steps)
            for i in range(n_steps + 1)
        ]
        tot = arb(0)
        pieces = 0
        max_d = 0
        g_prev = self.eval_fn(acb(fr_to_arb(pts[0][0]), fr_to_arb(pts[0][1])))
        for i in range(n_steps):
            g_next = self.eval_fn(acb(fr_to_arb(pts[i + 1][0]), fr_to_arb(pts[i + 1][1])))
            da, np_i, md = self.cert_subseg(pts[i], pts[i + 1], g_prev, g_next, 0)
            tot += da
            pieces += np_i
            if md > max_d:
                max_d = md
            g_prev = g_next
        return tot, pieces, max_d


def eval_Z_mpmath_check(kind: str, sg: str, t_s: str):
    t_abs = abs(float(t_s))
    dps = max(50, int(math.pi * t_abs / (2 * math.log(10))) + 35)
    with mp.workdps(dps):
        s = mp.mpc(mp.mpf(sg), mp.mpf(t_s))
        Tc1 = max(15.0, (0.5 * t_abs + 25.0) if kind == "cscl" else (2.0 * t_abs / 3.0 + 35.0))
        Tc2 = max(15.0, 0.5 * t_abs + 25.0)
        def g1(v):
            q = mp.exp(-mp.pi * v)
            t3, t4 = mp.jtheta(3, 0, q), mp.jtheta(4, 0, q)
            return (t3 ** 3 - t4 ** 3) if kind == "cscl" else (t3 ** 3 + mp.jtheta(2, 0, q) ** 3 - t4 ** 3) / 2
        def g2(t):
            q = mp.exp(-4 * mp.pi * t)
            t3, t2 = mp.jtheta(3, 0, q), mp.jtheta(2, 0, q)
            return (t3 ** 3 - t2 ** 3 - 1) if kind == "cscl" else (t3 ** 3 + mp.jtheta(4, 0, q) ** 3 - t2 ** 3) / 2 - 1
        I1 = mp.quad(lambda v: mp.power(4 * v, -s) * mp.sqrt(v) * g1(v), [mp.mpf("0.25"), mp.mpf(1), mp.mpf(4), mp.mpf(Tc1)])
        I2 = mp.quad(lambda t: mp.power(t, s - 1) * g2(t), [mp.mpf(1), mp.mpf(4), mp.mpf(Tc2)])
        return (-1 / s + I1 + I2) * mp.power(mp.pi, s) / mp.gamma(s)


def cmd_controls():
    print("=== INDEPENDENT CERTIFIER CONTROLS (MMP + MPMATH + PLANTED ZERO) ===", flush=True)
    for kind, t0, t1 in [("zns", 199.0, 361.0), ("cscl", 199.0, 501.0)]:
        mt, info = certify_mmp_bounds(kind, t0, t1)
        print(f"  MMP {kind:4s} [{t0},{t1}]: {info}", flush=True)
        print(f"      m_table = {mt}", flush=True)

    # Pure mpmath cross-check (zero FLINT) at 4 points up to t=500
    for kind, sg, t_s in [("zns", "1.55", "200"), ("zns", "1.80", "359"), ("cscl", "1.55", "200"), ("cscl", "2.00", "450")]:
        mt, _ = certify_mmp_bounds(kind, float(t_s) - 2, float(t_s) + 2)
        cert = IndepCertifier(kind, float(t_s) + 1, mt)
        z_arb = cert.eval_fn(acb(arb(sg), arb(t_s)))
        z_mp = eval_Z_mpmath_check(kind, sg, t_s)
        diff = abs(complex(float(z_arb.real.mid()), float(z_arb.imag.mid())) - complex(z_mp))
        print(f"  MPMATH vs IndepArb [{kind:4s} {sg}+{t_s}i]: |Z_arb|={abs(z_arb).str(10)} |Z_mp|={float(abs(z_mp)):.10f} |diff|={diff:.2e}", flush=True)
        assert diff < 1e-8

    # High-t planted zero control on an empty ZnS box around 1.80 + 220i (s1 = 3.20 + 220i)
    mt, _ = certify_mmp_bounds("zns", 219.0, 221.0)
    s0 = (Fr("1.80"), Fr(220))
    s1 = (Fr("3.20"), Fr(220))
    h = Fr(1, 50)
    pts = [
        (s0[0] - h, s0[1] - h),
        (s0[0] + h, s0[1] - h),
        (s0[0] + h, s0[1] + h),
        (s0[0] - h, s0[1] + h),
        (s0[0] - h, s0[1] - h),
    ]
    for label, pl in [("empty_Z", None), ("planted_g", (s0, s1))]:
        cert = IndepCertifier("zns", 221.0, mt, planted=pl)
        tot = arb(0)
        pcs = 0
        t0 = time.time()
        for a, b in zip(pts, pts[1:]):
            da, np_i, _ = cert.cert_segment(a, b, Fr(1, 25))
            tot += da
            pcs += np_i
        w = tot / (2 * cert.PI)
        print(f"  PLANTED_CTRL {label:10s} (ZnS 1.80+220i): w={w.str(12)} pieces={pcs} evals={cert.evals} ({time.time()-t0:.1f}s)", flush=True)
        if pl is None:
            assert abs(w) < arb("1e-7")
        else:
            assert abs(w - 1) < arb("1e-7")


def cert_box(kind: str, s0: Fr, t0: Fr, half: Fr, mt):
    cert = IndepCertifier(kind, float(t0 + half) + 0.5, mt)
    pts = [
        (s0 - half, t0 - half),
        (s0 + half, t0 - half),
        (s0 + half, t0 + half),
        (s0 - half, t0 + half),
        (s0 - half, t0 - half),
    ]
    tot = arb(0)
    pcs = 0
    md = 0
    ts = time.time()
    step = 2 * half
    for a, b in zip(pts, pts[1:]):
        da, np_i, d_i = cert.cert_segment(a, b, step)
        tot += da
        pcs += np_i
        md = max(md, d_i)
    w = tot / (2 * cert.PI)
    return {
        "w_str": w.str(12),
        "w_mid": w.mid().str(30, radius=False),
        "w_rad": w.rad().str(6),
        "pieces": pcs,
        "evals": cert.evals,
        "max_depth": md,
        "sec": round(time.time() - ts, 2),
        "prec": cert.prec,
    }


def cmd_boxes():
    print("=== INDEPENDENT RECOUNT OF ALL 20 PER-ZERO BOXES (HALF=0.01) + TIGHT BAND-EDGE BOXES ===", flush=True)
    zs = parse_stage_x_zeros()
    out_path = os.path.join(V3_DIR, "03_indep_boxes.json")
    res = {"utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "zns": [], "cscl": [], "tight_band_edge": []}
    for kind, t_hi in [("zns", 361.0), ("cscl", 501.0)]:
        mt, _ = certify_mmp_bounds(kind, 199.0, t_hi)
        for idx, (s0, t0) in enumerate(zs[kind]):
            info = cert_box(kind, s0, t0, BOX_HALF, mt)
            info["idx"] = idx
            info["zero"] = [str(s0), str(t0)]
            res[kind].append(info)
            print(f"  BOX {kind:4s}[{idx:2d}] ({float(s0):.6f}+{float(t0):.4f}i): w={info['w_str']} pcs={info['pieces']} evals={info['evals']} ({info['sec']}s)", flush=True)
            assert abs(arb(info["w_mid"]) - 1) + arb(info["w_rad"]) < arb("1e-6")

    # §1.5 Band-edge zero tightening: ZnS[10] (1.623104 + 359.3588i) AND ZnS[2] (1.728353 + 230.0253i)
    # Test with smaller boxes: half-side = 0.001 and 0.0005!
    mt_zns, _ = certify_mmp_bounds("zns", 199.0, 361.0)
    ctx.prec = 300
    PI = arb.pi()
    T_zns = 2 * PI / (arb(8) / 3).log()
    for idx, half_fr in [(10, Fr(1, 1000)), (10, Fr(1, 2000)), (2, Fr(1, 1000))]:
        s0, t0 = zs["zns"][idx]
        info = cert_box("zns", s0, t0, half_fr, mt_zns)
        ctx.prec = 300
        lo = fr_to_arb(t0 - half_fr) / T_zns
        hi = fr_to_arb(t0 + half_fr) / T_zns
        k_int = round(float(t0) / float(T_zns.mid()))
        olo, ohi = lo - k_int, hi - k_int
        in_band = bool(olo > arb("-0.1")) and bool(ohi < arb("0.1"))
        info.update({
            "idx": idx,
            "zero": [str(s0), str(t0)],
            "half_side": str(half_fr),
            "offset_lo": olo.str(10),
            "offset_hi": ohi.str(10),
            "strictly_in_band": in_band,
        })
        res["tight_band_edge"].append(info)
        print(f"  TIGHT ZnS[{idx}] half={float(half_fr)}: w={info['w_str']} offset=[{info['offset_lo']}, {info['offset_hi']}] strictly_in_band={in_band} ({info['sec']}s)", flush=True)
        assert abs(arb(info["w_mid"]) - 1) + arb(info["w_rad"]) < arb("1e-6") and in_band

    with open(out_path, "w") as f:
        json.dump(res, f, indent=2)
    print(f"Saved {out_path}", flush=True)


def run_rect_slice(kind: str, t_a: int, t_b: int, ckpt_path: str, is_subrect: bool = False):
    """Certify boundary slices of [sl, sh] x [t_a, t_b] in unit or 2-unit chunks, storing fsynced JSONL records.
    If is_subrect=False (full window): bottom only when t_a == WIN[kind][2], top only when t_b == WIN[kind][3].
    If is_subrect=True: certifies the full closed sub-rectangle [sl, sh] x [t_a, t_b] (all 4 sides).
    """
    sl, sh, win_t0, win_t1 = WIN[kind]
    done = {}
    if os.path.exists(ckpt_path):
        for line in open(ckpt_path):
            if line.strip():
                r = json.loads(line)
                done[r["key"]] = r

    # Build list of edge elements for [t_a, t_b]
    elems = []
    if is_subrect or t_a == int(win_t0):
        elems.append((f"{kind}:bottom:{t_a}", (sl, Fr(t_a)), (sh, Fr(t_a)), Fr("0.15")))
    # Vertical edges in chunks of 4 units of t (so theta cache is reused over 4 units -> super fast!)
    t_cur = t_a
    while t_cur < t_b:
        t_nxt = min(t_b, t_cur + 4)
        elems.append((f"{kind}:right:{t_cur}:{t_nxt}", (sh, Fr(t_cur)), (sh, Fr(t_nxt)), Fr("0.40")))
        elems.append((f"{kind}:left:{t_cur}:{t_nxt}", (sl, Fr(t_nxt)), (sl, Fr(t_cur)), Fr("0.25")))
        t_cur = t_nxt
    if is_subrect or t_b == int(win_t1):
        elems.append((f"{kind}:top:{t_b}", (sh, Fr(t_b)), (sl, Fr(t_b)), Fr("0.15")))

    mt, mmp_info = certify_mmp_bounds(kind, float(t_a) - 1.0, float(t_b) + 1.0)
    print(f"=== SLICE {kind} [{t_a}, {t_b}] (subrect={is_subrect}) | {len(elems)} elems ({len(done)} already in ckpt) | M(0.95)={mt[0][1]} ===", flush=True)
    t_start = time.time()
    for key, p, q, step in elems:
        if key in done:
            continue
        t_hi_el = float(max(p[1], q[1]))
        cert = IndepCertifier(kind, t_hi_el + 0.5, mt)
        ts = time.time()
        da, pcs, md = cert.cert_segment(p, q, step)
        dt = round(time.time() - ts, 2)
        rec = {
            "key": key,
            "kind": kind,
            "p": [str(p[0]), str(p[1])],
            "q": [str(q[0]), str(q[1])],
            "darg_mid": da.mid().str(55, radius=False),
            "darg_rad": (da.rad() + arb("1e-50")).str(8),
            "pieces": pcs,
            "evals": cert.evals,
            "max_depth": md,
            "prec": cert.prec,
            "sec": dt,
        }
        with open(ckpt_path, "a") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()
            os.fsync(f.fileno())
        done[key] = rec
        print(f"  {key:24s}: pcs={pcs:3d} evals={cert.evals:4d} md={md} sec={dt:5.1f}s rad={rec['darg_rad']}", flush=True)
    print(f"SLICE DONE in {time.time() - t_start:.1f}s", flush=True)


def cmd_sum_window(kind: str, ckpt_path: str, t_a: int, t_b: int, is_subrect: bool = False):
    ctx.prec = 300
    PI = arb.pi()
    recs = {}
    for line in open(ckpt_path):
        if line.strip():
            r = json.loads(line)
            recs[r["key"]] = r
    # Collect exact keys for [t_a, t_b]
    want = [f"{kind}:bottom:{t_a}", f"{kind}:top:{t_b}"]
    t_cur = t_a
    while t_cur < t_b:
        t_nxt = min(t_b, t_cur + 4)
        want.append(f"{kind}:right:{t_cur}:{t_nxt}")
        want.append(f"{kind}:left:{t_cur}:{t_nxt}")
        t_cur = t_nxt
    missing = [k for k in want if k not in recs]
    assert not missing, f"Missing keys: {missing[:10]}"
    tot = arb(0)
    pcs = 0
    evs = 0
    sec = 0.0
    for k in want:
        r = recs[k]
        tot += arb(r["darg_mid"]) + arb(0, arb(r["darg_rad"]).upper())
        pcs += r["pieces"]
        evs += r["evals"]
        sec += r["sec"]
    w = tot / (2 * PI)
    print(f"SUMMARY {kind} [{t_a},{t_b}]: winding={w.str(14)} (mid={w.mid().str(20, radius=False)}, rad={w.rad().str(6)}) pieces={pcs} evals={evs} sec={sec:.1f}s", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "controls":
        cmd_controls()
    elif mode == "boxes":
        cmd_boxes()
    elif mode == "zns":
        t_a, t_b = int(sys.argv[2]), int(sys.argv[3])
        run_rect_slice("zns", t_a, t_b, os.path.join(V3_DIR, "02_indep_zns.jsonl"), is_subrect=False)
    elif mode == "zns_sum":
        cmd_sum_window("zns", os.path.join(V3_DIR, "02_indep_zns.jsonl"), 200, 360)
    elif mode == "cscl_sub":
        t_a, t_b = int(sys.argv[2]), int(sys.argv[3])
        ckpt = os.path.join(V3_DIR, f"04_indep_cscl_{t_a}_{t_b}.jsonl")
        run_rect_slice("cscl", t_a, t_b, ckpt, is_subrect=True)
        cmd_sum_window("cscl", ckpt, t_a, t_b, is_subrect=True)
    elif mode == "cscl":
        t_a, t_b = int(sys.argv[2]), int(sys.argv[3])
        run_rect_slice("cscl", t_a, t_b, os.path.join(V3_DIR, "04_indep_cscl_full.jsonl"), is_subrect=False)
    elif mode == "cscl_sum":
        cmd_sum_window("cscl", os.path.join(V3_DIR, "04_indep_cscl_full.jsonl"), 200, 500)
    else:
        raise SystemExit("Usage: controls | boxes | zns T0 T1 | zns_sum | cscl_sub T0 T1 | cscl T0 T1 | cscl_sum")
