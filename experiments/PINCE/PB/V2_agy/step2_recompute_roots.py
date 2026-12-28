"""Independent verifier script (Step 2 of VR-22):
Recompute the real roots of the twisted Dirichlet series F_chi(sigma) for the best
configurations of RESULT_PB.md (and EVALUATOR.md) using completely independent code:
  - Exact integer enumeration of r_3(n) WITHOUT FFT (via 2D sum-of-squares table + 1D loop).
  - Independent prime-factorization sieve for completely multiplicative chi(n).
  - Multiple smoothings DIFFERENT from Riesz-(1 - n/N)^2:
      1) Hann / raised-cosine window: w(n) = cos^2(pi * n / (2 * N))
      2) de la Vallee Poussin trapezoid: w(n) = 1 for n <= N/2, 2*(1 - n/N) for N/2 < n <= N
      3) Cesaro-1 (Fejer): w(n) = 1 - n/N
      4) Unsmoothed sharp cutoff: w(n) = 1
      (Plus Riesz-2 at N=50,000 and N=100,000 solely as a reference cross-check.)
  - Bisection to 1e-10 on the exact finite sum (after coarse bracket scan on [1.55, 2.40]).
  - Recompute the A2 negative control on [1.05, 2.40] at N = 50,000 across all 1024
    real configurations on the first 10 primes using Hann smoothing and de la Vallee Poussin
    smoothing (plus targeted configurations up to 12 primes).
"""
import itertools
import math
import time
import numpy as np


def exact_r3_no_fft(N: int) -> np.ndarray:
    """Exact integer r_3(0..N) by counting a^2 + b^2 first, then adding c^2."""
    R = math.isqrt(N)
    ks = np.arange(0, R + 1, dtype=np.int64)
    sq = ks * ks
    wt = np.where(ks == 0, 1, 2).astype(np.int64)
    # r2[m] = number of (a,b) in Z^2 with a^2 + b^2 = m
    r2 = np.zeros(N + 1, dtype=np.int64)
    for i in range(R + 1):
        s2 = int(sq[i])
        w_i = int(wt[i])
        limit = N - s2
        mask = sq <= limit
        np.add.at(r2, s2 + sq[mask], w_i * wt[mask])
    r3 = np.zeros(N + 1, dtype=np.int64)
    for i in range(R + 1):
        s2 = int(sq[i])
        w_i = int(wt[i])
        r3[s2:] += w_i * r2[: N + 1 - s2]
    return r3


