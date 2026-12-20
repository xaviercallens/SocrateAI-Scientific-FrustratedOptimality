"""VR-02 audit helper: compare Q5.lean's hA (arcsin on inert primes) vs F18b's A(sigma) (arctan on inert primes).
Uses independent Hurwitz-zeta representation of L(s, chi_5)."""
from flint import acb, arb, ctx

ctx.prec = 200

# Sieve primes up to N = 100000
N = 100000
sieve = bytearray([1]) * (N + 1)
sieve[0] = sieve[1] = 0
for i in range(2, int(N**0.5) + 1):
    if sieve[i]:
        sieve[i * i : N + 1 : i] = bytearray(len(range(i * i, N + 1, i)))
primes = [p for p in range(2, N + 1) if sieve[p]]
inert_primes = [p for p in primes if p % 5 in (2, 3)]

# Mobius up to K = 200
K = 200
mu = [0] * (K + 1)
mu[1] = 1
for n in range(1, K + 1):
    for m in range(2 * n, K + 1, n):
        mu[m] -= mu[n]


def L_chi5_real(a: arb) -> arb:
    """L(a, chi_5) = 5^(-a) * (zeta(a, 1/5) - zeta(a, 2/5) - zeta(a, 3/5) + zeta(a, 4/5)) for real a > 1."""
    sa = acb(a)
    z1 = acb.zeta(sa, acb(1) / 5).real
    z2 = acb.zeta(sa, acb(2) / 5).real
    z3 = acb.zeta(sa, acb(3) / 5).real
    z4 = acb.zeta(sa, acb(4) / 5).real
    return (arb(5) ** (-a)) * (z1 - z2 - z3 + z4)


def prime_zeta_inert(a: arb) -> arb:
    """Rigorous enclosure of sum_{p inert mod 5} p^-a via Möbius inversion on log zeta and log L(s, chi5)."""
    # Tail bound for k > K (with a > 1): for k >= 201, k*a > 201,
    # |log zeta(k*a)| <= sum_{p>=2} -log(1 - p^(-k*a)) <= 2 * sum_{n>=2} n^(-k*a) <= 4 * 2^(-k*a)
    # and similarly |log L(k*a, chi_5)| <= 4 * 2^(-k*a); divided by k >= 201 and summed over k >= K+1 gives <= 8 * 2^(-(K+1)*a) / K.
    tail_bound = 8 * (arb(2) ** (-(K + 1) * a))
    err = arb(-tail_bound.upper()).union(tail_bound.upper())
    P = arb(0)
    P_chi = arb(0)
    for k in range(1, K + 1):
        if mu[k] == 0:
            continue
        ka = k * a
        zk = acb(ka).zeta().real
        P += arb(mu[k]) / k * zk.log()
        if k % 2 == 1:
            lk = L_chi5_real(ka)
            P_chi += arb(mu[k]) / k * lk.log()
        else:
            P_chi += arb(mu[k]) / k * (zk * (1 - arb(5) ** (-ka))).log()
    P += err
    P_chi += err
    return (P - arb(5) ** (-a) - P_chi) / 2


def eval_both(sig: arb) -> tuple[arb, arb, arb]:
    """Return (A_F18b(sig), A_Q5(sig), A_Q5_finite_lower_bound)."""
    pin = prime_zeta_inert(sig)
    rem_atan = arb(0)
    rem_asin = arb(0)
    s_asin_finite = arb(0)
    for p in inert_primes:
        x = arb(p) ** (-sig)
        rem_atan += 2 * x.atan() - 2 * x
        rem_asin += 2 * x.asin() - 2 * x
        s_asin_finite += 2 * x.asin()

    # Tail p > N of (2*atan(x) - 2*x) in [-(2/3) * sum_{n>N} n^(-3*sig), 0]
    tail3 = (arb(N) ** (1 - 3 * sig)) / (3 * sig - 1)
    rem_atan_tail = arb(0).union(-(arb(2) / 3) * tail3)

    # Tail p > N of (2*asin(x) - 2*x): for 0 <= x <= xN = N^(-sig),
    # d/dx (asin x - x) = 1/sqrt(1-x^2) - 1 <= x^2 / (1 - xN^2), so 0 <= 2*(asin x - x) <= (2/3) * x^3 / (1 - xN^2).
    xN = arb(N) ** (-sig)
    rem_asin_tail = arb(0).union((arb(2) / 3) * tail3 / (1 - xN * xN))

    w = arb(5) ** (-sig)
    five_part = w.asin() + (3 * w).asin()

    A_F18b = 2 * pin + rem_atan + rem_atan_tail + five_part
    A_Q5 = 2 * pin + rem_asin + rem_asin_tail + five_part
    A_Q5_finite_lb = s_asin_finite + five_part
    return A_F18b, A_Q5, A_Q5_finite_lb


pi = arb.pi()
print(f"pi = {pi}")
print(f"Inert primes <= {N}: {len(inert_primes)}")
for s_str in [
    "1.1323",
    "1.133",
    "1.136",
    "1.145",
    "1.147",
    "1.148",
    "1.149",
    "1.150",
    "1.151",
    "1.1733",
    "2.0",
    "3.0",
]:
    af18, aq5, aq5_lb = eval_both(arb(s_str))
    print(
        f"sigma={s_str:>6s} | A_F18b(atan)={float(af18.mid()):.12f} (<pi:{str(bool(af18 < pi)):5s}) | "
        f"A_Q5(asin)={float(aq5.mid()):.12f} (<pi:{str(bool(aq5 < pi)):5s}, >pi:{str(bool(aq5 > pi)):5s}) | "
        f"A_Q5_finite_LB(p<={N})={float(aq5_lb.mid()):.12f} (>pi:{str(bool(aq5_lb > pi)):5s})"
    )

lo, hi = arb("1.145"), arb("1.155")
for _ in range(50):
    mid = (lo + hi) / 2
    _, val, _ = eval_both(mid)
    if val > pi:
        lo = mid
    else:
        hi = mid
print(f"Root of A_Q5(sigma) = pi is bracketed in [{float(lo.lower()):.12f}, {float(hi.upper()):.12f}]")
