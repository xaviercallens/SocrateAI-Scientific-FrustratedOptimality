"""F41 addendum 2: rigorous UPPER bound of the true diamond tail sum_{v in diamond, |v|^2 > N/4} |v|^(-2s).
Diamond = D3 u (D3 + (1/2,1/2,1/2)), two cosets of D3 (cell volume 2, covering radius 1). For one coset L and f decreasing,
sum_{x in L, |x| > R} f(|x|) <= (1/2) int_{|y| > R-1} f(|y| - 1) dy (each Voronoi cell lies in B(x, 1)).
Compares with tail_d(s)/2 (the 'tail_halved' mutant) and tail_d(s)/20. Run: python3 -I tail_upper_check.py"""
from flint import arb, ctx
ctx.prec = 200
N = 20000; PI = arb.pi(); R0 = arb(N).sqrt(); H = arb(3).sqrt() / 2
def tail3(s): return (R0 / (R0 - H)) ** (2 * s) * 4 * PI * (R0 - H) ** (3 - 2 * s) / (2 * s - 3)
def tail_d(s): return arb(4) ** s * tail3(s)
def upper_true(s):
    T = arb(N).sqrt() / 2 - 2
    one = 4 * PI * (T ** (3 - 2 * s) / (2 * s - 3) + 2 * T ** (2 - 2 * s) / (2 * s - 2) + T ** (1 - 2 * s) / (2 * s - 1))
    return 2 * one / 2       # two cosets, each with factor 1/(cell volume 2)
for k in (4400, 4413, 4500, 6000, 7000):
    s = arb(k) / 2000; u = upper_true(s)
    print(f"s={k}/2000 tail_d={tail_d(s).str(6)} upper_true={u.str(6)} halved_sound={(tail_d(s) / 2).lower() > u.upper()} div20_sound={(tail_d(s) / 20).lower() > u.upper()}")
