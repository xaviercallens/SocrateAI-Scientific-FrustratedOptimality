"""F22b VERIFIER: does acb(0).modular_theta(i t) return (theta1, theta2, theta3, theta4) at nome q = exp(-pi t)
with theta2 = sum q^((n+1/2)^2), theta3 = sum q^(n^2), theta4 = sum (-1)^n q^(n^2)?  Compared with q-series summed
here in mpmath (50 digits).  Also: Jacobi transformations, the diamond theta identity against a brute lattice sum,
the constants 7q, 9q^(3/4) of the tail bound, and the behaviour of modular_theta on a ball leaving the half-plane.
Usage: python3 -I v_theta_convention.py"""
import itertools
import mpmath as mp
from flint import arb, acb, ctx
ctx.prec = 200; mp.mp.dps = 50
def series(t):
    q = mp.exp(-mp.pi * t); N = 60
    th2 = sum(q ** ((n + mp.mpf(1) / 2) ** 2) for n in range(-N, N))
    th3 = sum(q ** (n * n) for n in range(-N, N + 1))
    th4 = sum((-1) ** n * q ** (n * n) for n in range(-N, N + 1))
    return th2, th3, th4
def fl(t):
    th = acb(0).modular_theta(acb(0, 1) * arb(str(t)))
    return [mp.mpf(th[i].real.mid().str(45, radius=False)) for i in (1, 2, 3)], max(float(abs(th[i].imag).upper()) for i in (1, 2, 3))
worst = 0
for t in ("0.6", "1", "1.3", "7.25", "80"):
    (a, im), b = fl(t), series(mp.mpf(t))
    d = [abs(x - y) for x, y in zip(a, b)]; worst = max(worst, max(d))
    print(f"t={t}: |flint[1]-theta2|={mp.nstr(d[0],3)} |flint[2]-theta3|={mp.nstr(d[1],3)} |flint[3]-theta4|={mp.nstr(d[2],3)} max|Im|={im:.1e}")
print("convention OK:", worst < mp.mpf(10) ** -40)
t = mp.mpf("1.3"); a = series(t); b = series(1 / t)
print("Jacobi: theta3(1/t)-sqrt(t)theta3(t) =", mp.nstr(b[1] - mp.sqrt(t) * a[1], 3), "; theta4(1/t)-sqrt(t)theta2(t) =",
      mp.nstr(b[2] - mp.sqrt(t) * a[0], 3), "; theta2(1/t)-sqrt(t)theta4(t) =", mp.nstr(b[0] - mp.sqrt(t) * a[2], 3))
# brute lattice sums (integer x in [-14,14]^3) against theta4^3 and (theta3^3+theta4^3+theta2^3)/2
t = mp.mpf("0.9"); q = mp.exp(-mp.pi * t); na = di = mp.mpf(0); L = 14
for x in itertools.product(range(-L, L + 1), repeat=3):
    s = sum(x); n = x[0] ** 2 + x[1] ** 2 + x[2] ** 2
    na += (-1) ** s * q ** n
    if s % 2 == 0:
        di += q ** n + q ** (n + s + mp.mpf(3) / 4)          # x in D3 and x + (1/2,1/2,1/2): |x+v|^2 = n + s + 3/4
th2, th3, th4 = series(t)
print("NaCl theta - theta4^3 =", mp.nstr(na - th4 ** 3, 3), "; diamond theta - (th3^3+th4^3+th2^3)/2 =", mp.nstr(di - (th3 ** 3 + th4 ** 3 + th2 ** 3) / 2, 3))
# tail constants at the worst case t = 1 (the ratios decrease with t)
for t in ("1", "2", "80"):
    th2, th3, th4 = series(mp.mpf(t)); q = mp.exp(-mp.pi * mp.mpf(t))
    print(f"t={t}: (theta3^3-1)/q={mp.nstr((th3**3-1)/q,8)} (<=7)  (1-theta4^3)/q={mp.nstr((1-th4**3)/q,8)} (<=7)  theta2^3/q^(3/4)={mp.nstr(th2**3/q**mp.mpf('0.75'),8)} (<=9)")
print("80^2, 80^3.5 vs exp(pi*80/4):", 80 ** 2, mp.nstr(mp.mpf(80) ** 3.5, 5), mp.nstr(mp.exp(20 * mp.pi), 5),
      "; d/dt[pi t/4 - 3.5 log t] at 80 =", mp.nstr(mp.pi / 4 - 3.5 / 80, 4), "> 0")
print("24*(2/pi) =", mp.nstr(48 / mp.pi, 6), "<= 16;  16 exp(-pi*80/2) =", mp.nstr(16 * mp.exp(-40 * mp.pi), 4))
# a ball of t whose real part reaches 0 (tau = i t no longer inside the upper half-plane): must not return a finite ball
bad = acb(0).modular_theta(acb(0, 1) * acb(arb(1, 2), arb(0, 1)))
print("modular_theta on a ball leaving the half-plane: finite =", [bool(x.is_finite()) for x in bad[1:]])