def build_crystal_b(kind: str, r3: np.ndarray) -> np.ndarray:
    N = len(r3) - 1
    idx = np.arange(N + 1, dtype=np.int64)
    if kind == "nacl":
        b = np.where(idx % 2 == 0, r3, -r3)
    elif kind == "cscl":
        b = np.zeros(N + 1, dtype=np.int64)
        b[::4] = r3[: N // 4 + 1]
        b -= np.where(idx % 8 == 3, r3, 0)
    elif kind == "zns":
        b = np.zeros(N + 1, dtype=np.int64)
        b[::8] = r3[: N // 8 * 2 + 1 : 2]
        b -= np.where(idx % 8 == 3, r3 // 2, 0)
    else:
        raise ValueError(kind)
    b[0] = 0
    return b


def build_chi(N: int, neg_primes: list[int]) -> np.ndarray:
    """Completely multiplicative chi(1..N) with chi(p) = -1 for p in neg_primes, +1 otherwise."""
    chi = np.ones(N + 1, dtype=np.int8)
    chi[0] = 0
    for p in neg_primes:
        pk = p
        while pk <= N:
            chi[pk::pk] = -chi[pk::pk]
            pk *= p
    return chi


def smooth_weights(N: int, scheme: str) -> np.ndarray:
    u = np.arange(1, N + 1, dtype=np.float64) / float(N)
    if scheme == "hann":
        return np.cos(0.5 * math.pi * u) ** 2
    if scheme == "dvp":
        return np.where(u <= 0.5, 1.0, 2.0 * (1.0 - u))
    if scheme == "cesaro1":
        return 1.0 - u
    if scheme == "sharp":
        return np.ones_like(u)
    if scheme == "riesz2":
        return (1.0 - u) ** 2
    raise ValueError(scheme)


def find_largest_root(coeff_1_to_N: np.ndarray, weights: np.ndarray, lo: float = 1.55, hi: float = 2.40) -> tuple[float | None, float | None]:
    """Find largest real root on [lo, hi] by fine grid bracket + 45-step bisection, also return derivative F'(root)."""
    N = len(coeff_1_to_N)
    ns = np.arange(1, N + 1, dtype=np.float64)
    log_ns = np.log(ns)
    cw = coeff_1_to_N.astype(np.float64) * weights

    grid = np.linspace(lo, hi, 341)
    # Evaluate on grid in chunks to keep memory modest
    vals = np.zeros_like(grid)
    chunk = 10000
    for start in range(0, N, chunk):
        end = min(N, start + chunk)
        vals += cw[start:end] @ np.exp(-np.outer(log_ns[start:end], grid))

    s = np.sign(vals)
    crossings = np.nonzero(s[:-1] * s[1:] <= 0)[0]
    if len(crossings) == 0:
        return None, None
    idx = int(crossings[-1])
    a, b = float(grid[idx]), float(grid[idx + 1])
    fa = float(vals[idx])
    for _ in range(45):
        mid = 0.5 * (a + b)
        fm = float(np.dot(cw, np.exp(-log_ns * mid)))
        if (fa <= 0.0 <= fm) or (fm <= 0.0 <= fa):
            b = mid
        else:
            a, fa = mid, fm
    root = 0.5 * (a + b)
    deriv = float(np.dot(-cw * log_ns, np.exp(-log_ns * root)))
    return root, deriv


def run_a2_control(N: int) -> None:
    print(f"\n=== A2 Negative Control (N = {N}) ===")
    # Independent A2 coefficient generation via multiplicative formula on prime powers
    # A2 zeta = 6 * zeta(s) * L(s, chi_-3), so r_A2(n) = 6 * sum_{d|n} chi_-3(d)
    b_a2 = np.zeros(N + 1, dtype=np.int64)
    for d in range(1, N + 1):
        rem = d % 3
        if rem == 1:
            b_a2[d::d] += 6
        elif rem == 2:
            b_a2[d::d] -= 6

    primes10 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    # Precompute prime valuation parity bitmask for fast independent evaluation
    parity_mask = np.zeros(N + 1, dtype=np.int32)
    for bit, p in enumerate(primes10):
        pk = p
        while pk <= N:
            parity_mask[pk::pk] ^= (1 << bit)
            pk *= p

    grid = np.linspace(1.05, 2.40, 271)
    ns = np.arange(1, N + 1, dtype=np.float64)
    log_ns = np.log(ns)

    for scheme in ("hann", "dvp", "cesaro1", "sharp"):
        w = smooth_weights(N, scheme)
        bw = b_a2[1:].astype(np.float64) * w
        # Group by the 1024 parity classes of primes10!
        # Wait: sum_{n: mask(n)==m} bw[n] * n^(-sigma) makes checking ALL 1024 configs instantaneous and exact!
        class_curves = np.zeros((1024, len(grid)), dtype=np.float64)
        pm = parity_mask[1:]
        chunk = 10000
        for start in range(0, N, chunk):
            end = min(N, start + chunk)
            mat = np.exp(-np.outer(log_ns[start:end], grid)) * bw[start:end, None]
            np.add.at(class_curves, pm[start:end], mat)

        # Popcount parity table (1024 x 1024 Walsh-Hadamard sign matrix)
        idx1024 = np.arange(1024, dtype=np.int32)
        pop = np.zeros((1024, 1024), dtype=np.float64)
        for c in range(1024):
            # bitwise popcount parity of (c & m)
            x = c & idx1024
            x ^= x >> 8
            x ^= x >> 4
            x ^= x >> 2
            x ^= x >> 1
            pop[c] = np.where((x & 1) == 1, -1.0, 1.0)

        all_curves = pop @ class_curves  # (1024, len(grid))
        min_per_cfg = np.min(all_curves, axis=1)
        max_per_cfg = np.max(all_curves, axis=1)
        sign_changes = int(np.sum(min_per_cfg * max_per_cfg <= 0.0))
        global_min = float(np.min(all_curves))
        min_cfg_idx = int(np.argmin(min_per_cfg))
        neg_p = [primes10[i] for i in range(10) if (min_cfg_idx >> i) & 1]
        print(
            f"  scheme={scheme:8s}: sign_changes={sign_changes}/1024 on [1.05, 2.40], "
            f"global_min(F_chi)={global_min:+.6f} (at neg_primes={neg_p})"
        )


def main() -> None:
    t0 = time.time()
    configs = [
        ("nacl", [3, 5, 11, 17, 29], 1.8028, "RESULT_PB best NaCl"),
        ("cscl", [7, 11, 17, 19, 23, 31], 2.1281, "RESULT_PB best CsCl (12 primes)"),
        ("zns", [2, 3, 17], 1.9422, "RESULT_PB best ZnS"),
        ("cscl", [11], 1.8828, "RESULT_PB/EVALUATOR CsCl 1-prime"),
        ("cscl", [7, 11, 19], 2.1145, "EVALUATOR CsCl 3-prime"),
    ]

    for N in (50000, 100000):
        print(f"=== Crystal Twisted Roots at N = {N} ===")
        r3 = exact_r3_no_fft(N)
        crystals = {k: build_crystal_b(k, r3) for k in ("nacl", "cscl", "zns")}
        for kind, neg_p, claimed, label in configs:
            chi = build_chi(N, neg_p)
            c = (crystals[kind] * chi)[1:]
            print(f"\n  [{label}] crystal={kind}, neg_primes={neg_p}, claimed={claimed:.4f}")
            for scheme in ("hann", "dvp", "cesaro1", "sharp", "riesz2"):
                w = smooth_weights(N, scheme)
                root, deriv = find_largest_root(c, w)
                if root is None:
                    print(f"    scheme={scheme:8s}: NO ROOT on [1.55, 2.40]")
                else:
                    diff = root - claimed
                    within = abs(diff) <= 0.005
                    print(
                        f"    scheme={scheme:8s}: root={root:.6f}  (diff vs claimed: {diff:+.6f}, "
                        f"|diff|<=0.005? {within})  F'(root)={deriv:+.4f}"
                    )

    run_a2_control(50000)
    print(f"\nElapsed: {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
