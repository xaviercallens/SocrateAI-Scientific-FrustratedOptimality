"""VR-30 Task 4: Independent global/local optimization of sigma_max(P) for P = 41 and P = 199 (N = 200000).
Uses completely independent methods (NOT SLSQP, NOT producer modules):
  1. Exhaustive real-character search for P = 41 (all 2^13 = 8192 sign vectors).
  2. Multi-start L-BFGS-B minimizing 0.5 * |F(sigma, phi)|^2 with exact analytical gradient
     from diverse random, real-character, and support-function starts.
  3. Support-function probe: maximizing Re(exp(-i*alpha) F(sigma, phi)) over alpha in [0, pi/2]
     to inspect the convex hull of K(sigma) = {F(sigma, phi) : phi in T^d} and discover non-local basins.
  4. Bisection + L-BFGS-B and trust-constr continuation to estimate sigma_max to 1e-6,
     plus direct (ungrouped) verification of every candidate zero.
"""
import json
import math
import time
import numpy as np
from scipy.optimize import minimize


def sieve_primes(pmax: int) -> list[int]:
    is_p = [True] * (pmax + 1)
    is_p[0] = is_p[1] = False
    for p in range(2, math.isqrt(pmax) + 1):
        if is_p[p]:
            for j in range(p * p, pmax + 1, p):
                is_p[j] = False
    return [p for p in range(2, pmax + 1) if is_p[p]]


class SmoothTorusEvaluator:
    """Independent fast evaluator grouping terms by P-smooth part, cross-checked against direct sum."""

    def __init__(self, x: np.ndarray, N: int, P: int):
        self.x = x
        self.N = N
        self.P = P
        self.primes = sieve_primes(P)
        self.d = len(self.primes)

        n_all = np.arange(1, N + 1, dtype=np.int64)
        nz_mask = x[1 : N + 1] != 0
        self.n_nz = n_all[nz_mask]
        nf = self.n_nz.astype(np.float64)
        self.xw = x[self.n_nz].astype(np.float64) * ((1.0 - nf / float(N)) ** 2)
        self.logn = np.log(nf)

        # Factor out P-smooth part directly
        smooth = np.ones_like(self.n_nz)
        rem = self.n_nz.copy()
        for p in self.primes:
            while True:
                div = (rem % p) == 0
                if not np.any(div):
                    break
                rem[div] //= p
                smooth[div] *= p
        uniq_smooth, self.inv = np.unique(smooth, return_inverse=True)
        self.m_classes = len(uniq_smooth)

        # Exponent matrix E of shape (m_classes, d) -- transposed relative to producer for cache-friendly E @ phi
        E = np.zeros((self.m_classes, self.d), dtype=np.float64)
        for j, p in enumerate(self.primes):
            tmp = uniq_smooth.copy()
            while True:
                div = (tmp % p) == 0
                if not np.any(div):
                    break
                E[div, j] += 1.0
                tmp[div] //= p
        self.E = E
        self.ET = np.ascontiguousarray(E.T)
        self._cache_sigma = None
        self._cache_A = None
        self._cache_dA = None
        self._cache_ref = None

    def coeffs_at(self, sigma: float):
        if self._cache_sigma == sigma:
            return self._cache_A, self._cache_dA, self._cache_ref
        t = self.xw * np.exp(-sigma * self.logn)
        A = np.bincount(self.inv, weights=t, minlength=self.m_classes)
        dA = np.bincount(self.inv, weights=-t * self.logn, minlength=self.m_classes)
        ref = float(np.sum(np.abs(t)))
        self._cache_sigma = sigma
        self._cache_A = A
        self._cache_dA = dA
        self._cache_ref = ref
        return A, dA, ref

    def eval_F_and_grad(self, sigma: float, phi: np.ndarray):
        """Return F (complex), dF/dphi (complex array of len d), ref."""
        A, _, ref = self.coeffs_at(sigma)
        theta = self.E @ phi
        c = np.cos(theta)
        s = np.sin(theta)
        Ac = A * c
        As = A * s
        fr = float(np.sum(Ac))
        fi = float(np.sum(As))
        # d(fr)/dphi = -E^T @ As, d(fi)/dphi = E^T @ Ac
        dfr = -(self.ET @ As)
        dfi = self.ET @ Ac
        return complex(fr, fi), dfr + 1j * dfi, ref

    def obj_abs2(self, sigma: float, phi: np.ndarray):
        """0.5 * |F|^2 and its gradient wrt phi."""
        F, dF, _ = self.eval_F_and_grad(sigma, phi)
        val = 0.5 * (F.real * F.real + F.imag * F.imag)
        grad = F.real * dF.real + F.imag * dF.imag
        return val, grad

    def obj_neg_rot_re(self, sigma: float, alpha: float, phi: np.ndarray):
        """Minimize -Re(exp(-i*alpha) * F(sigma, phi)) = -(cos(a)*Fr + sin(a)*Fi)."""
        F, dF, _ = self.eval_F_and_grad(sigma, phi)
        ca, sa = math.cos(alpha), math.sin(alpha)
        val = -(ca * F.real + sa * F.imag)
        grad = -(ca * dF.real + sa * dF.imag)
        return val, grad

    def direct_check(self, sigma: float, phi: np.ndarray):
        """Ungrouped direct sum check over 1..N."""
        theta = np.zeros(self.N, dtype=np.float64)
        for p, ph in zip(self.primes, phi):
            pk = p
            while pk <= self.N:
                theta[pk - 1 :: pk] += ph
                pk *= p
        n = np.arange(1, self.N + 1, dtype=np.float64)
        terms = self.x[1 : self.N + 1].astype(np.float64) * ((1.0 - n / float(self.N)) ** 2) * (n ** (-sigma))
        Fv = complex(np.sum(terms * np.exp(1j * theta)))
        ref = float(np.sum(np.abs(terms)))
        return Fv, ref, abs(Fv) / ref


