"""F18b verifier: is flint.dirichlet_char(5, 4) the quadratic character mod 5? Values chi(n), and L(s,chi) against
mpmath.dirichlet with the explicit Legendre table, at s = 1, 1.136, 2, 3+2i, 1.136+100i (30 digits)."""
import flint, mpmath as mp
from flint import acb, ctx
ctx.prec = 160; mp.mp.dps = 40
ok = True
for num in (1, 2, 3, 4):
    c = flint.dirichlet_char(5, num)
    vals = [complex(acb(c.chi(n) if hasattr(c, "chi") else c(n))) for n in range(1, 5)]
    print("dirichlet_char(5,%d): chi(1..4) =" % num, [(round(v.real, 12), round(v.imag, 12)) for v in vals])
    if num == 4: ok &= [round(v.real) for v in vals] == [1, -1, -1, 1] and all(abs(v.imag) < 1e-12 for v in vals)
CHI = flint.dirichlet_char(5, 4); TAB = [0, 1, -1, -1, 1]
for s in (1, mp.mpf("1.136"), 2, mp.mpc(3, 2), mp.mpc("1.136", 100)):
    a = acb(str(mp.re(s)), str(mp.im(s))) if not isinstance(s, int) else acb(s)
    f = a.dirichlet_l(CHI); m = mp.dirichlet(s, TAB)
    d = abs(mp.mpc(f.real.mid().str(40, radius=False), f.imag.mid().str(40, radius=False)) - m)
    print("s =", s, " |flint - mpmath| =", mp.nstr(d, 3)); ok &= d < mp.mpf(10) ** -28
print("CHAR_OK" if ok else "CHAR_FAIL"); raise SystemExit(0 if ok else 1)
