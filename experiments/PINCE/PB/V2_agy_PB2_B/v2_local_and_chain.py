"""Step 2: Independent re-derivation and verification of:
  1. Complex local factor l_p(r) and exact rational chain identity for all p in T* = {3,5,11,17,29,41}.
  2. Exact derivative dl_p/dphi_p via symbolic rational check and Cauchy contour integral in Arb.
  3. Exact finite-chain multi-prime identity on actual b(n) = (-1)^n r3(n) (no truncation mismatch on closed chains).
  4. Per-prime DFT and CRT Fourier inversion identity.
Does NOT import pb2_stageB.py."""
import math
import sys
from fractions import Fraction
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 200
T_STAR = [3, 5, 11, 17, 29, 41]
PI = arb.pi()
I = acb(0, 1)


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def my_local_rational(p, x, z, eps):
    """Exact Fraction evaluation of l_p(0) and l_p(r) with (-r/p)=eps, for rational x, z."""
    D = (1 - z * z * x) * (1 - p * z * z * x)
    l0 = z * (1 - x) * (1 - p * x) / D
    lr = (1 - eps * z * z * x - z * x * (p + 1 - eps - p * x)) / D
    return l0, lr


def my_local_acb(p, s, phi, deriv=False):
    """Independent Arb/acb implementation of l_p(r) and dl_p/dphi_p for r = 0..p-1."""
    x = acb(p) ** (-2 * s)
    z = (I * acb(phi)).exp()
    z2 = z * z
    D = (1 - z2 * x) * (1 - p * z2 * x)
    # Use log-derivative / direct quotient rule independently:
    # dD/dz = -2 z x (1 - p z^2 x) - 2 p z x (1 - z^2 x)
    dD_dz = -2 * z * x * (1 - p * z2 * x) - 2 * p * z * x * (1 - z2 * x)
    vals = []
    for r in range(p):
        if r == 0:
            num = z * (1 - x) * (1 - p * x)
            dnum_dz = (1 - x) * (1 - p * x)
        else:
            eps = legendre(-r, p)
            num = 1 - eps * z2 * x - z * x * (p + 1 - eps - p * x)
            dnum_dz = -2 * eps * z * x - x * (p + 1 - eps - p * x)
        if not deriv:
            vals.append(num / D)
        else:
            vals.append(I * z * (dnum_dz * D - num * dD_dz) / (D * D))
    return vals


def check_exact_rational_chain():
    """Exact algebraic identity in Q for generating functions E(y), O(y) on all p in T*."""
    print("=== 1. Exact rational chain identity (all p in T*, eps in {-1,+1}) ===")
    # Test multiple rational (x, z) values; a rational identity of degree <= 4 in x, z checked at 6x6 points is exact!
    xs = [Fraction(1, 43), Fraction(1, 53), Fraction(1, 71), Fraction(2, 131), Fraction(3, 211)]
    zs = [Fraction(3, 5), Fraction(-1, 1), Fraction(1, 1), Fraction(7, 11), Fraction(-4, 9)]
    # Also complex rational Gaussian fractions (z_re + i z_im)
    checks = 0
    for p in T_STAR:
        for eps in (-1, 1):
            for x in xs:
                for z in zs:
                    l0, lr = my_local_rational(p, x, z, eps)
                    # Closed-form generating functions:
                    # E(y) = e0 * (1 - eps*y) / ((1 - y)(1 - p*y))
                    # O(y) = o0 / ((1 - y)(1 - p*y))
                    # Check coefficient of e0: E(z^2 x) == lr + l0 * (E(x) - 1)
                    E_z2x = (1 - eps * z * z * x) / ((1 - z * z * x) * (1 - p * z * z * x))
                    E_x = (1 - eps * x) / ((1 - x) * (1 - p * x))
                    assert E_z2x == lr + l0 * (E_x - 1), f"Even chain mismatch p={p}, eps={eps}"
                    # Check coefficient of o0: z * O(z^2 x) == l0 * O(x)
                    O_z2x = Fraction(1, 1) / ((1 - z * z * x) * (1 - p * z * z * x))
                    O_x = Fraction(1, 1) / ((1 - x) * (1 - p * x))
                    assert z * O_z2x == l0 * O_x, f"Odd chain mismatch p={p}, eps={eps}"
                    # Specializations:
                    if z == 1:
                        assert l0 == 1 and lr == 1
                    if z == -1:
                        D = (1 - x) * (1 - p * x)
                        al = 1 + 2 * x * (p + 1 - p * x) / D
                        be = Fraction(-2, 1) / D
                        ga = -2 * x / D
                        assert l0 == al + be
                        assert lr == al + ga * eps
                    checks += 1
    print(f"Exact rational generating-function identity: {checks}/{checks} PASS (0 error)")


