"""Independent check of Lemma "Mellin representation" of paper/article_charged_lattice_zeros.tex (T1, 21 Dec 2026).

Lambda(s) = pi^-s Gamma(s) Z_NaCl(s) = -1/s + int_1^inf [tau^(s-1)(theta4^3 - 1) + tau^(1/2-s) theta2^3] dtau.
Checks: (1) s*Lambda(s) -> -1 as s -> 0 (simple pole, residue -1); (2) Z(0) = -1;
(3) Z(3) by Mellin against the truncated direct sum over |x|^2 <= 400; (4) -Z(1/2) = Madelung constant 1.747564594633...
Run: /mnt/data/xdev-cache/venv-arb/bin/python3 -I repro/check_mellin_lemma.py  (mpmath only, < 1 min). Exits 1 on any failure.
"""
import sys
import mpmath as mp

mp.mp.dps = 30


def th(n: int, t):
    return mp.jtheta(n, 0, mp.exp(-mp.pi * t))


def Lam(s):
    f = lambda t: t ** (s - 1) * (th(4, t) ** 3 - 1) + t ** (mp.mpf(1) / 2 - s) * th(2, t) ** 3
    return -1 / s + mp.quad(f, [1, 4, 16, mp.inf])


def Z(s):
    return mp.pi ** s * Lam(s) / mp.gamma(s)


ok = True
for eps in (mp.mpf("1e-4"), mp.mpf("1e-6")):
    r = eps * Lam(eps)
    print(f"s*Lambda(s) at s={mp.nstr(eps, 3)}: {mp.nstr(r, 12)}")
    ok &= abs(r + 1) < 10 * eps
z0 = Z(mp.mpf("1e-10"))
print("Z(1e-10) =", mp.nstr(z0, 12)); ok &= abs(z0 + 1) < 1e-8
z3 = Z(3)
R = 20; direct = mp.mpf(0)
for x in range(-R, R + 1):
    for y in range(-R, R + 1):
        for w in range(-R, R + 1):
            n = x * x + y * y + w * w
            if 0 < n <= 400:
                direct += (-1) ** (x + y + w) * mp.mpf(n) ** -3
print("Z(3) Mellin =", mp.nstr(z3, 15), " direct (n<=400) =", mp.nstr(direct, 15), " diff =", mp.nstr(z3 - direct, 3))
ok &= abs(z3 - direct) < 1e-5
mad = -Z(mp.mpf(1) / 2)
print("-Z(1/2) =", mp.nstr(mad, 15)); ok &= abs(mad - mp.mpf("1.747564594633182190636")) < 1e-20
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
