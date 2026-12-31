"""VR-30 Task 2: Independent exact-integer verification of r3, g = b * c, and identity S up to N = 200000.
Does NOT import any producer module. No FFT used anywhere."""
import math
import time
import numpy as np
from flint import fmpz_poly

N = 200000


def exact_r3_flint(nmax: int) -> np.ndarray:
    """Exact integer r3(0..nmax) via FLINT fmpz_poly (theta^3 mod q^(nmax+1))."""
    m = math.isqrt(nmax)
    coeffs = [0] * (nmax + 1)
    coeffs[0] = 1
    for k in range(1, m + 1):
        coeffs[k * k] = 2
    p = fmpz_poly(coeffs)
    # Use truncated multiplication via slicing to keep degrees <= nmax
    p2_full = p * p
    p2 = fmpz_poly([int(p2_full[i]) for i in range(nmax + 1)])
    p3_full = p2 * p
    return np.array([int(p3_full[i]) for i in range(nmax + 1)], dtype=np.int64)


def exact_r3_direct_int(nmax: int) -> np.ndarray:
    """Exact integer r3(0..nmax) via direct integer accumulation of squares (zero float, zero FFT)."""
    m = math.isqrt(nmax)
    r2 = np.zeros(nmax + 1, dtype=np.int64)
    # r2(n) = sum_{x^2 + y^2 = n} 1
    r2[0] = 1
    for x in range(1, m + 1):
        r2[x * x] += 4  # (+/-x, 0) and (0, +/-x)
    for x in range(1, m + 1):
        x2 = x * x
        ymax = math.isqrt(nmax - x2)
        if ymax >= 1:
            ys = np.arange(1, ymax + 1, dtype=np.int64)
            r2[x2 + ys * ys] += 4
    # Convolve r2 with r1 exactly in int64
    r3 = r2.copy()  # z = 0
    for z in range(1, m + 1):
        z2 = z * z
        r3[z2:] += 2 * r2[: nmax + 1 - z2]
    return r3


