"""Control C-bound of ADDENDUM_PB_ZNS_2026-12-28.md (tag prereg/PINCE-PB-ZNS). For q = 7*11*19 and c'u in {1,2,5,10,20,40},
checks |Phi_a(1/u)| <= u^(3/2) E' ((3/4)(1+2E')^2 + E'^2/2) for every a mod q, E' = sum_{k>=1} e^(-c' u k^2), c' = pi/(16 q^2)
(Arb, 256 bits). False arm: the same bound with c = 4c' must fail for at least one (a, u)."""
from flint import arb, acb, ctx
ctx.prec = 256
q = 7 * 11 * 19; PI = arb.pi(); I = acb(0, 1)
cp = PI / (16 * q * q); c = 4 * cp
def E(cc, u):
    return sum(((-cc * u * k * k).exp() for k in range(1, 40)), arb(0)) + (-cc * u * 1600).exp() * 2   # k >= 40 tail, crude, cc*u >= 1
def bound(cc, u):
    e = E(cc, u); return u ** arb(1.5) * e * (arb("0.75") * (1 + 2 * e) ** 2 + e * e / 2)
worst_ok = arb(0); fails_false = 0; checked = 0
for m in (1, 2, 5, 10, 20, 40):
    u = arb(m) / cp; B = bound(cp, u); Bf = bound(c, u); top = arb(0)
    for a in range(q):
        th = acb(0).modular_theta(acb(8 * a) / q + 4 * I / u)
        v = abs((th[2] ** 3 + th[3] ** 3 - th[1] ** 3) / 2)
        checked += 1
        assert v < B, f"not certified below: a={a} c'u={m}"
        r = (v / B).upper(); top = r if r > top else top
        if v > Bf: fails_false += 1
    print(f"c'u = {m:2d}: max_a |Phi_a| / bound = {top.str(5)}   bound = {B.str(5)}   c-bound = {Bf.str(5)}", flush=True)
print(f"checked {checked} (a, u) pairs; true bound holds everywhere")
print(f"false arm (c instead of c'): {fails_false} pairs exceed it ->", "discriminates" if fails_false else "DOES NOT discriminate")
