# Verifier library (track M, F15). Independent of the producer's mlib.py.
# tau(n): Delta = q * prod (1-q^n)^24, with prod (1-q^n) from Euler's pentagonal theorem, then the 24th power
# (FLINT exact). The producer used Jacobi's eta^3 identity and an 8th power instead.
# sigma_k(n): multiplicative formula from a smallest-prime-factor sieve (producer: divisor sieve).
import flint

def spf_table(N):
    spf = list(range(N + 1))
    for i in range(2, int(N ** 0.5) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
    return spf

def sigma_k(N, k, spf=None):
    spf = spf or spf_table(N)
    s = [0] * (N + 1)
    if N >= 1:
        s[1] = 1
    for n in range(2, N + 1):
        p = spf[n]; m = n; e = 0
        while m % p == 0:
            m //= p; e += 1
        s[n] = s[m] * (p ** (k * (e + 1)) - 1) // (p ** k - 1)
    return s

def tau(N):
    c = [0] * (N + 1)
    c[0] = 1
    k = 1
    while k * (3 * k - 1) // 2 <= N:
        for g in (k * (3 * k - 1) // 2, k * (3 * k + 1) // 2):
            if g <= N:
                c[g] += (-1) ** k
        k += 1
    P = flint.fmpz_poly(c).pow_trunc(24, N)
    co = [int(x) for x in P.coeffs()] + [0] * (N + 1)
    return [0] + co[:N]          # tau(n) = coefficient of q^(n-1) in prod(1-q^n)^24

def niemeier(h, N, s11=None, t=None):
    """a(n), n = 0..N, numbers of vectors of norm 2n: theta = E12 + (24h - 65520/691) Delta.
    691 a(n) = 65520 s11(n) + (691*24h - 65520) tau(n)."""
    s11 = s11 or sigma_k(N, 11)
    t = t or tau(N)
    a = [1]
    for n in range(1, N + 1):
        x = 65520 * s11[n] + (691 * 24 * h - 65520) * t[n]
        q, r = divmod(x, 691)
        assert r == 0
        a.append(q)
    return a

def e8(N):
    s3 = sigma_k(N, 3)
    return [1] + [240 * s3[n] for n in range(1, N + 1)]
