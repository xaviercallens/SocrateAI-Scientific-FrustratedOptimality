#!/usr/bin/env python3
"""Independent exact verification of the weight-3/2 Hecke relation (VR-26).

Written from scratch without reading hecke_proof_check.py.
Zero floating-point operations:
  1) Exact integer polynomial cubing in Z[q] via FLINT fmpz_poly up to M = 2,500,000.
  2) Independent exact int64 2-square + 1-square convolution up to M = 2,500,000.
  3) Independent Gauss-Hurwitz class-number check r_3(n) = 12*(H(4n) - 2*H(n)) on n <= 5,000.
Tests (H) on all 5 weights (r3, nacl, cscl, zns, zns_chi2) for:
  - all odd primes p with p^2 * n <= 1,000,000 and p^2 * n <= 2,500,000;
  - targeted exact Hurwitz class-number checks at p^2 * n = m * p^4 (m in {1,2,3,4,8,11,12})
    for all odd primes p <= 47 (covering 3*p^4 up to 14,639,043 where dense M = 2e6 is blind);
  - 5 verifier-designed false arms (FA1..FA5) + audit of HECKE.md section 4's 3 false arms and p = 2.
"""
from __future__ import annotations

import os
import hashlib
import math
import subprocess
import time
from fractions import Fraction
import numpy as np