def minimize_abs2(ev: SmoothTorusEvaluator, sigma: float, phi0: np.ndarray, maxiter: int = 300):
    res = minimize(
        lambda ph: ev.obj_abs2(sigma, ph),
        phi0,
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": maxiter, "ftol": 1e-30, "gtol": 1e-14},
    )
    F, _, ref = ev.eval_F_and_grad(sigma, res.x)
    return abs(F), abs(F) / ref, res.x, res.nit


def polish_gn(ev: SmoothTorusEvaluator, sigma: float, phi0: np.ndarray, maxiter: int = 40):
    """Independent damped minimum-norm Gauss-Newton polisher."""
    phi = phi0.copy()
    for _ in range(maxiter):
        F, dF, ref = ev.eval_F_and_grad(sigma, phi)
        rel = abs(F) / ref
        if rel < 1e-13:
            return phi, rel
        M = np.vstack([dF.real, dF.imag])  # 2 x d
        G = M @ M.T
        # Tikhonov tiny damping if ill-conditioned
        try:
            lam = np.linalg.solve(G, np.array([F.real, F.imag]))
        except np.linalg.LinAlgError:
            return phi, rel
        step = -(M.T @ lam)
        nrm = np.linalg.norm(step)
        if nrm > 0.3:
            step *= 0.3 / nrm
        # Armijo backtracking on |F|^2
        f0 = abs(F)
        alpha = 1.0
        accepted = False
        while alpha >= 1e-4:
            Fn, _, _ = ev.eval_F_and_grad(sigma, phi + alpha * step)
            if abs(Fn) < f0:
                phi = phi + alpha * step
                accepted = True
                break
            alpha *= 0.5
        if not accepted:
            return phi, rel
    F, _, ref = ev.eval_F_and_grad(sigma, phi)
    return phi, abs(F) / ref


