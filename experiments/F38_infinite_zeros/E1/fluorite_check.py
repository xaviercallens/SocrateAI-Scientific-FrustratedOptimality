"""F38 addendum 4: fluorite (Ca fcc charge +2, F on the two tetrahedral sublattices charge -1) seen from a Ca origin with weights q*q',
versus zinc blende (fcc +1, one tetrahedral sublattice -1). Units: 1/4 of the cube side; fcc = even coordinates with sum = 0 mod 4; t = (1,1,1); F - t = -(F + t) so both F sublattices have the same norms.
Claim checked at s = 4 (floats, tier X): fluorite = 4 x blende, i.e. 2 x blende after dividing by the origin charge 2. Run: python3 -I fluorite_check.py"""
R = 40
def fcc(x, y, z): return x % 2 == 0 and y % 2 == 0 and z % 2 == 0 and (x + y + z) % 4 == 0
zb = 0.0; fl = 0.0
for x in range(-R, R + 1):
    for y in range(-R, R + 1):
        for z in range(-R, R + 1):
            n = x * x + y * y + z * z
            if n == 0: continue
            a = 1 if fcc(x, y, z) else 0; b = 1 if fcc(x - 1, y - 1, z - 1) else 0; c = 1 if fcc(x + 1, y + 1, z + 1) else 0
            zb += (a - b) * n ** -4.0; fl += (4 * a - 2 * b - 2 * c) * n ** -4.0
print("blende", zb, "fluorite", fl, "ratio", fl / zb)
assert abs(fl / zb - 4) < 1e-9
# negative control: a wrong charge (+2, -1 on one sublattice only) must break the ratio
fl2 = 0.0
for x in range(-R, R + 1):
    for y in range(-R, R + 1):
        for z in range(-R, R + 1):
            n = x * x + y * y + z * z
            if n == 0: continue
            a = 1 if fcc(x, y, z) else 0; b = 1 if fcc(x - 1, y - 1, z - 1) else 0
            fl2 += (4 * a - 2 * b) * n ** -4.0
print("wrong (one F sublattice only) ratio", fl2 / zb); assert abs(fl2 / zb - 4) > 0.1
print("OK")
