#!/usr/bin/env python3
"""Independent 60-digit mpmath recomputation for VR-21 (PINCE-PA).

Recomputes from first principles (without importing F8-A3 code):
  1. Exact power-sum coefficients c_{2,k} from g_2(x) = (1-x)(1-2^11 x)/(1 + 24 x + 2^11 x^2)
     via Newton recurrence for alpha^k + beta^k (alpha + beta = -24, alpha*beta = 2048).
  2. Lemma P2 lower bound B_lower(sigma) at sigma = 12.6 (negative control), 12.8, 12.92634,
     including the exact y^{-3}-rescaled truncation tail.
  3. Exact Mellin-transform L(Delta, s) = (2*pi)^s / Gamma(s) * sum_{n>=1} tau(n) *
     [Gamma(s, 2*pi*n) + Gamma(12-s, 2*pi*n) * (2*pi*n)^(2s-12) ... ] using the functional
     equation Lambda(s) = Lambda(12-s) with exact integer tau(n) from prod(1-q^n)^24.
  4. m_2 + M < 2*pi at sigma = 12.8, h(s_neg) < 0, h(s_pos) > 0, and tail_infinity at 13.412.

Note: mpmath 60-dps floating-point arithmetic provides an independent high-precision
cross-check (different algorithm and library from Arb), NOT a ball-arithmetic certificate.
"""
import mpmath as mp

mp.mp.dps = 60


def exact_ck2(K):
    """Exact integers k*c_{2,k} = 1 + 2^(11k) - (alpha^k + beta^k), alpha+beta=-24, alpha*beta=2048."""
    # p_k = alpha^k + beta^k satisfies p_0 = 2, p_1 = -24, p_k = -24*p_{k-1} - 2048*p_{k-2}.
    p = [2, -24]
    for k in range(2, K + 1):
        p.append(-24 * p[-1] - 2048 * p[-2])
    out = [None]
    for k in range(1, K + 1):
        kc = 1 + (1 << (11 * k)) - p[k]
        assert kc > 0, f"c_{{2,{k}}} not positive!"
        out.append(kc)
    return out


def g2(x):
    return (1 - x) * (1 - 2048 * x) / (1 + 24 * x + 2048 * x * x)


def B_lower_mp(sig_str, K=60):
    kc = exact_ck2(K)
    y = mp.power(2, -mp.mpf(sig_str))
    c = [None] + [mp.mpf(kc[k]) / k for k in range(1, K + 1)]
    S = mp.mpf(0)
    for j in range(1, K + 1):
        for k in range(j + 2, K + 1, 2):
            S += (k - j) ** 2 * c[j] * c[k] * mp.power(y, j + k - 3)
    rho = (1 + 2048 + 2 * mp.sqrt(2048)) * y
    assert rho < 1, f"rho={rho} >= 1"
    m2 = -mp.log(g2(y))
    # Tail in f(phi)-f(0) is <= 4 sin^2(phi/2) * m2 * (K+1) * rho^(K+1) / (1-rho)^2;
    # dividing by 4 y^3 sin^2(phi/2) puts y^3 in the denominator of the tail for B(y).
    tail = m2 * (K + 1) * mp.power(rho, K + 1) / ((1 - rho) ** 2 * y ** 3)
    B = c[1] * c[2] - S - tail
    return B, m2, tail, rho


def exact_tau(N):
    """Exact Ramanujan tau(1..N) from q * prod_{n>=1} (1 - q^n)^24 = (q^(1/8) * sum (-1)^k (2k+1) q^(k(k+1)/2))^8."""
    # Use Euler's pentagonal theorem for prod(1-q^n) then power 24 via truncated poly mul,
    # or Jacobi's identity prod(1-q^n)^3 = sum_{k>=0} (-1)^k (2k+1) q^(k(k+1)/2), then ^8 (3 squarings).
    M = N - 1
    e3 = [0] * (M + 1)
    k = 0
    while True:
        t = k * (k + 1) // 2
        if t > M:
            break
        e3[t] = (2 * k + 1) if (k % 2 == 0) else -(2 * k + 1)
        k += 1

    def sq(a):
        res = [0] * (M + 1)
        for i, ai in enumerate(a):
            if ai == 0:
                continue
            for j in range(0, M + 1 - i):
                aj = a[j]
                if aj:
                    res[i + j] += ai * aj
        return res

    e6 = sq(e3)
    e12 = sq(e6)
    e24 = sq(e12)
    tau = [0] + e24  # tau[n] for n = 1..N
    assert tau[1] == 1 and tau[2] == -24 and tau[3] == 252 and tau[4] == -1472 and tau[5] == 4830
    assert tau[11] == 534612 and tau[23] == 18643272
    return tau