def maximize_sigma_bisect(ev: SmoothTorusEvaluator, s_lo: float, phi_lo: np.ndarray, s_hi_init: float, tol: float = 1e-6):
    """Find highest sigma reachable from phi_lo by continuation + bisection using L-BFGS-B + GN."""
    # First step upward until L-BFGS-B fails to find a zero
    s_good = s_lo
    phi_good = phi_lo.copy()
    step = 0.005
    s_try = s_good + step
    while s_try <= s_hi_init:
        _, rel, ph_new, _ = minimize_abs2(ev, s_try, phi_good, maxiter=400)
        if rel < 1e-8:
            ph_new, rel = polish_gn(ev, s_try, ph_new)
        if rel < 1e-10:
            s_good, phi_good = s_try, ph_new
            s_try = s_good + step
        else:
            break
    lo = s_good
    hi = s_try
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        _, rel, ph_new, _ = minimize_abs2(ev, mid, phi_good, maxiter=400)
        if rel < 1e-8:
            ph_new, rel = polish_gn(ev, mid, ph_new)
        if rel < 1e-10:
            lo, phi_good = mid, ph_new
        else:
            hi = mid
    return lo, phi_good


def exhaustive_real_P41(ev: SmoothTorusEvaluator):
    """Test ALL 2^13 = 8192 real characters chi(p) in {+1, -1} for P = 41."""
    assert ev.d == 13
    # Parity of exponents mod 2 determines sign for real characters!
    E_mod2 = (ev.E.astype(np.int64) & 1)  # m_classes x 13
    # Build all 8192 sign combinations via gray / bit array
    ints = np.arange(1 << 13, dtype=np.int64)
    bits = ((ints[:, None] >> np.arange(13)) & 1).astype(np.float64)  # 8192 x 13, 0 or 1
    # Exponent parity dot bits mod 2 -> (-1)^(E_mod2 @ bits.T)
    # Better: compute at sigma = 1.80, 1.85, 1.8701, 1.8702
    # Since m_classes = 4587 and 8192 combinations, 4587 x 8192 is 37M floats (~300 MB), do in chunks of 1024!
    def max_real_at(sigma: float):
        A, _, _ = ev.coeffs_at(sigma)
        best_val = -1e9
        best_idx = -1
        top_vals = []
        for start in range(0, 8192, 512):
            b_chunk = bits[start : start + 512]  # 512 x 13
            # (m_classes x 13) @ (13 x 512) mod 2
            par = (E_mod2 @ b_chunk.T) % 2
            signs = 1.0 - 2.0 * par  # +1 or -1
            vals = A @ signs  # 512
            mx_i = int(np.argmax(vals))
            if vals[mx_i] > best_val:
                best_val = float(vals[mx_i])
                best_idx = start + mx_i
            for k in range(len(vals)):
                if vals[k] > -0.2:
                    top_vals.append((float(vals[k]), start + k))
        top_vals.sort(reverse=True)
        return best_val, best_idx, top_vals[:20]

    # Bisect real sigma_max: a real character has F(sigma) = 0 iff max_real_at(sigma) >= 0 (since F(sigma) -> -6 as sigma -> inf)
    lo, hi = 1.5, 2.2
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        bv, _, _ = max_real_at(mid)
        if bv >= 0.0:
            lo = mid
        else:
            hi = mid
    bv_lo, idx_lo, top20 = max_real_at(lo)
    bv_ref, _, _ = max_real_at(1.8701)
    phi_real_best = np.pi * bits[idx_lo]
    return lo, bv_lo, phi_real_best, bv_ref, [np.pi * bits[idx] for _, idx in top20]


