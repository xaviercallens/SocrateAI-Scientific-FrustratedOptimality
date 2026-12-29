"""VR-30 Task 3: Independent evaluation of reported zeros from g_P41_N200000.json and g_P199_N200000.json
for both x = g and x = b (NaCl directly), plus PB2 certified point check.
Direct sum over all 1 <= n <= N (no torus grouping, no producer imports)."""
import json
import math
import numpy as np


def direct_eval(x: np.ndarray, N: int, sigma: float, primes: list[int], phi: list[float]):
    """Direct evaluation of F(sigma, phi) = sum_{n<=N} x(n) (1 - n/N)^2 n^-sigma exp(i sum_p phi_p v_p(n)).
    Returns (F, sum_abs_weighted, sum_abs_unweighted, ratio_weighted, ratio_unweighted)."""
    assert len(primes) == len(phi)
    n = np.arange(1, N + 1, dtype=np.int64)
    # Compute phase theta(n) = sum_{p in primes} phi_p * v_p(n) directly by dividing out powers of p
    theta = np.zeros(N, dtype=np.float64)
    for p, ph in zip(primes, phi):
        if ph == 0.0:
            continue
        pk = p
        while pk <= N:
            theta[pk - 1 :: pk] += ph
            pk *= p
    nf = n.astype(np.float64)
    w = (1.0 - nf / float(N)) ** 2
    xn = x[1 : N + 1].astype(np.float64)
    ns = nf ** (-sigma)
    terms_w = xn * w * ns
    F_val = np.sum(terms_w * np.exp(1j * theta))
    ref_w = float(np.sum(np.abs(terms_w)))
    ref_unw = float(np.sum(np.abs(xn) * ns))
    return complex(F_val), ref_w, ref_unw, abs(F_val) / ref_w, abs(F_val) / ref_unw


def euler_factor_E(sigma: float, primes_torus: list[int], phi_torus: list[float], pmax: int = 200000) -> complex:
    """Evaluate E_phi(sigma) = (1 - chi(4) 4^-s) * prod_{p odd <= pmax} (1 - chi(p)^2 p^-2s)(1 - p chi(p)^2 p^-2s)."""
    phi_map = dict(zip(primes_torus, phi_torus))
    chi2 = np.exp(1j * phi_map.get(2, 0.0))
    val = 1.0 - (chi2 ** 2) * (4.0 ** (-sigma))
    is_prime = np.ones(pmax + 1, dtype=bool)
    is_prime[:2] = False
    for p in range(2, math.isqrt(pmax) + 1):
        if is_prime[p]:
            is_prime[p * p :: p] = False
    for p in range(3, pmax + 1):
        if is_prime[p]:
            ph = phi_map.get(p, 0.0)
            c2 = np.exp(2j * ph) if ph != 0.0 else 1.0
            p2s = float(p) ** (-2.0 * sigma)
            val *= (1.0 - c2 * p2s) * (1.0 - p * c2 * p2s)
    return complex(val)


def main():
    tab = np.load(r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\exact_tables_N200000.npz")
    g = tab["g"]
    b = tab["b"]

    files = [
        ("g_P41_N200000", r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\runs\g_P41_N200000.json"),
        ("g_P199_N200000", r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\runs\g_P199_N200000.json"),
        ("b_P41_N200000", r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\runs\b_P41_N200000.json"),
    ]

    for label, path in files:
        data = json.load(open(path, "r"))
        N = data["N"]
        primes = data["primes"]
        best = data["best"]
        sigma = best["sigma"]
        phi = best["phi"]
        print(f"=== {label}: P={data['P']} ({len(primes)} primes), N={N}, best.sigma={sigma}, slsqp_sigma={best['slsqp_sigma']:.8f}, producer rel_res={best['rel_residual']:.3e} ===")
        E_val = euler_factor_E(sigma, primes, phi)
        print(f"  Euler factor E_phi(sigma) = {E_val.real:.8f} + {E_val.imag:.8f}i, |E| = {abs(E_val):.8f}")
        for xname, xarr in (("g", g), ("b", b)):
            Fv, rw, ru, rat_w, rat_u = direct_eval(xarr, N, sigma, primes, phi)
            print(f"  x={xname}: F = ({Fv.real:+.4e}, {Fv.imag:+.4e}i), |F| = {abs(Fv):.4e}")
            print(f"       sum|x*w*n^-s| = {rw:.6f} -> |F|/sum|x*w*n^-s| = {rat_w:.4e}")
            print(f"       sum|x*n^-s|   = {ru:.6f} -> |F|/sum|x*n^-s|   = {rat_u:.4e}")
        # Also evaluate ratio G / (Z * E) at a nearby sigma if needed, and check all runs spread
        sigmas_all = [r.get("sigma") for r in data["runs"]]
        slsqp_all = [r.get("slsqp_sigma") for r in data["runs"]]
        res_all = [r.get("rel_residual") for r in data["runs"]]
        print(f"  All {len(data['runs'])} runs: sigma in [{min(sigmas_all)}, {max(sigmas_all)}], slsqp in [{min(slsqp_all):.7f}, {max(slsqp_all):.7f}], max rel_res = {max(res_all):.3e}")
        # Check whether all 64 runs converge to the same phi (up to sign/2pi)
        phis = np.array([r["phi"] for r in data["runs"]])
        p0 = phis[0]
        # distance mod 2pi to p0 or -p0
        def dist_mod2pi(a, b):
            d = (a - b + np.pi) % (2 * np.pi) - np.pi
            return np.linalg.norm(d, axis=1)
        d_pos = dist_mod2pi(phis, p0)
        d_neg = dist_mod2pi(phis, -p0)
        d_min = np.minimum(d_pos, d_neg)
        print(f"  Phi spread across 64 runs (min dist to +phi0 or -phi0 mod 2pi): max = {d_min.max():.4e}, median = {np.median(d_min):.4e}")
        print(f"  Runs closer to +phi0: {int(np.sum(d_pos <= d_neg))}, closer to -phi0: {int(np.sum(d_neg < d_pos))}")

    # Certified PB2 point check
    print("\n=== Certified PB2 point check (sigma = 1.855, N = 200000 and 100000) ===")
    cert_primes = [3, 5, 11, 17, 29, 41]
    cert_phi = [2.2236327585565, -3.1188028080534, 3.063003, 3.035994, 3.110900, 3.101266]
    for N_chk in (100000, 200000):
        for xname, xarr in (("g", g), ("b", b)):
            Fv, rw, ru, rat_w, rat_u = direct_eval(xarr, N_chk, 1.855, cert_primes, cert_phi)
            print(f"  N={N_chk}, x={xname}: |F|/sum|x*w*n^-s| = {rat_w:.4e}, |F|/sum|x*n^-s| = {rat_u:.4e}")


if __name__ == "__main__":
    main()
