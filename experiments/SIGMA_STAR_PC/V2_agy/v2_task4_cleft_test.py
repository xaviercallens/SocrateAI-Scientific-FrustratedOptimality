"""VR-30 Task 4 follow-up: Test the geometry near max Re(F) > 0 for P = 41 and P = 199!
Can we beat 1.8701156 (P=41) or 1.9173801 (P=199) by:
  (a) starting from phi_Re that maximizes Re(F) (where Re(F) > 0!) and pushing Im(F) -> 0,
  (b) maximizing Re(F) subject to Im(F) = 0 from many starts (including global Differential Evolution),
  (c) exploring the path between +phi_Re and -phi_Re?
"""
import math
import time
import numpy as np
from scipy.optimize import minimize, differential_evolution
import sys
sys.path.insert(0, r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy")
from v2_task4_opt import SmoothTorusEvaluator, minimize_abs2, polish_gn


def probe_cleft(g, N, P, s_ref, s_test_list, n_re_starts=100, do_de=True):
    t0 = time.time()
    print(f"\n=== CLEFT / NON-CONVEXITY & GLOBAL BEAT TEST: P={P}, s_ref={s_ref} ===")
    ev = SmoothTorusEvaluator(g, N, P)
    rng = np.random.default_rng(987654321 + P)

    # 1. Find ALL distinct local maximizers of Re(F) at s_ref
    re_maxes = []
    for _ in range(n_re_starts):
        st = rng.uniform(-np.pi, np.pi, ev.d)
        r = minimize(lambda ph: ev.obj_neg_rot_re(s_ref, 0.0, ph), st, jac=True, method="L-BFGS-B", options={"maxiter": 300})
        Fv, _, _ = ev.eval_F_and_grad(s_ref, r.x)
        re_maxes.append((Fv.real, Fv.imag, r.x))
    re_maxes.sort(key=lambda t: t[0], reverse=True)
    # Deduplicate by (Re, |Im|) rounded to 4 decimals
    uniq = []
    for fr, fi, ph in re_maxes:
        key = (round(fr, 4), round(abs(fi), 4))
        if all(key != (round(u[0], 4), round(abs(u[1]), 4)) for u in uniq):
            uniq.append((fr, fi, ph))
    print(f"Distinct local maximizers of Re F at sigma={s_ref} (out of {n_re_starts} starts): {len(uniq)}")
    for fr, fi, ph in uniq[:10]:
        print(f"  Re F = {fr:+.6f}, Im F = {fi:+.6f}, |F| = {math.hypot(fr, fi):.6f}")

    # 2. Check the straight-line path from +phi_Re to -phi_Re (and also wrapping via pi) for the top Re maximizer!
    fr0, fi0, ph0 = uniq[0]
    ph0_mod = ((ph0 + np.pi) % (2 * np.pi)) - np.pi
    print(f"Top Re-maximizer phi[:13] mod 2pi: {[round(float(x), 4) for x in ph0_mod[:13]]}")
    ts = np.linspace(-1.0, 1.0, 21)
    path_vals = [ev.eval_F_and_grad(s_ref, t * ph0_mod)[0] for t in ts]
    print(f"Line t*phi0 (t in [-1,1]) at t=0: F={path_vals[10].real:+.4f}{path_vals[10].imag:+.4f}i; max Re along line with |Im|<0.1: {max(v.real for v in path_vals if abs(v.imag)<0.1) if any(abs(v.imag)<0.1 for v in path_vals) else None}")

    # 3. Maximize Re F subject to Im F = 0 (SLSQP + penalty L-BFGS-B) at s_ref and at s_test_list!
    for s_t in s_test_list:
        # Penalty method: maximize Re F - mu * (Im F)^2 via L-BFGS-B, increasing mu
        best_re_zero_im = -1e9
        best_abs_F = 1e9
        best_phi_zero = None
        # Build starts: top Re-maximizers + their midpoints + random
        starts = [u[2] for u in uniq[:15]]
        for u in uniq[:5]:
            pm = ((u[2] + np.pi) % (2 * np.pi)) - np.pi
            starts.append(0.5 * pm)
            # flip one sign toward 0 or pi
            for j in range(min(ev.d, 8)):
                p2 = pm.copy()
                p2[j] = 0.0 if abs(p2[j]) < np.pi / 2 else np.pi
                starts.append(p2)
        for _ in range(30):
            starts.append(rng.uniform(-np.pi, np.pi, ev.d))

        for st in starts:
            ph = st.copy()
            # First try direct minimize |F|^2
            ab, rel, ph_a, _ = minimize_abs2(ev, s_t, ph, maxiter=300)
            if ab < best_abs_F:
                best_abs_F = ab
                best_phi_zero = ph_a
            # Second try maximizing Re F with quadratic penalty on Im F = 0 (increasing penalty)
            ph_p = st.copy()
            for mu in (1.0, 20.0, 500.0, 20000.0):
                def pen_obj(x, mu=mu):
                    Fv, dF, _ = ev.eval_F_and_grad(s_t, x)
                    val = -Fv.real + 0.5 * mu * (Fv.imag ** 2)
                    grad = -dF.real + mu * Fv.imag * dF.imag
                    return val, grad
                rp = minimize(pen_obj, ph_p, jac=True, method="L-BFGS-B", options={"maxiter": 200})
                ph_p = rp.x
            Fv_p, _, _ = ev.eval_F_and_grad(s_t, ph_p)
            if abs(Fv_p.imag) < 1e-4 and Fv_p.real > best_re_zero_im:
                best_re_zero_im = Fv_p.real
            # Also polish |F|^2 from ph_p!
            ab2, rel2, ph_p2, _ = minimize_abs2(ev, s_t, ph_p, maxiter=300)
            if ab2 < best_abs_F:
                best_abs_F = ab2
                best_phi_zero = ph_p2

        print(f"  sigma={s_t:.5f} ({len(starts)} starts): max(Re F | Im F~0) = {best_re_zero_im:+.6f}, min |F| = {best_abs_F:.4e}")

    # 4. Global Differential Evolution on min |F(s_test, phi)|^2 for P=41!
    if do_de:
        s_de = s_test_list[0]
        print(f"Running Differential Evolution on |F({s_de}, phi)| over [-pi, pi]^{ev.d}...")
        def f_de(ph):
            Fv, _, _ = ev.eval_F_and_grad(s_de, ph)
            return abs(Fv)
        res_de = differential_evolution(
            f_de,
            bounds=[(-np.pi, np.pi)] * ev.d,
            seed=2026122902,
            maxiter=120,
            popsize=15,
            polish=False,
            tol=1e-7,
        )
        ab_de, rel_de, ph_de, _ = minimize_abs2(ev, s_de, res_de.x, maxiter=400)
        print(f"  DE at sigma={s_de:.5f}: raw |F|={res_de.fun:.4e}, L-BFGS-B polished |F|={ab_de:.4e} (rel={rel_de:.4e})")
    print(f"Elapsed: {time.time()-t0:.1f}s")


def main():
    tab = np.load(r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\exact_tables_N200000.npz")
    g = tab["g"]
    probe_cleft(g, 200000, 41, 1.87012, [1.87015, 1.87020, 1.87100, 1.87500], n_re_starts=120, do_de=True)
    probe_cleft(g, 200000, 199, 1.91738, [1.91740, 1.91750, 1.91800, 1.92000], n_re_starts=40, do_de=False)


if __name__ == "__main__":
    main()