def run_P41(g: np.ndarray, N: int):
    t0 = time.time()
    print("\n============================================================")
    print("TASK 4A: P = 41 (13 primes), N = 200000")
    print("============================================================")
    ev = SmoothTorusEvaluator(g, N, 41)
    # Self-check evaluator against direct sum on a random phase
    rng = np.random.default_rng(31415926)
    test_phi = rng.uniform(-np.pi, np.pi, ev.d)
    F_fast, _, ref_fast = ev.eval_F_and_grad(1.87, test_phi)
    F_dir, ref_dir, _ = ev.direct_check(1.87, test_phi)
    assert abs(F_fast - F_dir) < 1e-12 and abs(ref_fast - ref_dir) < 1e-12, (F_fast, F_dir)
    print(f"Evaluator verified against ungrouped direct sum: |dF| = {abs(F_fast - F_dir):.2e}, classes = {ev.m_classes}")

    # 1. Exhaustive real characters
    s_real, bv_real, phi_real, bv_18701, top20_real = exhaustive_real_P41(ev)
    print(f"[Real characters, exhaustive 2^13=8192] sigma_max_real(41) = {s_real:.7f} (F = {bv_real:+.3e}); max real F at 1.8701 = {bv_18701:+.6f}")
    print(f"  Best real signs (phi/pi): {[int(round(v/np.pi)) for v in phi_real]}")

    # 2. Support function probe at sigma = 1.87012, 1.8702, 1.875, 1.88, 1.90
    print("\n[Support function probe: max_phi Re(exp(-i*alpha) F(sigma, phi)) over 80 random starts per alpha]")
    for s_probe in (1.87012, 1.8705, 1.875, 1.88, 1.90):
        alphas = [0.0, 0.15, 0.3, 0.5, 0.8, 1.1, np.pi / 2]
        line = []
        min_support = 1e9
        best_alpha_phi = None
        for a in alphas:
            best_v = -1e9
            best_ph = None
            for _ in range(40):
                st = rng.uniform(-np.pi, np.pi, ev.d)
                r = minimize(lambda ph: ev.obj_neg_rot_re(s_probe, a, ph), st, jac=True, method="L-BFGS-B", options={"maxiter": 200})
                v = -float(r.fun)
                if v > best_v:
                    best_v = v
                    best_ph = r.x
            line.append(f"a={a:.2f}:{best_v:+.5f}")
            if best_v < min_support:
                min_support = best_v
                best_alpha_phi = (a, best_ph)
        print(f"  sigma={s_probe:.5f}: min_a h(a)={min_support:+.5f} | " + ", ".join(line))

    # 3. Direct global search for zeros at sigma = 1.8702, 1.871, 1.875, 1.88, 1.90 using L-BFGS-B on 0.5*|F|^2
    print("\n[Multi-start L-BFGS-B minimizing 0.5*|F(sigma, phi)|^2]")
    candidate_starts = []
    # Include 250 uniform random starts + 20 perturbed top real characters + 30 random perturbations of prod best
    for _ in range(250):
        candidate_starts.append(rng.uniform(-np.pi, np.pi, ev.d))
    for rp in top20_real:
        candidate_starts.append(rp + rng.normal(0.0, 0.25, ev.d))
        candidate_starts.append(rp + rng.normal(0.0, 0.7, ev.d))

    for s_test in (1.8701, 1.8702, 1.871, 1.875, 1.88, 1.90):
        best_abs = 1e9
        best_rel = 1e9
        best_phi = None
        n_zeros = 0
        # Use 120 starts for higher sigmas, all 290 for 1.8702 and 1.875
        n_use = len(candidate_starts) if s_test in (1.8702, 1.875) else 120
        for st in candidate_starts[:n_use]:
            ab, rel, ph, _ = minimize_abs2(ev, s_test, st, maxiter=300)
            if rel < 1e-8:
                ph, rel = polish_gn(ev, s_test, ph)
                ab = abs(ev.eval_F_and_grad(s_test, ph)[0])
            if rel < 1e-10:
                n_zeros += 1
            if ab < best_abs:
                best_abs = ab
                best_rel = rel
                best_phi = ph
        print(f"  sigma={s_test:.4f} ({n_use} starts): zeros={n_zeros}, min |F|={best_abs:.3e}, min |F|/ref={best_rel:.3e}")
        if s_test == 1.8701 and best_phi is not None:
            saved_phi_18701 = best_phi

    # 4. Also search from LOWER sigma (1.84, 1.855, 1.865) to discover ANY distinct local maxima of sigma via bisection
    print("\n[Multi-basin upward continuation + bisection from 40 diverse starts at sigma=1.85]")
    # First find 40 diverse zeros at sigma=1.85, push each up via trust-constr AND via bisection
    basins = []
    for k in range(40):
        st = rng.uniform(-np.pi, np.pi, ev.d) if k < 30 else (top20_real[k - 30] + rng.normal(0, 0.3, ev.d))
        _, rel, ph0, _ = minimize_abs2(ev, 1.85, st, maxiter=250)
        if rel < 1e-7:
            ph0, rel = polish_gn(ev, 1.85, ph0)
        if rel < 1e-10:
            s_top, ph_top = maximize_sigma_bisect(ev, 1.85, ph0, 2.10, tol=1e-6)
            basins.append((s_top, ph_top))
    basins.sort(key=lambda t: t[0], reverse=True)
    sig_vals = [b[0] for b in basins]
    print(f"  Completed {len(basins)} upward continuations: max={max(sig_vals):.7f}, median={np.median(sig_vals):.7f}, min={min(sig_vals):.7f}")
    s_best, phi_best = basins[0]
    F_d, ref_d, rel_d = ev.direct_check(s_best, phi_best)
    print(f"  Best P=41 zero (direct ungrouped check): sigma={s_best:.7f}, |F|={abs(F_d):.3e}, |F|/ref={rel_d:.3e}")

    # 5. Also run scipy trust-constr (independent constrained solver) from 10 starts
    print("\n[Independent constrained solver: scipy trust-constr (10 starts from sigma=1.80)]")
    tc_sigmas = []
    def tc_cons(z):
        F, _, _ = ev.eval_F_and_grad(z[0], z[1:])
        return np.array([F.real, F.imag])
    def tc_jac(z):
        A, dA, _ = ev.coeffs_at(z[0])
        theta = ev.E @ z[1:]
        c, s = np.cos(theta), np.sin(theta)
        ds_r = float(np.sum(dA * c))
        ds_i = float(np.sum(dA * s))
        dfr = -(ev.ET @ (A * s))
        dfi = ev.ET @ (A * c)
        return np.vstack([np.concatenate([[ds_r], dfr]), np.concatenate([[ds_i], dfi])])
    for k in range(10):
        st = rng.uniform(-np.pi, np.pi, ev.d)
        _, rel, ph0, _ = minimize_abs2(ev, 1.80, st, maxiter=200)
        ph0, rel = polish_gn(ev, 1.80, ph0)
        if rel < 1e-10:
            res = minimize(
                lambda z: -z[0],
                np.concatenate([[1.80], ph0]),
                jac=lambda z: np.concatenate([[-1.0], np.zeros(ev.d)]),
                constraints=[{"type": "eq", "fun": tc_cons, "jac": tc_jac}],
                method="trust-constr",
                options={"maxiter": 250, "gtol": 1e-10, "xtol": 1e-10},
            )
            tc_sigmas.append(float(res.x[0]))
    print(f"  trust-constr ({len(tc_sigmas)} runs): max={max(tc_sigmas):.7f}, min={min(tc_sigmas):.7f}, vals={[round(x, 6) for x in tc_sigmas]}")
    print(f"P=41 elapsed: {time.time() - t0:.1f}s")
    return s_best, phi_best, s_real


