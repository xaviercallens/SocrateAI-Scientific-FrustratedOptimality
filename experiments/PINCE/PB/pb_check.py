"""PB stage B, checker. Reads a bracket certificate written by pb_stageB.py (two real points s_a < s_b) and accepts it only if
(1) each stored error term is at least the bound recomputed here from the stored parameters, by code written separately from
    pb_stageB.py (same formulas, see its header and ADDENDUM_PB_B section 2): TAIL_D, TAIL_U, QERR;
(2) each value interval excludes 0, its radius is at least the recomputed error terms scaled by pi^s/Gamma(s);
(3) the two signs are opposite and both points exceed 3/2.
Exit 0 = ACCEPT, 1 = REFUSE. Usage: python -I pb_check.py <certificate.json>
"""
import sys, json
from flint import arb, acb, ctx
ctx.prec = 128
PI = arb.pi()
d = json.load(open(sys.argv[1])); X, T, q = d["crystal"], d["T"], d["q"]
why = []

def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)

def lhat_abs_sum(p, sig):
    x = arb(p) ** (-2 * sig); D = (1 - x) * (1 - p * x)
    al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
    vals = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
    tot = arb(0)
    for k in range(p):
        z = acb(0)
        for r in range(p): z += acb(vals[r]) * acb(0, -2 * PI * k * r / p).exp()
        tot += abs(z / p)
    return tot, max(abs(v) for v in vals)

def ub(x):
    return arb(x).upper() if not isinstance(x, str) else arb(x).upper()

signs = []
for row in d["values"]:
    sig = arb(row["s"][0]); assert row["s"][1] in ("0", "[+/- 0]") or arb(row["s"][1]) == 0
    if not sig > arb(1.5): why.append("Re s <= 3/2")
    SAW, Wm = arb(1), arb(1)
    for p in T:
        a_, m_ = lhat_abs_sum(p, sig); SAW *= a_; Wm *= m_
    t0 = arb(row["t0"]); N = int(row["N"]); U = arb(row["U"]).mid(); GLn = int(row["GLn"])
    sl = sig.lower()
    tail_d = Wm * 108 / PI * t0 ** (sl - 1) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - (-PI * t0).exp() * (1 + arb(1) / N).sqrt())
    c = PI / (4 * q * q)
    tail_u = SAW * (64 if X == "nacl" else 75) / c * (-c * U).exp()
    # QERR: sum over the dyadic segments [u, 2u] from 1/t0 to U of (64/15) M rho^-2n/(rho^2-1) h, rho = 4
    qerr = arb(0); u1 = 1 / t0
    while u1 < U:
        u2 = u1 * 2 if u1 * 2 < U else U; h = (u2 - u1) / 2
        rez = u1 * arb("0.4375"); absz = u2 * arb("1.28125")
        a1 = (PI / (c * rez)).sqrt() / 2; a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp()); E = a1 if a1 < a2 else a2
        phi = 8 * absz ** arb(1.5) * E ** 3 if X == "nacl" else arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        qerr += arb(64) / 15 * rez ** (-sl - 1) * SAW * phi * arb(4) ** (-2 * GLn) / 15 * h
        u1 = u2
    for name, rec in (("TAIL_D", tail_d), ("TAIL_U", tail_u), ("QERR", qerr)):
        claimed = arb(row[name]).upper()
        if claimed < rec.upper() * arb("0.999"):
            why.append(f"s={row['s'][0][:12]}: claimed {name} {claimed.str(4)} < recomputed {rec.upper().str(4)}")
    v = arb(row["value_re"]); scale = (PI ** sig * acb(sig).rgamma().real).upper()
    if v.rad() < ((tail_d + tail_u + qerr) * scale).upper():
        why.append(f"s={row['s'][0][:12]}: value radius {v.rad().str(4)} below the scaled error terms")
    if v.contains(0): why.append(f"s={row['s'][0][:12]}: value interval contains 0")
    signs.append((sig, 1 if v > 0 else -1))
if len(signs) != 2 or signs[0][1] == signs[1][1]: why.append("no sign change between the two points")
print("REFUSE" if why else "ACCEPT", *why, sep="\n  ")
sys.exit(1 if why else 0)
