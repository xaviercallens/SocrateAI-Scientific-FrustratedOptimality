#!/usr/bin/env python3
"""Independent red-team numeric verification (fresh code, exact rational endpoints).

Audited commit: 1da478399dc33b1307443dff2da72a55cb8c8344 (2026-12-17)
Verifier: Google Antigravity / Gemini (independent second tool & machine)

Requires python-flint (see repro/requirements.lock). Run with:
    python3 -I repro/independent_check_antigravity.py
"""
from fractions import Fraction
from flint import arb, acb, ctx

ctx.prec = 250


def sigma(k, n):
    return sum(d**k for d in range(1, n + 1) if n % d == 0)


def poly_mul(a, b, N):
    c = [0] * (N + 1)
    for i, ai in enumerate(a):
        if ai == 0:
            continue
        for j in range(min(len(b), N + 1 - i)):
            c[i + j] += ai * b[j]
    return c


# 1. Independent tau via Euler's pentagonal theorem: prod(1-q^n) = sum (-1)^k q^{k(3k-1)/2}, then raise to 24th power
N_TAU = 600
eta = [0] * (N_TAU + 1)
k = 0
while True:
    p1 = k * (3 * k - 1) // 2
    p2 = k * (3 * k + 1) // 2
    if p1 > N_TAU and p2 > N_TAU:
        break
    sgn = -1 if (k % 2 == 1) else 1
    if p1 <= N_TAU:
        eta[p1] = sgn
    if k > 0 and p2 <= N_TAU:
        eta[p2] = sgn
    k += 1

# eta^24 by repeated squaring: 24 = 16 + 8
e2 = poly_mul(eta, eta, N_TAU)
e4 = poly_mul(e2, e2, N_TAU)
e8 = poly_mul(e4, e4, N_TAU)
e16 = poly_mul(e8, e8, N_TAU)
e24 = poly_mul(e16, e8, N_TAU)
tau = [0] + e24[:N_TAU]  # tau[n] for n >= 1

# 2. Verify a(n) via 3 independent formulas for 1 <= n <= 100
E4 = [1] + [240 * sigma(3, n) for n in range(1, 101)]
E4_3 = poly_mul(poly_mul(E4, E4, 100), E4, 100)

for n in range(1, 101):
    a_e4 = E4_3[n] - 720 * tau[n]
    a_e12 = Fraction(65520, 691) * (sigma(11, n) - tau[n])
    a_leechCoeff = Fraction(260, 3) * (sigma(11, n) - sigma(5, n)) + 21840 * sum(
        sigma(5, k) * sigma(5, n - k) for k in range(1, n)
    )
    assert a_e12.denominator == 1 and a_leechCoeff.denominator == 1
    assert a_e4 == int(a_e12) == int(a_leechCoeff), f"Mismatch at n={n}: {a_e4}, {a_e12}, {a_leechCoeff}"

print(f"PASS 3-way coefficient check n=1..100: a(1)={E4_3[1]-720*tau[1]}, a(2)={E4_3[2]-720*tau[2]}, a(3)={E4_3[3]-720*tau[3]}")

# 3. Exact Arb argument principle around 12.38401494645 + 23.32995957481 i
# Using EXACT rational vertices (no float ULP gap) and exact Arb tail bound
C = arb(65520) / arb(691)


def Z_arb(s_ball, sig_min_arb, N=500):
    # Tail bound: |sum_{n>N} tau(n) n^{-s}| <= 2 * N^(7 - sig_min) / (sig_min - 7)
    assert sig_min_arb > arb(12)
    tail = arb(2) * (arb(N) ** (arb(7) - sig_min_arb)) / (sig_min_arb - arb(7))
    tail_rad = arb(0, tail.upper())
    LD = acb(0)
    for n in range(1, N + 1):
        LD += arb(tau[n]) * (acb(n) ** (-s_ball))
    LD += acb(tail_rad, tail_rad)
    return C * (s_ball.zeta() * (s_ball - 11).zeta() - LD)


