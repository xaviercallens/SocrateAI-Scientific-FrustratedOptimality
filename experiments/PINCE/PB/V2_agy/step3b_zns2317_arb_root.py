"""Fast CRT-accelerated Arb theta-Mellin evaluation of the true infinite-series root
of ZnS {2, 3, 17} (Q = 1632 = 32 * 3 * 17) and ZnS {2, 3} (Q = 96 = 32 * 3),
verifying the exact analytic shift vs the N=200,000 Riesz-2 stage-X estimate 1.9422.
"""
import math
import time
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 110


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def build_factors_zns(odd_ps: list[int], s_arb: arb) -> list[tuple[int, list[arb]]]:
    """Return pairwise-coprime modulus factors [(32, w32), (p1, wp1), ...] whose CRT product is W(n mod Q)."""
    inv_2 = arb(1) / (1 - arb(4) ** (-s_arb))
    w32 = [
        (arb("-0.5") if (r % 8 == 3) else arb(0))
        - (inv_2 if (r % 16 == 8) else arb(0))
        + (inv_2 if (r % 32 == 16) else arb(0))
        for r in range(32)
    ]
    factors: list[tuple[int, list[arb]]] = [(32, w32)]
    for p in odd_ps:
        x = arb(p) ** (-2 * s_arb)
        c_e1 = arb(-2) / ((1 - x) * (1 - arb(p) * x))
        c_1 = 1 - c_e1 * x * (arb(p + 1) - arb(p) * x)
        c_div = c_e1
        c_leg = c_e1 * x
        wp = [c_1 + (c_div if (r % p == 0) else arb(0)) + c_leg * arb(legendre(-r, p)) for r in range(p)]
        factors.append((p, wp))
    return factors