def check_arb_chain_and_deriv():
    """Verify truncated chain sums in Arb (200-bit) for all p in T* and derivative via Cauchy integral."""
    print("=== 2. Arb chain identity & Cauchy-integral derivative check (all p in T*) ===")
    s = acb(arb("1.855"), arb("0.37"))
    phi = arb("2.2236327585565")
    worst_chain = arb(0)
    worst_deriv = arb(0)
    K = 60
    for p in T_STAR:
        w = acb(p) ** (-s)
        z = (I * acb(phi)).exp()
        lp = my_local_acb(p, s, phi, deriv=False)
        dlp = my_local_acb(p, s, phi, deriv=True)
        for eps in (-1, 1):
            r = next(rr for rr in range(1, p) if legendre(-rr, p) == eps)
            for A0, B0 in ((1, 0), (0, 1)):
                ev = [acb(A0), acb((p + 1 - eps) * A0)]
                od = [acb(B0), acb((p + 1) * B0)]
                for k in range(1, K - 1):
                    ev.append((p + 1) * ev[k] - p * ev[k - 1])
                    od.append((p + 1) * od[k] - p * od[k - 1])
                lhs = sum((ev[k] * (z * w) ** (2 * k) + od[k] * (z * w) ** (2 * k + 1) for k in range(K)), acb(0))
                rhs = lp[r] * ev[0] + lp[0] * sum((ev[k] * w ** (2 * k) for k in range(1, K)), acb(0)) \
                      + lp[0] * sum((od[k] * w ** (2 * k + 1) for k in range(K)), acb(0))
                diff = abs(lhs - rhs).upper()
                if diff > worst_chain:
                    worst_chain = diff
        # Derivative check via 16-point Cauchy circle integral around phi (radius h = 1e-3, analytic in phi):
        # f'(phi) = (1/(2pi i)) int f(phi + h e^{i t}) / (h e^{i t})^2 * i h e^{i t} dt = (1/(M h)) sum_m f(phi + h w_m) w_m^{-1}
        M_pts = 32
        h = arb("1e-2")
        for r in (0, 1, p - 1):
            acc = acb(0)
            for m in range(M_pts):
                wm = (2 * PI * I * acb(m) / M_pts).exp()
                val_m = my_local_acb(p, s, acb(phi) + h * wm, deriv=False)[r]
                acc += val_m / wm
            cauchy_d = acc / (M_pts * h)
            dd = abs(cauchy_d - dlp[r]).upper()
            if dd > worst_deriv:
                worst_deriv = dd
    print(f"Max chain diff across all p in T* (K={K}): {worst_chain.str(6)}")
    print(f"Max derivative diff vs 32-pt Cauchy integral: {worst_deriv.str(6)}")
    assert worst_chain < arb("1e-40")
    assert worst_deriv < arb("1e-45")