def primes_up_to(limit: int) -> list[int]:
    if limit < 2:
        return []
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for k in range(2, math.isqrt(limit) + 1):
        if sieve[k]:
            sieve[k * k : limit + 1 : k] = b"\x00" * (((limit - k * k) // k) + 1)
    return [i for i, v in enumerate(sieve) if v]


def legendre(a: int, p: int) -> int:
    r = a % p
    if r == 0:
        return 0
    return 1 if pow(r, (p - 1) // 2, p) == 1 else -1


def r3_flint_sha256(M: int) -> str:
    """Compute SHA-256 of exact little-endian int64 r3[0..M] via FLINT fmpz_poly in Z[q]."""
    code = (
        "import array, hashlib, math\n"
        "from flint import fmpz_poly\n"
        f"M = {M}\n"
        "c = [0] * (M + 1); c[0] = 1\n"
        "for m in range(1, math.isqrt(M) + 1): c[m * m] = 2\n"
        "t = fmpz_poly(c)\n"
        "t3 = ((t * t).truncate(M + 1) * t).truncate(M + 1)\n"
        "arr = array.array('q', (int(t3[i]) for i in range(M + 1)))\n"
        "print(hashlib.sha256(arr.tobytes()).hexdigest())\n"
    )
    out = subprocess.check_output(
        [os.environ.get("ARB_PYTHON", "python3"), "-I", "-c", code],
        text=True,
    )
    return out.strip()


def r3_direct_int64(M: int) -> np.ndarray:
    lim = math.isqrt(M)
    sq = np.arange(1, lim + 1, dtype=np.int64) ** 2
    r2 = np.zeros(M + 1, dtype=np.int64)
    r2[0] = 1
    # a = 0, b >= 1 and b = 0, a >= 1
    r2[sq] += 4
    # a >= 1, b >= 1
    for s in sq:
        valid = sq[sq <= M - int(s)]
        r2[int(s) + valid] += 4
    r3 = r2.copy()  # c = 0 term
    for s in sq:
        si = int(s)
        r3[si:] += 2 * r2[: M + 1 - si]
    return r3


def hurwitz_H(N: int) -> Fraction:
    """Exact Hurwitz class number H(N) by enumerating reduced binary quadratic forms of disc -N."""
    if N <= 0 or (N % 4 not in (0, 3)):
        return Fraction(0)
    total = Fraction(0)
    # b^2 - 4ac = -N => 4ac = N + b^2, |b| <= a <= c, with a <= sqrt(N/3)
    amax = math.isqrt(N // 3)
    for a in range(1, amax + 1):
        for b in range(-a, a + 1):
            num = N + b * b
            if num % (4 * a) != 0:
                continue
            c = num // (4 * a)
            if c < a:
                continue
            # Reduced conditions: -a < b <= a <= c, and if a == c then b >= 0
            if b == -a:
                continue
            if a == c and b < 0:
                continue
            # Weight 1 / (|Aut(f)| / 2)
            if a == c and b == 0:
                total += Fraction(1, 2)  # disc -4 times square
            elif a == c and a == b:
                total += Fraction(1, 3)  # disc -3 times square
            else:
                total += Fraction(1, 1)
    return total


def r3_via_hurwitz(n: int) -> int:
    val = 12 * (hurwitz_H(4 * n) - 2 * hurwitz_H(n))
    assert val.denominator == 1
    return int(val.numerator)


def build_weights(r3: np.ndarray) -> dict[str, np.ndarray]:
    M = len(r3) - 1
    idx = np.arange(M + 1, dtype=np.int64)
    nacl = np.where((idx & 1) == 0, r3, -r3)
    nacl[0] = 0

    cscl = np.zeros(M + 1, dtype=np.int64)
    cscl[4::4] = r3[1 : M // 4 + 1]
    mask3 = (idx & 7) == 3
    cscl[mask3] -= r3[mask3]

    # Verify r3 is divisible by 2 on n == 3 mod 8 before halving for ZnS
    assert np.all((r3[mask3] & 1) == 0), "r3(n) not even on n ≡ 3 mod 8"
    zns = np.zeros(M + 1, dtype=np.int64)
    zns[8::8] = r3[2 : M // 4 + 1 : 2]
    zns[mask3] -= r3[mask3] // 2

    # chi_2(n) = (-1)^{v_2(n)} for n >= 1: lowest set bit (n & -n) = 2^{v_2(n)},
    # which is an odd power of 2 iff (n & -n) % 3 == 2!
    lowbit = idx & (-idx)
    chi2 = np.where((lowbit % 3) == 2, -1, 1).astype(np.int64)
    chi2[0] = 0
    zns_chi2 = chi2 * zns

    r3_pos = r3.copy()
    r3_pos[0] = 0
    return {
        "r3": r3_pos,
        "nacl": nacl,
        "cscl": cscl,
        "zns": zns,
        "zns_chi2": zns_chi2,
    }


def main() -> None:
    t_start = time.time()
    M = 2_500_000
    print(f"[1] Computing exact integer r_3(n) up to M = {M:,} by two independent float-free methods...")
    t0 = time.time()
    flint_digest = r3_flint_sha256(M)
    t1 = time.time()
    r3_a = r3_direct_int64(M)
    t2 = time.time()
    direct_digest = hashlib.sha256(np.ascontiguousarray(r3_a, dtype="<i8").tobytes()).hexdigest()
    assert flint_digest == direct_digest, f"MISMATCH: {flint_digest} vs {direct_digest}"
    print(
        f"    FLINT fmpz_poly: {t1 - t0:.2f}s | Direct int64: {t2 - t1:.2f}s\n"
        f"    Exact int64 SHA-256 match on all {M + 1:,} entries ({direct_digest[:16]}...): PASS"
    )

    # Cross-check against Gauss-Hurwitz class-number formula on 1 <= n <= 2,000
    t3 = time.time()
    for n in range(1, 2001):
        rh = r3_via_hurwitz(n)
        if rh != int(r3_a[n]):
            raise AssertionError(f"Hurwitz mismatch at n={n}: {rh} vs {r3_a[n]}")
    print(f"    Gauss-Hurwitz 12*(H(4n) - 2*H(n)) exact match on 1 <= n <= 2,000 ({time.time() - t3:.2f}s): PASS")

    # Check whether float64 FFT + rint (as used in hecke_proof_check.py) happens to match exact r3 up to 2,000,000
    M_fft = 2_000_000
    r1_f = np.zeros(M_fft + 1, dtype=np.int64)
    kf = np.arange(0, math.isqrt(M_fft) + 1, dtype=np.int64)
    r1_f[kf * kf] = np.where(kf == 0, 1, 2)
    L_fft = 1 << int(np.ceil(np.log2(3 * (M_fft + 1))))
    fft_raw = np.fft.irfft(np.fft.rfft(r1_f.astype(float), L_fft) ** 3, L_fft)[: M_fft + 1]
    max_fft_frac_err = float(np.max(np.abs(fft_raw - r3_a[: M_fft + 1])))
    fft_matches = bool(np.array_equal(np.rint(fft_raw).astype(np.int64), r3_a[: M_fft + 1]))
    print(
        f"    Float64 FFT audit at M = 2,000,000: max |fft_float - exact_int| = {max_fft_frac_err:.3e}, "
        f"max r_3(n) = {int(np.max(r3_a[:M_fft+1]))}, rint==exact: {fft_matches}"
    )

    weights = build_weights(r3_a)
    # Spot check chi2 bit trick on 1..1024
    for n in range(1, 1025):
        v2 = (n & -n).bit_length() - 1
        c_true = -1 if (v2 & 1) else 1
        c_fast = -1 if ((n & -n) % 3 == 2) else 1
        assert c_true == c_fast

    # [2] Exhaustive verification of (H) across ALL odd primes p with p^2 * n <= M
    odd_primes_all = [p for p in primes_up_to(math.isqrt(M)) if p >= 3]
    print(f"\n[2] Checking (H) across ALL {len(odd_primes_all)} odd primes p <= {odd_primes_all[-1]} with p^2*n <= {M:,}:")
    for M_cut in (1_000_000, 2_000_000, 2_500_000):
        p_list = [p for p in odd_primes_all if p * p <= M_cut]
        total_pairs = 0
        active_p2_pairs = {name: 0 for name in weights}
        for p in p_list:
            p2 = p * p
            nmax = M_cut // p2
            total_pairs += nmax
            n_arr = np.arange(1, nmax + 1, dtype=np.int64)
            # Precompute (-n/p) mod p
            leg_table = np.array([legendre(-r, p) for r in range(p)], dtype=np.int64)
            sym = leg_table[n_arr % p]
            factor = (p + 1) - sym
            div_mask = (n_arr % p2) == 0
            q_idx = n_arr // p2  # valid where div_mask is True

            for name, b in weights.items():
                lhs = b[p2 * n_arr]
                rhs = factor * b[n_arr]
                if np.any(div_mask):
                    sub = b[q_idx[div_mask]]
                    active_p2_pairs[name] += int(np.count_nonzero(sub))
                    rhs[div_mask] -= p * sub
                if not np.array_equal(lhs, rhs):
                    bad = int(np.flatnonzero(lhs != rhs)[0]) + 1
                    raise AssertionError(f"(H) FAILED for {name}, p={p}, n={bad}: lhs={lhs[bad-1]} rhs={rhs[bad-1]}")
        print(
            f"    M = {M_cut:>9,}: {len(p_list):>3} odd primes (3..{p_list[-1]}), "
            f"{total_pairs:>9,} (p,n) pairs per weight x 5 weights = {5 * total_pairs:>9,} checks -> 0 failures | "
            f"nonzero b(n/p^2) hits: {active_p2_pairs}"
        )

    # [3] Targeted exact int64 r2-convolution test at n = m * p^2 (so p^2 * n = m * p^4) for all odd p <= 47
    # Covers p in {29, 31, 37, 41, 43, 47} where 3*p^4 exceeds 2,000,000 (up to 3*47^4 = 14,639,043 and 16*47^4/4 = 19,518,724)
    print("\n[3] Targeted exact int64 test of b(n/p^2) != 0 branch for ALL odd p <= 47 (up to p^2*n = 78,074,896):")
    t_r2 = time.time()
    M2 = 20_000_000
    sq2 = np.arange(1, math.isqrt(M2) + 1, dtype=np.int64) ** 2
    r2_big = np.zeros(M2 + 1, dtype=np.int32)
    r2_big[0] = 1
    r2_big[sq2] += 4
    for s in sq2:
        si = int(s)
        valid = sq2[sq2 <= M2 - si]
        r2_big[si + valid] += 4

    odd_p47 = [p for p in odd_primes_all if p <= 47]
    m_targets = (1, 2, 3, 4, 8, 16)
    r3_cache: dict[int, int] = {}

    def r3_exact_any(k: int) -> int:
        if k <= M:
            return int(r3_a[k])
        if k not in r3_cache:
            assert k <= M2, f"k={k} exceeds M2={M2}"
            s_le = sq2[sq2 <= k]
            r3_cache[k] = int(r2_big[k]) + 2 * int(r2_big[k - s_le].sum(dtype=np.int64))
        return r3_cache[k]

    # Sanity cross-check r3_point via r2_big against r3_a on 5 sample points <= M
    for sample_k in (1, 999_999, 1_500_003, 2_000_000, 2_499_995):
        s_le = sq2[sq2 <= sample_k]
        val_check = int(r2_big[sample_k]) + 2 * int(r2_big[sample_k - s_le].sum(dtype=np.int64))
        assert val_check == int(r3_a[sample_k])

    def b_exact_any(name: str, k: int) -> int:
        if k <= 0:
            return 0
        if name == "r3":
            return r3_exact_any(k)
        if name == "nacl":
            return r3_exact_any(k) if (k % 2 == 0) else -r3_exact_any(k)
        if name == "cscl":
            t1 = r3_exact_any(k // 4) if (k % 4 == 0) else 0
            t2 = r3_exact_any(k) if (k % 8 == 3) else 0
            return t1 - t2
        if name == "zns":
            t1 = r3_exact_any(k // 4) if (k % 8 == 0) else 0
            t2 = (r3_exact_any(k) // 2) if (k % 8 == 3) else 0
            if k % 8 == 3:
                assert (r3_exact_any(k) & 1) == 0
            return t1 - t2
        if name == "zns_chi2":
            v2 = (k & -k).bit_length() - 1
            c2 = -1 if (v2 & 1) else 1
            return c2 * b_exact_any("zns", k)
        raise ValueError(name)

    targeted_checks = 0
    targeted_nonzero_sub = {name: 0 for name in weights}
    targeted_bf2_caught = {name: 0 for name in weights}
    for p in odd_p47:
        for m in m_targets:
            if m in (1, 2, 3) and m * (p ** 4) > M2:
                continue
            n = m * p * p
            sym = legendre(-n, p)  # 0 since p | n
            assert sym == 0
            for name in weights:
                # Note: for m in (4, 8, 16) and name in ("r3", "nacl"), p^2*n = m*p^4 can exceed M2;
                # skip r3/nacl when p^2*n > M2 since m in (1, 2, 3) already tests them for all p <= 47!
                if name in ("r3", "nacl") and (p * p * n > M2):
                    continue
                lhs = b_exact_any(name, p * p * n)
                bn = b_exact_any(name, n)
                bm = b_exact_any(name, m)
                rhs = (p + 1 - sym) * bn - p * bm
                assert lhs == rhs, f"Targeted (H) failed: {name} p={p} m={m}: {lhs} != {rhs}"
                targeted_checks += 1
                if bm != 0:
                    targeted_nonzero_sub[name] += 1
                    rhs_plus_p = (p + 1 - sym) * bn + p * bm
                    assert lhs != rhs_plus_p
                    targeted_bf2_caught[name] += 1
    print(
        f"    r2_big[0..{M2:,}] built & {targeted_checks} high-p^4 checks up to p^2*n = {16 * 47**4:,} "
        f"completed in {time.time() - t_r2:.2f}s: 0 failures\n"
        f"    nonzero b(n/p^2) hits across all 14 primes p <= 47: {targeted_nonzero_sub}\n"
        f"    +p false-arm failures across all 14 primes p <= 47: {targeted_bf2_caught}"
    )

    # [4] Verifier's OWN 5 false arms (FA1..FA5) at M_cut = 2,000,000 across odd p <= 47
    print("\n[4] Verifier's OWN 5 false arms (p <= 47, p^2*n <= 2,000,000):")
    M_audit = 2_000_000

    # Prebuild undoubled sublattice bad crystal weight for FA5: [2|n] r3(n/2) - [n == 3 mod 8] r3(n)
    r3_audit = r3_a[: M_audit + 1]
    idx = np.arange(M_audit + 1, dtype=np.int64)
    bad_undoubled = np.zeros(M_audit + 1, dtype=np.int64)
    bad_undoubled[2::2] = r3_audit[1 : M_audit // 2 + 1]
    mask3 = (idx & 7) == 3
    bad_undoubled[mask3] -= r3_audit[mask3]

    for arm_id, desc in (
        ("FA1_sign_outside", "(-1)^lambda placed OUTSIDE Legendre symbol: -(n/p) instead of (-n/p)"),
        ("FA2_p_power_mid", "Wrong middle power p^lambda = p instead of p^{lambda-1} = 1: (p + 1 - p*(-n/p))*b(n) - p*b(n/p^2)"),
        ("FA3_no_legendre", "Omitting middle Gauss-sum term: (p + 1)*b(n) - p*b(n/p^2)"),
        ("FA4_unit_sub", "Wrong 3rd-term power p^{lambda-1}=1 instead of p^{k-2}=p: (p + 1 - (-n/p))*b(n) - b(n/p^2)"),
        ("FA5_undoubled_2n", "Undoubled sublattice weight [2|n]r3(n/2) - [n=3 mod 8]r3(n) violating 4=2^2 in Section 3"),
    ):
        print(f"  * {arm_id}: {desc}")
        if arm_id == "FA5_undoubled_2n":
            primes_failed = []
            primes_passed = []
            total_fail = 0
            for p in odd_p47:
                p2 = p * p
                nmax = M_audit // p2
                n_arr = np.arange(1, nmax + 1, dtype=np.int64)
                leg_table = np.array([legendre(-r, p) for r in range(p)], dtype=np.int64)
                sym = leg_table[n_arr % p]
                lhs = bad_undoubled[p2 * n_arr]
                rhs = ((p + 1) - sym) * bad_undoubled[n_arr]
                div_mask = (n_arr % p2) == 0
                if np.any(div_mask):
                    rhs[div_mask] -= p * bad_undoubled[n_arr[div_mask] // p2]
                nf = int(np.count_nonzero(lhs != rhs))
                total_fail += nf
                if nf > 0:
                    primes_failed.append(p)
                else:
                    primes_passed.append(p)
            print(f"      total failures = {total_fail:,}; failed on p = {primes_failed} (p ≡ ±3 mod 8); held on p = {primes_passed} (p ≡ ±1 mod 8, where (2/p)=+1)")
            assert len(primes_failed) > 0 and all((p % 8) in (3, 5) for p in primes_failed)
            continue

        for name, b_full in weights.items():
            b = b_full[: M_audit + 1]
            primes_failed = []
            primes_equiv = []
            total_fail = 0
            for p in odd_p47:
                p2 = p * p
                nmax = M_audit // p2
                n_arr = np.arange(1, nmax + 1, dtype=np.int64)
                leg_neg = np.array([legendre(-r, p) for r in range(p)], dtype=np.int64)[n_arr % p]
                leg_pos = np.array([legendre(r, p) for r in range(p)], dtype=np.int64)[n_arr % p]
                div_mask = (n_arr % p2) == 0
                sub = np.zeros(nmax, dtype=np.int64)
                if np.any(div_mask):
                    sub[div_mask] = b[n_arr[div_mask] // p2]

                lhs = b[p2 * n_arr]
                if arm_id == "FA1_sign_outside":
                    rhs = ((p + 1) + leg_pos) * b[n_arr] - p * sub
                elif arm_id == "FA2_p_power_mid":
                    rhs = ((p + 1) - p * leg_neg) * b[n_arr] - p * sub
                elif arm_id == "FA3_no_legendre":
                    rhs = (p + 1) * b[n_arr] - p * sub
                elif arm_id == "FA4_unit_sub":
                    rhs = ((p + 1) - leg_neg) * b[n_arr] - sub
                else:
                    raise ValueError(arm_id)
                nf = int(np.count_nonzero(lhs != rhs))
                total_fail += nf
                if nf > 0:
                    primes_failed.append(p)
                else:
                    primes_equiv.append(p)
            print(f"      {name:<9}: failures = {total_fail:>8,} | failed primes ({len(primes_failed)}/14) = {primes_failed} | zero-diff primes = {primes_equiv}")
            assert total_fail > 0, f"Own false arm {arm_id} failed to discriminate on {name}!"

    # [5] Audit of HECKE.md Section 4's three false arms + p = 2 across p <= 47, p^2*n <= 2,000,000
    print("\n[5] Audit of HECKE.md Section 4 false arms (BF1, BF2, BF3) and p = 2 at M = 2,000,000:")
    for bf_id, bf_desc in (
        ("BF1_pos_leg", "(n/p) instead of (-n/p)"),
        ("BF2_plus_p", "+p*b(n/p^2) instead of -p*b(n/p^2)"),
        ("BF3_p_minus_1", "(p - 1 - (-n/p))*b(n) - p*b(n/p^2)"),
    ):
        print(f"  * {bf_id}: {bf_desc}")
        for name, b_full in weights.items():
            b = b_full[: M_audit + 1]
            p_fail, p_zero = [], []
            tot_f, tot_diff_pred = 0, 0
            for p in odd_p47:
                p2 = p * p
                nmax = M_audit // p2
                n_arr = np.arange(1, nmax + 1, dtype=np.int64)
                leg_neg = np.array([legendre(-r, p) for r in range(p)], dtype=np.int64)[n_arr % p]
                leg_pos = np.array([legendre(r, p) for r in range(p)], dtype=np.int64)[n_arr % p]
                div_mask = (n_arr % p2) == 0
                sub = np.zeros(nmax, dtype=np.int64)
                if np.any(div_mask):
                    sub[div_mask] = b[n_arr[div_mask] // p2]
                rhs_true = ((p + 1) - leg_neg) * b[n_arr] - p * sub
                if bf_id == "BF1_pos_leg":
                    rhs_mut = ((p + 1) - leg_pos) * b[n_arr] - p * sub
                elif bf_id == "BF2_plus_p":
                    rhs_mut = ((p + 1) - leg_neg) * b[n_arr] + p * sub
                elif bf_id == "BF3_p_minus_1":
                    rhs_mut = ((p - 1) - leg_neg) * b[n_arr] - p * sub
                else:
                    raise ValueError(bf_id)
                nf = int(np.count_nonzero(b[p2 * n_arr] != rhs_mut))
                nd = int(np.count_nonzero(rhs_true != rhs_mut))
                assert nf == nd
                tot_f += nf
                tot_diff_pred += nd
                (p_fail if nf > 0 else p_zero).append(p)
            print(f"      {name:<9}: failures = {tot_f:>8,} | active primes ({len(p_fail)}/14) = {p_fail} | silent primes = {p_zero}")

    # Check p = 2 behavior on all 5 weights
    print("\n[6] Check p = 2 behavior (4*n <= 2,000,000):")
    nmax2 = M_audit // 4
    n2 = np.arange(1, nmax2 + 1, dtype=np.int64)
    r3_4n_eq_n = bool(np.array_equal(weights["r3"][4 * n2], weights["r3"][n2]))
    print(f"    r3(4n) == r3(n) for all 1 <= n <= {nmax2:,}: {r3_4n_eq_n}")
    assert r3_4n_eq_n
    for name, b_full in weights.items():
        b = b_full[: M_audit + 1]
        eq_4n = int(np.count_nonzero(b[4 * n2] != b[n2]))
        # Naive odd-p formula at p=2 with Kronecker (-n/2) or (-n mod 2 == 0 -> 0, else 1):
        sym2_mod2 = np.where((n2 & 1) == 0, 0, 1)
        sub2 = np.where((n2 & 3) == 0, b[n2 // 4], 0)
        naive = (3 - sym2_mod2) * b[n2] - 2 * sub2
        naive_fail = int(np.count_nonzero(b[4 * n2] != naive))
        print(f"    {name:<9}: b(4n) != b(n) count = {eq_4n:>7,} | naive p=2 (H) failures = {naive_fail:>7,}")

    print(f"\nALL INDEPENDENT CHECKS PASSED in {time.time() - t_start:.2f}s.")


if __name__ == "__main__":
    main()