def exact_c_table(nmax: int) -> np.ndarray:
    """Compute c(0..nmax) directly as Dirichlet coefficients of
    (1 - 4^-s) * prod_{p odd} (1 - (p+1) p^-2s + p p^-4s)
    by explicit integer Dirichlet multiplication prime-by-prime."""
    c = np.zeros(nmax + 1, dtype=np.int64)
    c[1] = 1
    # Multiply by (1 - 4^-s): c_new(n) = c(n) - c(n/4)
    if nmax >= 4:
        c[4::4] -= c[1 : nmax // 4 + 1].copy()
    # Sieve odd primes up to sqrt(nmax)
    limit = math.isqrt(nmax)
    is_prime = np.ones(limit + 1, dtype=bool)
    is_prime[:2] = False
    for p in range(2, math.isqrt(limit) + 1):
        if is_prime[p]:
            is_prime[p * p :: p] = False
    odd_primes = [int(p) for p in range(3, limit + 1) if is_prime[p]]
    for p in odd_primes:
        p2 = p * p
        p4 = p2 * p2
        old = c.copy()
        # Multiply by (1 - (p+1) p^-2s + p p^-4s)
        c[p2::p2] -= (p + 1) * old[1 : nmax // p2 + 1]
        if p4 <= nmax:
            c[p4::p4] += p * old[1 : nmax // p4 + 1]
    return c


def dirichlet_convolve(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Exact int64 Dirichlet convolution (a * b)(n) for 1 <= n <= nmax."""
    nmax = len(a) - 1
    out = np.zeros(nmax + 1, dtype=np.int64)
    nz = np.nonzero(b)[0]
    for d in nz:
        if d == 0:
            continue
        bd = int(b[d])
        m = nmax // d
        out[d::d][:m] += bd * a[1 : m + 1]
    return out


def jacobi_symbol(a: int, n: int) -> int:
    """Exact Jacobi symbol (a / n) for odd n >= 1."""
    if n <= 0 or n % 2 == 0:
        raise ValueError("n must be positive odd")
    if math.gcd(a, n) != 1:
        return 0
    a %= n
    res = 1
    while a != 0:
        while (a & 1) == 0:
            a >>= 1
            if (n & 7) in (3, 5):
                res = -res
        a, n = n, a
        if (a & 3) == 3 and (n & 3) == 3:
            res = -res
        a %= n
    return res if n == 1 else 0


def build_spf(nmax: int) -> np.ndarray:
    spf = np.arange(nmax + 1, dtype=np.int64)
    spf[0] = spf[1] = 0
    for p in range(2, math.isqrt(nmax) + 1):
        if spf[p] == p:
            for j in range(p * p, nmax + 1, p):
                if spf[j] == j:
                    spf[j] = p
    return spf


def identity_S_predict(n: int, spf: np.ndarray, r3: np.ndarray, arm: str = "S") -> int:
    """Predict g(n) from Identity S (or false arms a, b, c).
    S: n = u * m * k^2, u in {1,2,4}, m odd sqfree, k odd sqfree, gcd(m,k)=1:
      u=1: -r3(m) * mu(k) * J(-m, k)
      u=4: 2 * r3(m) * mu(k) * J(-m, k)
      u=2: r3(2m) * mu(k) * J(-2m, k)
      else: 0
    """
    e2 = 0
    t = n
    while (t & 1) == 0:
        t >>= 1
        e2 += 1
    if e2 >= 3:
        return 0
    m = 1
    k = 1
    mu_k = 1
    while t > 1:
        p = int(spf[t])
        e = 0
        while t % p == 0:
            t //= p
            e += 1
        if e == 1:
            m *= p
        elif e == 2:
            k *= p
            mu_k = -mu_k
        else:
            # e >= 3 => gcd(m, k) > 1 or p^4 | n => g(n) = 0
            return 0
    if arm == "c":
        mu_k = 1
    if e2 == 0:
        jval = jacobi_symbol(m if arm == "a" else -m, k)
        return -int(r3[m]) * mu_k * jval
    elif e2 == 2:
        jval = jacobi_symbol(m if arm == "a" else -m, k)
        fac = 1 if arm == "b" else 2
        return fac * int(r3[m]) * mu_k * jval
    else:  # e2 == 1
        jval = jacobi_symbol(2 * m if arm == "a" else -2 * m, k)
        return int(r3[2 * m]) * mu_k * jval


def main():
    t0 = time.time()
    r3_f = exact_r3_flint(N)
    t1 = time.time()
    r3_d = exact_r3_direct_int(N)
    t2 = time.time()
    assert np.array_equal(r3_f, r3_d), "MISMATCH between FLINT and direct integer r3!"
    print(f"Exact r3(0..{N}) computed by FLINT ({t1-t0:.2f}s) and direct integer ({t2-t1:.2f}s): 0 mismatches.")
    print(f"r3[0..12] = {r3_f[:13].tolist()}, max r3 = {int(r3_f.max())}")

    # Verify r3(4n) = r3(n) on n <= N//4
    assert np.array_equal(r3_f[4 : N + 1 : 4], r3_f[1 : N // 4 + 1]), "r3(4n) != r3(n)!"
    print(f"r3(4n) == r3(n) verified for all 1 <= n <= {N // 4}.")

    # b(n) = (-1)^n r3(n) for n >= 1
    idx = np.arange(N + 1, dtype=np.int64)
    b = np.where((idx & 1) == 0, r3_f, -r3_f)
    b[0] = 0

    c = exact_c_table(N)
    g = dirichlet_convolve(b, c)
    t3 = time.time()
    print(f"b, c, g = b * c computed exactly ({t3-t2:.2f}s). nonzero c: {int(np.count_nonzero(c[1:]))}, nonzero b: {int(np.count_nonzero(b[1:]))}, nonzero g: {int(np.count_nonzero(g[1:]))}")
    print(f"b[1..12] = {b[1:13].tolist()}")
    print(f"g[1..12] = {g[1:13].tolist()}")

    # Also check exact g vs support condition (8|n or p^3|n => g=0)
    spf = build_spf(N)
    for arm in ("S", "a", "b", "c"):
        mismatches = []
        for n in range(1, N + 1):
            pred = identity_S_predict(n, spf, r3_f, arm)
            if pred != int(g[n]):
                mismatches.append((n, int(g[n]), pred))
        print(f"Arm {arm}: {len(mismatches)} mismatches" + (f", first 5 = {mismatches[:5]}" if mismatches else ""))

    # Save exact r3, b, g to scratch npz inside V2_agy for Task 3 & 4 reuse
    np.savez(
        r"D:\xdev\optfrust-pb2b\experiments\SIGMA_STAR_PC\V2_agy\exact_tables_N200000.npz",
        r3=r3_f,
        b=b,
        c=c,
        g=g,
    )
    print(f"Saved exact_tables_N200000.npz. Total time: {time.time()-t0:.2f}s")


if __name__ == "__main__":
    main()