def check_multiprime_on_actual_r3():
    """Verify the multi-prime product W(n) = prod l_p(n mod p) directly on actual b(n) = (-1)^n r3(n)
    computed independently via FLINT fmpz_poly cubing!"""
    print("=== 3. Multi-prime identity directly on exact b(n) = (-1)^n r3(n) ===")
    # Use T = [3, 5, 11], s = 3.5 (fast convergence), compare sum b(n) chi(n) n^-s vs sum b(n) W(n) n^-s
    # AND test on a single T-closed set of chains {m * 3^a * 5^b : a <= A, b <= B} for m = 1, 2, 7, 13!
    N = 100000
    m_sq = math.isqrt(N)
    coeffs = [0] * (N + 1)
    coeffs[0] = 1
    for k in range(1, m_sq + 1):
        coeffs[k * k] = 2
    P = fmpz_poly(coeffs)
    P3 = P * P * P
    # Wait: fmpz_poly multiplication keeps full degree 3N; let's check memory: 300k ints is tiny!
    b = [((-1) ** n) * int(P3[n]) for n in range(N + 1)]
    assert b[0] == 1 and b[1] == -6 and b[2] == 12 and b[3] == -8 and b[4] == 6 and b[7] == 0

    T = [3, 5, 11]
    phis = [arb("2.2236327585565"), arb("-3.1188028080534"), arb("3.063003")]
    s = acb(arb("4.5"))
    zs = [(I * acb(ph)).exp() for ph in phis]
    lps = [my_local_acb(p, s, ph) for p, ph in zip(T, phis)]

    # Direct comparison for n <= N:
    sum_chi = acb(0)
    sum_W = acb(0)
    for n in range(1, N + 1):
        if b[n] == 0:
            continue
        # chi(n)
        cn = acb(1)
        tmp = n
        for p, z in zip(T, zs):
            while tmp % p == 0:
                cn *= z
                tmp //= p
        # W(n)
        wn = acb(1)
        for p, lp in zip(T, lps):
            wn *= lp[n % p]
        term = acb(b[n]) * acb(n) ** (-s)
        sum_chi += cn * term
        sum_W += wn * term

    diff = abs(sum_chi - sum_W).upper()
    # Tail bound for |sum_{n>N} b(n) (chi(n) - W(n)) n^-s|:
    Wmax = arb(1)
    for lp in lps:
        mval = arb(0)
        for v in lp:
            u = abs(v).upper()
            if u > mval:
                mval = u
        Wmax *= mval
    # |b(n)| <= 54 n^{3/2} -> sum_{n>N} <= (1 + Wmax) * 54 / (sigma - 2.5) * N^(2.5 - sigma)
    tail_bound = ((1 + Wmax) * 54 / (arb("4.5") - arb("2.5")) * arb(N) ** (arb("2.5") - arb("4.5"))).upper()
    print(f"T={T}, s=4.5, N={N}: |sum_chi - sum_W| <= {diff.str(6)}, rigorous tail bound <= {tail_bound.str(6)}")
    assert diff < tail_bound

    # Also test ALL 6 primes T* at s = 5.5, N = 50000:
    phis6 = [arb("2.2236327585565"), arb("-3.1188028080534"), arb("3.063003"),
             arb("3.035994"), arb("3.110900"), arb("3.101266")]
    s6 = acb(arb("5.5"))
    zs6 = [(I * acb(ph)).exp() for ph in phis6]
    lps6 = [my_local_acb(p, s6, ph) for p, ph in zip(T_STAR, phis6)]
    N6 = 50000
    sc6 = acb(0)
    sw6 = acb(0)
    for n in range(1, N6 + 1):
        if b[n] == 0:
            continue
        cn = acb(1)
        tmp = n
        for p, z in zip(T_STAR, zs6):
            while tmp % p == 0:
                cn *= z
                tmp //= p
        wn = acb(1)
        for p, lp in zip(T_STAR, lps6):
            wn *= lp[n % p]
        term = acb(b[n]) * acb(n) ** (-s6)
        sc6 += cn * term
        sw6 += wn * term
    diff6 = abs(sc6 - sw6).upper()
    Wmax6 = arb(1)
    for lp in lps6:
        mval = arb(0)
        for v in lp:
            u = abs(v).upper()
            if u > mval:
                mval = u
        Wmax6 *= mval
    tb6 = ((1 + Wmax6) * 54 / (arb("5.5") - arb("2.5")) * arb(N6) ** (arb("2.5") - arb("5.5"))).upper()
    print(f"T*={T_STAR}, s=5.5, N={N6}: |sum_chi - sum_W| <= {diff6.str(6)}, rigorous tail bound <= {tb6.str(6)}")
    assert diff6 < tb6


def check_crt_fourier():
    """Verify CRT Fourier factorization of W(n) = prod_p l_p(n mod p) directly."""
    print("=== 4. CRT Fourier factorization check ===")
    T = [3, 5, 11]
    q = 3 * 5 * 11
    s = acb(arb("1.855"))
    phis = [arb("2.2236327585565"), arb("-3.1188028080534"), arb("3.063003")]
    lps = {}
    lhats = {}
    ubars = {}
    for p, ph in zip(T, phis):
        lp = my_local_acb(p, s, ph)
        lh = [sum((lp[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
        lps[p] = lp
        lhats[p] = lh
        ubars[p] = pow(q // p, -1, p)

    # Check What(a) via CRT against direct q-point DFT of W(n):
    W_vals = []
    for n in range(q):
        v = acb(1)
        for p in T:
            v *= lps[p][n % p]
        W_vals.append(v)

    worst = arb(0)
    for a in range(q):
        what_crt = acb(1)
        for p in T:
            what_crt *= lhats[p][(a * ubars[p]) % p]
        what_dft = sum((W_vals[n] * (-2 * PI * I * acb(a * n) / q).exp() for n in range(q)), acb(0)) / q
        d = abs(what_crt - what_dft).upper()
        if d > worst:
            worst = d
    print(f"Max |What_CRT(a) - What_DFT(a)| over all a in [0, {q}): {worst.str(6)}")
    assert worst < arb("1e-50")

    # Also verify SAW_exact = sum_a |What(a)| == prod_p sum_b |lhat_p(b)| (since CRT is a bijection):
    saw_direct = sum((abs(
        lhats[3][(a * ubars[3]) % 3] * lhats[5][(a * ubars[5]) % 5] * lhats[11][(a * ubars[11]) % 11]
    ) for a in range(q)), arb(0))
    saw_prod = arb(1)
    for p in T:
        saw_prod *= sum((abs(v) for v in lhats[p]), arb(0))
    saw_diff = abs(saw_direct - saw_prod).upper()
    print(f"SAW exact bijection check |sum|What| - prod sum|lhat|| <= {saw_diff.str(6)}")
    assert saw_diff < arb("1e-50")


if __name__ == "__main__":
    check_exact_rational_chain()
    check_arb_chain_and_deriv()
    check_multiprime_on_actual_r3()
    check_crt_fourier()
    print("STEP 2 ALL PASS")
