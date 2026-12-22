"""F47 (P1 step 2) facts, tier X. Integer coordinates; charges q(x) seen from the origin ion, scaled to integers.
Cuprite Cu2O (coords x4): O (-2) on 4Z^3 and 4Z^3+(2,2,2); Cu (+1) on 4Z^3+{(1,1,1),(3,3,1),(3,1,3),(1,3,3)}. From an O origin,
weights q(x)/q(0)*2: O +2, Cu -1.  Perovskite ABO3 (coords x2): A (+2) on 2Z^3, B (+4) on 2Z^3+(1,1,1), O (-2) on 2Z^3+(1,1,0) and
permutations; weights q(x) seen from an A origin (q(0)=+2), from a B origin, from an O origin.
Prints: cell neutrality, first nonzero coefficients a(n), and sum_n |a(n)| n^-sigma vs |a(n1)| n1^-sigma (dominance, truncated + crude tail)."""
import math
def cup(x, y, z):
    m = (x % 4, y % 4, z % 4)
    if m in ((0, 0, 0), (2, 2, 2)): return 2
    if m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)): return -1
    return 0
def per(o):
    def q(x, y, z):
        u = ((x + o[0]) % 2, (y + o[1]) % 2, (z + o[2]) % 2); s = sum(u)
        return {0: 2, 3: 4, 2: -2}.get(s, 0)
    return q
cases = {"cuprite_O": (cup, 4), "perov_A": (per((0, 0, 0)), 2), "perov_B": (per((1, 1, 1)), 2), "perov_O": (per((1, 1, 0)), 2)}
# neutrality per cell
print("cuprite cell charge (weights O+2,Cu-1):", sum(cup(x, y, z) for x in range(4) for y in range(4) for z in range(4)))
print("perovskite cell charge:", sum(per((0, 0, 0))(x, y, z) for x in range(2) for y in range(2) for z in range(2)))
N = 3000; R = int(math.isqrt(N)) + 1
for name, (q, sc) in cases.items():
    a = [0] * (N + 1)
    for x in range(-R, R + 1):
        for y in range(-R, R + 1):
            for z in range(-R, R + 1):
                n = x * x + y * y + z * z
                if 0 < n <= N: a[n] += q(x, y, z)
    nz = [(n, a[n]) for n in range(1, N + 1) if a[n]][:6]
    n1, a1 = nz[0]
    def margin(s): return abs(a1) * n1 ** -s - sum(abs(a[n]) * n ** -s for n in range(n1 + 1, N + 1)) - 4 * math.pi * (math.sqrt(N) - 0.9) ** (3 - 2 * s) / (2 * s - 3) * 2
    lo, hi = 1.6, 6.0
    for _ in range(50):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if margin(mid) > 0 else (mid, hi)
    print("%-10s first coefficients %s ; crude dominance threshold ~ %.3f (x tier, tail bound x2 safety)" % (name, nz, hi))
