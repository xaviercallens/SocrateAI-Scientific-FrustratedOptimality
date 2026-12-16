# Track M (F15): exact theta coefficients for E8 and the rank-24 even unimodular lattices.
# a_L(n) = number of vectors of norm 2n. Exact integers only.
# Niemeier: theta = E12 + c Delta, c = 24h - 65520/691 (F14 probe_kappa.py, F9-H1 section 0).
from fractions import Fraction

def sieve_spf(N):
    """smallest prime factor table for 0..N"""
    spf = list(range(N + 1))
    i = 2
    while i * i <= N:
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf

def sigma_k_table(N, k):
    s = [0] * (N + 1)
    for d in range(1, N + 1):
        dk = d ** k
        for m in range(d, N + 1, d):
            s[m] += dk
    return s

def tau_table(N):
    """Ramanujan tau(n), n <= N, exact. Delta/q = (eta^3/q^(1/8))^8 with Jacobi's identity
    prod (1-q^n)^3 = sum_k (-1)^k (2k+1) q^(k(k+1)/2); FLINT exact truncated power (fmpz_poly.pow_trunc)."""
    import flint
    c = [0] * N
    k = 0
    while k * (k + 1) // 2 < N:
        c[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1)
        k += 1
    P = flint.fmpz_poly(c).pow_trunc(8, N)
    co = [int(x) for x in P.coeffs()] + [0] * N
    return [0] + co[:N]  # tau(n) = coeff of q^(n-1)

E12C = Fraction(65520, 691)

def niemeier_coeffs(h, N, s11=None, tau=None):
    if s11 is None:
        s11 = sigma_k_table(N, 11)
    if tau is None:
        tau = tau_table(N)
    c = Fraction(24 * h) - E12C
    a = [1]
    for n in range(1, N + 1):
        x = E12C * s11[n] + c * tau[n]
        assert x.denominator == 1
        a.append(int(x))
    return a

def e8_coeffs(N):
    s3 = sigma_k_table(N, 3)
    return [1] + [240 * s3[n] for n in range(1, N + 1)]

H = {'Leech': 0, 'A1^24': 2, 'A2^12': 3, 'A3^8': 4, 'A4^6': 5, 'A5^4D4': 6, 'D4^6': 6, 'A6^4': 7, 'A7^2D5^2': 8,
     'A8^3': 9, 'A9^2D6': 10, 'D6^4': 10, 'A11D7E6': 12, 'E6^4': 12, 'A12^2': 13, 'D8^3': 14, 'A15D9': 16,
     'A17E7': 18, 'D10E7^2': 18, 'D12^2': 22, 'A24': 25, 'D16E8': 30, 'E8^3': 30, 'D24': 46}

# certified sigma* brackets, F9-H1 final_table.md [B] (copied, not recomputed here)
SIGMA_BRACKET = {
    0: ('12.926341700473371443327716103128143', '12.926341700473371443327716103128569'),
    2: ('12.569074758974051639092063148586809', '12.569074758974051639092063148588810'),
    3: ('12.194126786027631872946518837020469', '12.194126786027631872946518837040470'),
    4: ('12.0028812456', '12.0028942457'),
    46: ('12.0175955825', '12.0176155826'),
}