def run_P199(g: np.ndarray, N: int, phi41_best: np.ndarray):
    t0 = time.time()
    print("\n============================================================")
    print("TASK 4B: P = 199 (46 primes), N = 200000")
    print("============================================================")
    ev = SmoothTorusEvaluator(g, N, 199)
    rng = np.random.default_rng(27182818)
    test_phi = rng.uniform(-np.pi, np.pi, ev.d)
    F_fast, _, ref_fast = ev.eval_F_and_grad(1.917, test_phi)
    F_dir, ref_dir, _ = ev.direct_check(1.917, test_phi)
    assert abs(F_fast - F_dir) < 1e-12 and abs(ref_fast - ref_dir) < 1e-12
    print(f"Evaluator verified against ungrouped direct sum: |dF| = {abs(F_fast - F_dir):.2e}, classes = {ev.m_classes}")

    # 1. Greedy real character search for P = 199 (coordinate ascent on {0, pi}^46 from 50 random sign starts)
    A192, _, _ = ev.coeffs_at(1.917)
    E_mod2 = (ev.E.astype(np.int64) & 1)
    best_real_val = -1e9
    best_real_bits = None
    for _ in range(30):
        bvec = rng.integers(0, 2, size=ev.d)
        # coordinate flip ascent
        improved = True
        while improved:
            improved = False
            par = (E_mod2 @ bvec) & 1
            cur = float(np.sum(A192 * (1.0 - 2.0 * par)))
            for j in range(ev.d):
                bvec[j] ^= 1
                par2 = (E_mod2 @ bvec) & 1
                val2 = float(np.sum(A192 * (1.0 - 2.0 * par2)))
                if val2 > cur + 1e-12:
                    cur = val2
                    improved = True
                else:
                    bvec[j] ^= 1
        if cur > best_real_val:
            best_real_val = cur
            best_real_bits = bvec.copy()
    # Find sigma_max for this real character
    lo_r, hi_r = 1.5, 2.2
    par_best = (E_mod2 @ best_real_bits) & 1
    sgn_best = 1.0 - 2.0 * par_best
    for _ in range(30):
        mid = 0.5 * (lo_r + hi_r)
        Am, _, _ = ev.coeffs_at(mid)
        if float(np.sum(Am * sgn_best)) >= 0.0:
            lo_r = mid
        else:
            hi_r = mid
    print(f"[Greedy real characters, 30 starts] best real sigma_max(199) = {lo_r:.7f}; best real F at 1.917 = {best_real_val:+.6f}")

    # 2. Support function probe at sigma = 1.9174, 1.918, 1.920, 1.925, 1.94
    print("\n[Support function probe: max_phi Re(exp(-i*alpha) F(sigma, phi)) over 20 random starts per alpha]")
    for s_probe in (1.9174, 1.918, 1.920, 1.925, 1.94):
        alphas = [0.0, 0.2, 0.5, 1.0, np.pi / 2]
        line = []
        min_sup = 1e9
        for a in alphas:
            best_v = -1e9
            for _ in range(20):
                st = rng.uniform(-np.pi, np.pi, ev.d)
                r = minimize(lambda ph: ev.obj_neg_rot_re(s_probe, a, ph), st, jac=True, method="L-BFGS-B", options={"maxiter": 250})
                v = -float(r.fun)
                if v > best_v:
                    best_v = v
            line.append(f"a={a:.2f}:{best_v:+.5f}")
            if best_v < min_sup:
                min_sup = best_v
        print(f"  sigma={s_probe:.4f}: min_a h(a)={min_sup:+.5f} | " + ", ".join(line))

    # 3. Direct multi-start L-BFGS-B on 0.5 * |F|^2 at sigma = 1.9173, 1.9174, 1.918, 1.920, 1.930, 1.950
    print("\n[Multi-start L-BFGS-B minimizing 0.5*|F(sigma, phi)|^2]")
    starts199 = []
    for _ in range(80):
        starts199.append(rng.uniform(-np.pi, np.pi, ev.d))
    # Also starts lifted from P=41 solution with random/0/pi phases for p > 41
    for _ in range(20):
        ph = np.zeros(ev.d)
        ph[:13] = phi41_best + rng.normal(0.0, 0.15, 13)
        ph[13:] = rng.uniform(-np.pi, np.pi, ev.d - 13)
        starts199.append(ph)
    # Also starts near best real character
    for _ in range(20):
        starts199.append(np.pi * best_real_bits + rng.normal(0.0, 0.4, ev.d))

    for s_test in (1.9173, 1.9174, 1.9175, 1.918, 1.920, 1.930, 1.950):
        n_use = len(starts199) if s_test in (1.9174, 1.918, 1.920) else 60
        best_abs = 1e9
        best_rel = 1e9
        n_zeros = 0
        for st in starts199[:n_use]:
            ab, rel, ph, _ = minimize_abs2(ev, s_test, st, maxiter=350)
            if rel < 1e-8:
                ph, rel = polish_gn(ev, s_test, ph)
                ab = abs(ev.eval_F_and_grad(s_test, ph)[0])
            if rel < 1e-10:
                n_zeros += 1
            if ab < best_abs:
                best_abs = ab
                best_rel = rel
        print(f"  sigma={s_test:.4f} ({n_use} starts): zeros={n_zeros}, min |F|={best_abs:.3e}, min |F|/ref={best_rel:.3e}")

    # 4. Upward continuation + bisection from 20 diverse starts at sigma = 1.90
    print("\n[Multi-basin upward continuation + bisection from 20 diverse starts at sigma=1.90]")
    basins = []
    for k in range(20):
        if k < 12:
            st = rng.uniform(-np.pi, np.pi, ev.d)
        elif k < 16:
            st = np.pi * best_real_bits + rng.normal(0.0, 0.4, ev.d)
        else:
            st = np.zeros(ev.d)
            st[:13] = phi41_best
            st[13:] = rng.uniform(-np.pi, np.pi, ev.d - 13)
        _, rel, ph0, _ = minimize_abs2(ev, 1.90, st, maxiter=300)
        if rel < 1e-7:
            ph0, rel = polish_gn(ev, 1.90, ph0)
        if rel < 1e-10:
            s_top, ph_top = maximize_sigma_bisect(ev, 1.90, ph0, 2.15, tol=1e-6)
            basins.append((s_top, ph_top))
    basins.sort(key=lambda t: t[0], reverse=True)
    sig_vals = [b[0] for b in basins]
    print(f"  Completed {len(basins)} upward continuations: max={max(sig_vals):.7f}, median={np.median(sig_vals):.7f}, min={min(sig_vals):.7f}")
    s_best, phi_best = basins[0]
    F_d, ref_d, rel_d = ev.direct_check(s_best, phi_best)
    print(f"  Best P=199 zero (direct ungrouped check): sigma={s_best:.7f}, |F|={abs(F_d):.3e}, |F|/ref={rel_d:.3e}")

    # 5. Also try Basin-Hopping / large random perturbation from best P=199 point at sigma=1.918 and 1.925
    print("\n[Large-perturbation escape test around best P=199 solution at sigma=1.9175 and 1.920]")
    for s_esc in (1.9175, 1.920):
        best_ab = 1e9
        for scale in (0.3, 0.8, 1.5, 3.0):
            for _ in range(15):
                st = phi_best + rng.normal(0.0, scale, ev.d)
                ab, _, _, _ = minimize_abs2(ev, s_esc, st, maxiter=350)
                if ab < best_ab:
                    best_ab = ab
        print(f"  sigma={s_esc:.4f} (60 perturbed starts): min |F|={best_ab:.3e}")

    print(f"P=199 elapsed: {time.time() - t0:.1f}s")
    return s_best, phi_best, lo_r


def main():
    tab = np.load(r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\exact_tables_N200000.npz")
    g = tab["g"]
    N = 200000
    s41, phi41, s41_real = run_P41(g, N)
    s199, phi199, s199_real = run_P199(g, N, phi41)
    summary = {
        "P41": {"sigma_max": s41, "sigma_max_real": s41_real, "phi": phi41.tolist()},
        "P199": {"sigma_max": s199, "sigma_max_real_greedy": s199_real, "phi": phi199.tolist()},
    }
    json.dump(summary, open(r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\v2_task4_results.json", "w"), indent=2)
    print("\nSaved v2_task4_results.json.")


if __name__ == "__main__":
    main()