def eval_crt_periodic_r3_arb(factors: list[tuple[int, list[arb]]], s_val: arb) -> tuple[arb, arb]:
    """Evaluate sum_{n>=1} W(n mod Q) r_3(n) n^(-s) using CRT factorization of What[a] and G(a, k; Q)."""
    moduli = [m for m, _ in factors]
    Q = math.prod(moduli)
    PI = arb.pi()
    TWO_PI = 2 * PI

    # Write a/Q = sum_i a_i / m_i mod 1, i.e., a === sum_i a_i * (Q/m_i) mod Q.
    # For each factor (m_i, w_i):
    #   what_i[a_i] = (1/m_i) sum_{r=0}^{m_i-1} w_i[r] exp(-2*pi*i * a_i * r / m_i)
    #   g_i[a_i][k_mod_mi] = (1/m_i) sum_{r=0}^{m_i-1} exp(2*pi*i * (a_i * r^2 + k_i * r) / m_i)
    # Wait: if a/Q = sum_i a_i / m_i (mod 1), then exp(2*pi*i*(a*r^2 + k*r)/Q):
    # write r via CRT: r === sum_i r_i * M_i * inv_i (mod Q) where M_i = Q // m_i and M_i * inv_i === 1 (mod m_i).
    # Then a_i * r^2 / m_i === a_i * r_i^2 / m_i (mod 1), AND k * r / Q === sum_i k * r_i * inv_i / m_i (mod 1)!
    # So the local linear frequency on factor i is k_i = (k * inv_i) % m_i!
    M_list = [Q // m for m in moduli]
    inv_list = [pow(M_i, -1, m_i) for M_i, m_i in zip(M_list, moduli)]

    what_local: list[list[acb]] = []
    g_local: list[list[list[acb]]] = []
    for (m_i, w_i) in factors:
        zm = [acb(0, TWO_PI * arb(j) / arb(m_i)).exp() for j in range(m_i)]
        wh_i = []
        g_i = [[acb(0)] * m_i for _ in range(m_i)]
        for ai in range(m_i):
            wh_i.append(sum((acb(w_i[r]) * zm[(-ai * r) % m_i] for r in range(m_i)), acb(0)) / arb(m_i))
            for ki in range(m_i):
                g_i[ai][ki] = sum((zm[(ai * r * r + ki * r) % m_i] for r in range(m_i)), acb(0)) / arb(m_i)
        what_local.append(wh_i)
        g_local.append(g_i)

    # Enumerate all Q tuples (a_0, a_1, ...) <-> a = (sum_i a_i * M_i) % Q
    tau0 = arb(1) / arb(Q)
    M_cut = int(math.ceil(5.2 * math.sqrt(Q))) + 3

    What = [acb(0)] * Q
    G_over_Q: list[list[acb]] = [[acb(0)] * (M_cut + 1) for _ in range(Q)]

    # Recursive product over factors (at most 3 factors: 32, 3, 17 -> 1632 tuples)
    import itertools
    ranges = [range(m) for m in moduli]
    k_mod_tables = [[(k * inv_i) % m_i for k in range(M_cut + 1)] for inv_i, m_i in zip(inv_list, moduli)]

    for tup in itertools.product(*ranges):
        a = sum(ai * Mi for ai, Mi in zip(tup, M_list)) % Q
        wh = acb(1)
        for idx_f, ai in enumerate(tup):
            wh *= what_local[idx_f][ai]
        What[a] = wh
        row = G_over_Q[a]
        for k in range(M_cut + 1):
            gk = acb(1)
            for idx_f, ai in enumerate(tup):
                gk *= g_local[idx_f][ai][k_mod_tables[idx_f][k]]
            row[k] = gk

    W_at_0 = arb(1)
    for _, w_i in factors:
        W_at_0 *= w_i[0]

    W_tilde_0 = sum((What[a] * (G_over_Q[a][0] ** 3) for a in range(Q)), acb(0)).real
    zeta_Q = [acb(0, TWO_PI * arb(j) / arb(Q)).exp() for j in range(Q)]
    nz_a = [a for a in range(Q) if not What[a].contains(0) or abs(What[a]).upper() > arb("1e-30")]

    def Theta_direct(tau: acb) -> acb:
        q_pows = [acb(1)] + [(-PI * tau * arb(m * m)).exp() for m in range(1, M_cut + 1)]
        tot = acb(0)
        for a in nz_a:
            th_a = acb(1)
            for m in range(1, M_cut + 1):
                th_a += 2 * zeta_Q[(a * m * m) % Q] * q_pows[m]
            tot += What[a] * (th_a ** 3)
        return tot

    def S_dual_minus_0(u: acb) -> acb:
        q_dual = [acb(1)] + [(-PI * u * arb(k * k) / arb(Q * Q)).exp() for k in range(1, M_cut + 1)]
        tot = acb(0)
        for a in nz_a:
            row = G_over_Q[a]
            th_d = row[0]
            for k in range(1, M_cut + 1):
                th_d += 2 * row[k] * q_dual[k]
            tot += What[a] * (th_d ** 3 - row[0] ** 3)
        return tot

    # Assembly check at tau = 1.25 * tau0
    tau_test = acb(tau0) * acb("1.25")
    u_test = acb(1) / tau_test
    err = abs(Theta_direct(tau_test) - (u_test ** (acb(3) / 2)) * (S_dual_minus_0(u_test) + acb(W_tilde_0)))
    assert err < arb("1e-22"), f"CRT assembly failed: {err}"

    s_acb = acb(s_val)
    T_dir = arb(28)
    U_dual = arb(28 * Q * Q)

    def f_dir(t: acb, analytic: bool) -> acb:
        return ((s_acb - 1) * t.log(analytic=analytic)).exp() * (Theta_direct(t) - acb(W_at_0))

    def f_dual(u: acb, analytic: bool) -> acb:
        return ((acb(1) / 2 - s_acb) * u.log(analytic=analytic)).exp() * S_dual_minus_0(u)

    I_dir = acb.integral(f_dir, tau0, T_dir, rel_tol=arb(2) ** -65, abs_tol=arb(2) ** -80)
    I_dual = acb.integral(f_dual, arb(Q), U_dual, rel_tol=arb(2) ** -65, abs_tol=arb(2) ** -80)
    pole_0 = -acb(W_at_0) * (acb(tau0) ** s_acb) / s_acb
    pole_32 = acb(W_tilde_0) * (acb(tau0) ** (s_acb - acb(3) / 2)) / (s_acb - acb(3) / 2)
    lam = I_dir + I_dual + pole_0 + pole_32
    val = (lam * (acb(PI) ** s_acb) * s_acb.rgamma()).real
    return val, W_tilde_0


def main() -> None:
    t0 = time.time()
    print("=== True Infinite-Series Root of ZnS {2, 3} (Q=96) via Arb ===")
    for sig_s in ("1.9400", "1.9404", "1.9410"):
        v, wt0 = eval_crt_periodic_r3_arb(build_factors_zns([3], arb(sig_s)), arb(sig_s))
        print(f"  ZnS {{2, 3}} F_chi({sig_s}) = {v.str(10)}  (sign={'+' if v > 0 else ('-' if v < 0 else '?')})")

    print("\n=== True Infinite-Series Root of ZnS {2, 3, 17} (Q=1632) via Arb ===")
    # First check s = 3.5 against known direct sum +0.074636208928 from step3!
    v35, wt35 = eval_crt_periodic_r3_arb(build_factors_zns([3, 17], arb("3.5")), arb("3.5"))
    print(f"  [Control s=3.5] ZnS {{2,3,17}} Arb = {v35.str(13)} vs direct +0.074636208928 (diff={float(v35.mid()) - 0.074636208928:+.2e})")
    assert abs(float(v35.mid()) - 0.074636208928) < 1e-9

    for sig_s in ("1.9422", "1.9475", "1.9480", "1.9485", "1.9490"):
        ts = time.time()
        v, wt0 = eval_crt_periodic_r3_arb(build_factors_zns([3, 17], arb(sig_s)), arb(sig_s))
        print(
            f"  ZnS {{2, 3, 17}} F_chi({sig_s}) = {v.str(10)}  "
            f"(sign={'+' if v > 0 else ('-' if v < 0 else '?')}, W_tilde(0)={wt0.str(8)}, {time.time()-ts:.1f}s)"
        )
    print(f"\nTotal elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