def L_Delta_mellin(s, tau):
    """Completed L-function functional equation Lambda(s) = (2*pi)^(-s) Gamma(s) L(Delta, s) = Lambda(12-s):
    Lambda(s) = sum_{n>=1} tau(n) [ (2*pi*n)^(-s) Gamma(s, 2*pi*n) + (2*pi*n)^(s-12) Gamma(12-s, 2*pi*n) ].
    Since exp(-2*pi*n) decays as ~1.87e-3 per n, N=80 gives > 200 digits of accuracy.
    """
    two_pi = 2 * mp.pi
    acc = mp.mpf(0)
    for n in range(1, len(tau)):
        x = two_pi * n
        term1 = mp.power(x, -s) * mp.gammainc(s, x)
        term2 = mp.power(x, s - 12) * mp.gammainc(12 - s, x)
        acc += tau[n] * (term1 + term2)
    return acc * mp.power(two_pi, s) / mp.gamma(s)


def A_M_h(sig_str, tau):
    s = mp.mpf(sig_str)
    y = mp.power(2, -s)
    A = mp.log(g2(-y))
    m2 = -mp.log(g2(y))
    G = L_Delta_mellin(s, tau) / (mp.zeta(s) * mp.zeta(s - 11))
    M = -mp.log(G / g2(y))
    h = A - M
    return A, M, m2, h


def main():
    print("Independent VR-21 (PINCE-PA) recomputation — mpmath dps =", mp.mp.dps)
    print("\n--- 1. Lemma P2 lower bound B_lower(sigma) (K = 60) ---")
    for sig in ["12.6", "12.8", "12.92634"]:
        B, m2, tail, rho = B_lower_mp(sig, K=60)
        print(
            f"sigma = {sig:9s}  B_lower = {mp.nstr(B, 15):>22s}  "
            f"B>0: {str(B > 0):5s}  m2 = {mp.nstr(m2, 12)}  tail = {mp.nstr(tail, 8)}"
        )

    tau = exact_tau(80)
    print("\n--- 2. Lemma E dominance check at sigma = 12.8 ---")
    A128, M128, m2_128, h128 = A_M_h("12.8", tau)
    tot = m2_128 + M128
    print(f"sigma = 12.8:  A = {mp.nstr(A128, 15)}  M = {mp.nstr(M128, 15)}  m2 = {mp.nstr(m2_128, 15)}")
    print(f"m2 + M = {mp.nstr(tot, 12)}  < 2*pi ({mp.nstr(2*mp.pi, 12)}) : {tot < 2*mp.pi}")

    print("\n--- 3. Sign of h(sigma) = A(sigma) - M(sigma) at A3 bracket endpoints ---")
    s_neg = "12.92634170047337144332771610312760299617"
    s_pos = "12.92634170047337144332771610312856856191"
    for label, sig in [("s_neg", s_neg), ("s_pos", s_pos)]:
        A, M, m2, h = A_M_h(sig, tau)
        print(f"{label} = {sig}")
        print(f"  A = {mp.nstr(A, 38)}")
        print(f"  M = {mp.nstr(M, 38)}")
        print(f"  h = {mp.nstr(h, 12)}  (sign: {'< 0' if h < 0 else '> 0'})")

    print("\n--- 4. Tail-to-infinity dominance check at sigma = 13.412 ---")
    A_inf, M_inf, m2_inf, h_inf = A_M_h("13.412", tau)
    c1 = 1 + 2048 - (-24)  # 2073
    y0 = mp.power(2, -mp.mpf("13.412"))
    lhs = 2 * c1 * y0 - m2_inf
    print(f"sigma = 13.412:  2*c1*y0 - m2 = {mp.nstr(lhs, 12)}  > M = {mp.nstr(M_inf, 12)} : {lhs > M_inf}")


if __name__ == "__main__":
    main()