def exact_certify_square(re_frac, im_frac, h_frac, K=32):
    verts = [
        (re_frac - h_frac, im_frac - h_frac),
        (re_frac + h_frac, im_frac - h_frac),
        (re_frac + h_frac, im_frac + h_frac),
        (re_frac - h_frac, im_frac + h_frac),
    ]
    rad_frac = h_frac / K
    sig_min_frac = re_frac - h_frac - rad_frac
    sig_min_arb = arb(sig_min_frac.numerator) / arb(sig_min_frac.denominator)
    rad_arb = arb(rad_frac.numerator) / arb(rad_frac.denominator)

    total = arb(0)
    for c in range(4):
        x0, y0 = verts[c]
        x1, y1 = verts[(c + 1) % 4]
        for k in range(K):
            ax = x0 + (x1 - x0) * Fraction(k, K)
            ay = y0 + (y1 - y0) * Fraction(k, K)
            bx = x0 + (x1 - x0) * Fraction(k + 1, K)
            by = y0 + (y1 - y0) * Fraction(k + 1, K)
            mx = (ax + bx) / 2
            my = (ay + by) / 2
            mid_ball = acb(
                arb(mx.numerator) / arb(mx.denominator) + arb(0, rad_arb),
                arb(my.numerator) / arb(my.denominator) + arb(0, rad_arb),
            )
            if Z_arb(mid_ball, sig_min_arb).contains(0):
                return None
            Za = Z_arb(acb(arb(ax.numerator) / arb(ax.denominator), arb(ay.numerator) / arb(ay.denominator)), sig_min_arb)
            Zb = Z_arb(acb(arb(bx.numerator) / arb(bx.denominator), arb(by.numerator) / arb(by.denominator)), sig_min_arb)
            total += (Zb / Za).arg()
    return total / (arb(2) * arb.pi())


w = exact_certify_square(Fraction(1238401494645, 10**11), Fraction(2332995957481, 10**11), Fraction(1, 100), K=32)
print(f"PASS exact-rational argument principle around M3 zero: winding = {w}")
assert w > arb(0.99) and w < arb(1.01)

# 4. Check certify_Z.py's float contour corner closure on zero #1
s0 = complex(12.38401494645, 23.32995957481)
h = 1e-2
K = 32
cs = [s0 + complex(-h, -h), s0 + complex(h, -h), s0 + complex(h, h), s0 + complex(-h, h)]
corner_mismatches = []
for c in range(4):
    p, q = cs[c], cs[(c + 1) % 4]
    b_last = p + (q - p) * K / K
    if b_last != q:
        corner_mismatches.append((c, b_last, q, abs(b_last - q)))
print(f"INFO certify_Z.py float corner mismatches on zero #1: {corner_mismatches}")

# 5. Independent zero-free dominance check at 13.412 (should PASS) and 13.411 (should FAIL)
for num, den in ((13412, 1000), (13411, 1000)):
    s = arb(num) / arb(den)
    tail = arb(2) * (arb(500) ** (arb(7) - s)) / (s - arb(7))
    LD = sum((arb(tau[n]) * (arb(n) ** (-s)) for n in range(1, 501)), arb(0)) + arb(0, tail.upper())
    Zs = C * (s.zeta() * (s - 11).zeta() - LD)
    a2term = arb(196560) * (arb(2) ** (-s))
    margin = arb(2) * a2term - Zs  # = a(2)2^-s - sum_{n>=3} a(n)n^-s
    print(f"Dominance check sigma={num/den}: margin = {margin}, certified(>0)={bool(margin > 0)}, negative(<0)={bool(margin < 0)}")
assert (arb(2) * arb(196560) * (arb(2) ** (-(arb(13412) / arb(1000)))) - C * ((arb(13412) / arb(1000)).zeta() * ((arb(13412) / arb(1000)) - 11).zeta() - (sum((arb(tau[n]) * (arb(n) ** (-(arb(13412) / arb(1000)))) for n in range(1, 501)), arb(0)) + arb(0, (arb(2) * (arb(500) ** (arb(7) - (arb(13412) / arb(1000)))) / ((arb(13412) / arb(1000)) - arb(7))).upper())))) > 0
