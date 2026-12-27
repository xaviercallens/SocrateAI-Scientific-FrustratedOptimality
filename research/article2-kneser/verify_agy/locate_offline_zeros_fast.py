#!/usr/bin/env python3
"""Fast (~45s) explicit location & small-box winding certification of off-line zeros of F_a(s) for a = 2^(-1/2)
in [80, 90] and [90, 100] (where verify_piece_c_zeros.py Step 4 already found 2 off-line zeros in each strip),
with independent direct 3D lattice incomplete-gamma residual verification.
"""
import json
import math
import pathlib
import sys
import time
from flint import arb, acb, ctx

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import verify_piece_c_zeros as V


def main() -> int:
    t0 = time.time()
    tag = "2^(-1/2)"
    ev = V.AsymmetricMellinEvaluator([tag], prec=380, n_panels_u=20, n_deg_u=96, n_deg_r=48)
    # Scan only [80, 102] on Re s = 3/4 at step 1/80 to spot the two true avoided crossings (no sign change!)
    lspu = 80
    h_f = 1.0 / lspu
    dt = arb(1) / lspu
    n_pts = 22 * lspu + 1
    vals = ev.scan_vertical_scaled(arb(3) / 4, arb(80), dt, n_pts)[0]
    f_re = [float(v.real.mid()) for v in vals]

    avoided_seeds: list[tuple[float, float]] = []
    for j in range(1, len(f_re) - 1):
        # Strictly same sign across 3 consecutive grid points, and local minimum of |f_re|
        s0 = f_re[j] > 0
        if (f_re[j - 1] > 0) == s0 and (f_re[j + 1] > 0) == s0:
            if abs(f_re[j]) < abs(f_re[j - 1]) and abs(f_re[j]) <= abs(f_re[j + 1]):
                # Parabolic vertex + Cauchy-Riemann off-line distance eta0 = sqrt(2 * g(t_v) / g''(t_v))!
                ya, yb, yc = f_re[j - 1], f_re[j], f_re[j + 1]
                g2 = (ya - 2.0 * yb + yc) / (h_f * h_f)
                dx = 0.5 * (ya - yc) / (ya - 2.0 * yb + yc)
                t_v = 80.0 + (j + dx) * h_f
                g_v = yb - 0.125 * (ya - yc) ** 2 / (ya - 2.0 * yb + yc)
                eta0 = math.sqrt(max(1e-6, abs(2.0 * g_v / g2)))
                avoided_seeds.append((t_v, eta0))
    print(f"Cauchy-Riemann avoided-crossing seeds (t_v, eta0) on [80, 102]: {avoided_seeds}", flush=True)

    exhibited = []
    def holo_scaled(s: acb) -> acb:
        # Holomorphic rescaling exp(-i * psi * (s - 3/4)) * F_a(s): analytic in s and modulus ~ exp(-delta * Im s)!
        return (acb(0, -1) * ev.psi * (s - arb(3) / 4)).exp() * ev.eval_point(s)[0]

    def secant_holo(s0: acb, s1: acb, max_iter: int = 35) -> acb:
        s0 = acb(s0.real.mid(), s0.imag.mid())
        s1 = acb(s1.real.mid(), s1.imag.mid())
        f0 = holo_scaled(s0)
        f1 = holo_scaled(s1)
        best_s = s1 if float(abs(f1).mid()) <= float(abs(f0).mid()) else s0
        best_val = min(float(abs(f0).mid()), float(abs(f1).mid()))
        for _ in range(max_iter):
            df = f1 - f0
            if df.contains(0) or float(abs(df).mid()) == 0.0:
                break
            step = f1 * (s1 - s0) / df
            if not step.is_finite():
                break
            if float(abs(step).mid()) > 0.2:
                step = step * (arb(1) / 5) / abs(step)
            s2_raw = s1 - step
            s2 = acb(s2_raw.real.mid(), s2_raw.imag.mid())
            f2 = holo_scaled(s2)
            v2 = float(abs(f2).mid())
            if v2 < best_val:
                best_val = v2
                best_s = s2
            s0, f0 = s1, f1
            s1, f1 = s2, f2
            if float(abs(s1 - s0).mid()) < 1e-45:
                break
        return best_s

    for t_seed, eta0 in avoided_seeds:
        for mult in (1.0, 0.7, 1.4):
            ctx.prec = 380
            sig0 = 0.75 + mult * eta0
            s_a = acb(arb(f"{sig0:.8f}"), arb(f"{t_seed:.8f}"))
            s_b = acb(arb(f"{sig0 + 1e-4:.8f}"), arb(f"{t_seed + 1e-4:.8f}"))
            z = secant_holo(s_a, s_b, max_iter=45)
            re_f = float(z.real.mid())
            im_f = float(z.imag.mid())
            print(f"  seed ({sig0:.6f}, {t_seed:.6f}) -> ({re_f:.8f}, {im_f:.8f}), |holo|={float(abs(holo_scaled(z)).mid()):.2e}", flush=True)
            if re_f < 0.75 - 1e-6:
                z = acb(arb(3) / 2 - z.real, z.imag)
                re_f = float(z.real.mid())
            if not (0.750001 <= re_f <= 2.5 and 80.0 <= im_f <= 105.0):
                continue
            res_sc = float(abs(holo_scaled(z)).mid())
            if res_sc > 1e-18:
                continue
            hw = min(0.002, 0.45 * (re_f - 0.75))
            w_box, mstep = V.certify_small_box_winding(ev, 0, z, half_w_str=f"{hw:.7f}", n_side=16)
            assert w_box == 1
            re_s = z.real.str(36, radius=False).strip()
            im_s = z.imag.str(36, radius=False).strip()
            f_m2 = ev.eval_point(z)[0]
            f_ig, dt_ig = V.F_a_incgamma(tag, re_s, im_s, n_r_nodes=48, prec=520)
            ctx.prec = 380
            f_line = ev.eval_point(acb(arb(3) / 4, z.imag))[0]
            rec = {
                "a": tag,
                "re": re_s,
                "im": im_s,
                "re_minus_0.75": re_f - 0.75,
                "abs_F_ClenshawCurtis": float(abs(f_m2).mid()),
                "abs_F_DirectIncGamma": float(abs(f_ig).mid()),
                "abs_F_on_critical_line_same_t": float(abs(f_line).mid()),
                "rel_residual_vs_line": float((abs(f_ig) / abs(f_line)).mid()),
                "box_half_width": hw,
                "box_winding": w_box,
                "box_max_phase_step": round(mstep, 4),
            }
            exhibited.append(rec)
            print(
                f"[EXHIBITED OFF-LINE ZERO] s0 = {re_s} + {im_s} i  (Re s0 - 3/4 = +{re_f - 0.75:.8f})\n"
                f"  |F_a(s0)| (Clenshaw-Curtis) = {rec['abs_F_ClenshawCurtis']:.3e}\n"
                f"  |F_a(s0)| (Direct 3D IncGamma) = {rec['abs_F_DirectIncGamma']:.3e}\n"
                f"  |F_a(3/4 + i*Im s0)| = {rec['abs_F_on_critical_line_same_t']:.3e} "
                f"(relative residual = {rec['rel_residual_vs_line']:.3e})\n"
                f"  Certified square [Re+-{hw:.6f}] x [Im+-{hw:.6f}] (strictly in Re s > 3/4): winding = {w_box}, max_step = {mstep:.3f} rad",
                flush=True,
            )
            break
        if len(exhibited) >= 2:
            break

    assert len(exhibited) >= 2, f"Expected >= 2 off-line zeros, found {len(exhibited)}"
    out_p = pathlib.Path(__file__).resolve().parent / "offline_zeros_exhibited.json"
    out_p.write_text(json.dumps({"elapsed_seconds": round(time.time() - t0, 1), "zeros": exhibited}, indent=2))
    print(f"Done in {time.time() - t0:.1f}s -> {out_p.name}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
