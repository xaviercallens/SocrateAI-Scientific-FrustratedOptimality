"""Where do the five zeros certified by Arb (F22b, F22c-cert) sit relative to the beat grid of their first two shells?
Pure arithmetic on the certified centres (radius 1e-8 in t, negligible against the 0.01-level printed). Reviewer: Claude, 19 Dec 2026. Tier X for the reading;
the zeros themselves are B-proposed in F22b/F22c. Shell data (norm in the crystal's own units; checked by enumeration in F29/harm.py for NaCl, by the handoff for the rest):
NaCl (1,-6)(2,+12); ZnS (3,-4)(8,+12); CsCl (3,-8)(4,+6); diamond (3,+4)(8,+12) (same sign -> half-integer)."""
import math
Z = [("NaCl", 9.41645709877172, 1, 2, -6, 12), ("ZnS", 12.3044394673752, 3, 8, -4, 12), ("CsCl", 45.3097119638443, 3, 4, -8, 6),
     ("diamond #1", 16.3484202187122, 3, 8, 4, 12), ("diamond #2", 22.2175771310805, 3, 8, 4, 12)]
ds = []
for name, t, n1, n2, a1, a2 in Z:
    T = 2*math.pi/math.log(n2/n1); off = 0.0 if a1*a2 < 0 else 0.5; x = t/T - off; d = abs(x - round(x)); ds.append(d)
    print(f"{name:11s} T={T:7.4f}  t/T={t/T:7.4f}  offset {off}  distance {d:.4f}")
p = (2*0.08)**5   # P(all five within 0.08 | distance ~ U(0, 1/2))
print(f"max distance {max(ds):.4f}; chance of five distances <= 0.08 under U(0,1/2): {p:.1e} (post hoc: the rule was written after these zeros were known)")
