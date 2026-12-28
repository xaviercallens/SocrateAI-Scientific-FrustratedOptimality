"""PB stage B, checker. Reads a certificate written by pb_stageB.py and accepts a bracket of two real points s_a < s_b only if
(0) the certificate is well formed: crystal nacl or cscl, T distinct odd primes, q = prod T, both points real and > 3/2, s_a < s_b,
    and the parameters satisfy the hypotheses of the tail bounds (t0 > 0, pi N t0 > 2 (sigma - 1), geometric ratio < 1,
    c U >= 1, GLn >= 1);
(1) each stored error term is at least the bound recomputed here from the stored parameters, by code written separately from
    pb_stageB.py (same formulas, see its header and ADDENDUM_PB_B section 2): TAIL_D, TAIL_U, QERR;
(2) each value interval excludes 0, and its radius is at least the recomputed error terms scaled by pi^s / Gamma(s);
(3) the two signs are opposite.
It cannot check the midpoints themselves (that needs the evaluation); an independent recomputation is the V2's job.
Version of 28 Dec, after V2 agy (VR-23): Gauss-Legendre exponent n = GLn - 1 (F1), well-formedness and domain checks (F2),
outward ball endpoints (F3), point selection (F4).
Exit 0 = ACCEPT, 1 = REFUSE. Usage: python -I pb_check.py <certificate.json> [s_a s_b]   (default: the file's two points)
"""
import sys, json
from flint import arb, acb, ctx
ctx.prec = 128
PI = arb.pi()
d = json.load(open(sys.argv[1])); X, T, q = d.get("crystal"), d.get("T"), d.get("q")
why = []


def refuse(msg: str) -> None:
    print("REFUSE", msg, sep="\n  "); sys.exit(1)


def is_odd_prime(p: object) -> bool:
    return isinstance(p, int) and p > 2 and p % 2 == 1 and all(p % k for k in range(3, int(p ** .5) + 1, 2))


if X not in ("nacl", "cscl"): refuse(f"unknown crystal {X!r}")
if not isinstance(T, list) or not all(is_odd_prime(p) for p in T) or len(set(T)) != len(T): refuse(f"T is not a set of distinct odd primes: {T!r}")
qq = 1
for p in T: qq *= p
if q != qq: refuse(f"q = {q!r} differs from prod T = {qq}")


def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def lhat_abs_sum(p: int, sig: arb) -> tuple:
    x = arb(p) ** (-2 * sig); D = (1 - x) * (1 - p * x)
    al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
    vals = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
    tot = arb(0)
    for k in range(p):
        z = acb(0)
        for r in range(p): z += acb(vals[r]) * acb(0, -2 * PI * k * r / p).exp()
        tot += abs(z / p)
    return tot, max(abs(v) for v in vals)


def up(a: arb, b: arb) -> arb:
    a, b = a.upper(), b.upper()
    return a if a > b else b


rows = d.get("values", [])
if len(sys.argv) == 4:
    pick = [arb(sys.argv[2]), arb(sys.argv[3])]
    rows = [r for r in rows if any(arb(r["s"][0]).overlaps(z) for z in pick)]
if len(rows) != 2: refuse(f"need exactly two points, found {len(rows)}")
for r in rows:
    if not (r["s"][1] in ("0", "[+/- 0]") or arb(r["s"][1]) == 0): refuse("a point is not real")
sa, sb = arb(rows[0]["s"][0]), arb(rows[1]["s"][0])
if not sa < sb: refuse("the points are not in increasing order s_a < s_b (or overlap)")

signs = []
for row in rows:
    sig = arb(row["s"][0]); sl, su = sig.lower(), sig.upper()
    if not sl > arb(1.5): why.append("Re s <= 3/2")
    SAW, Wm = arb(1), arb(1)
    for p in T:
        a_, m_ = lhat_abs_sum(p, sig); SAW *= a_; Wm *= m_
    t0 = arb(row["t0"]); N = int(row["N"]); GLn = int(row["GLn"])
    if "U_exact" not in row: refuse("no exact U stored (certificate written before the 28 Dec fix)")
    U = arb(row["U_exact"])
    c = PI / (4 * q * q)
    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    if not (t0 > 0 and N >= 1 and GLn >= 1 and PI * N * t0 > 2 * (su - 1) and ratio < 1 and c * U >= 1):
        refuse(f"s={row['s'][0][:12]}: parameters outside the hypotheses of the bounds")
    tail_d = Wm * 108 / PI * up(t0 ** (sl - 1), t0 ** (su - 1)) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)
    tail_u = SAW * (64 if X == "nacl" else 75) / c * (-c * U).exp()
    # QERR: sum over the dyadic segments [u, 2u] from 1/t0 to U of (64/15) M rho^-2(GLn-1) / (rho^2 - 1) h, rho = 4
    qerr = arb(0); u1 = 1 / t0
    while u1 < U:
        u2 = u1 * 2 if u1 * 2 < U else U; h = (u2 - u1) / 2
        rez = u1 * arb("0.4375"); absz = u2 * arb("1.28125")
        a1 = (PI / (c * rez)).sqrt() / 2; a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp()); E = a1 if a1 < a2 else a2
        phi = 8 * absz ** arb(1.5) * E ** 3 if X == "nacl" else arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        qerr += arb(64) / 15 * up(rez ** (-sl - 1), rez ** (-su - 1)) * SAW * phi * arb(4) ** (-2 * (GLn - 1)) / 15 * h
        u1 = u2
    for name, rec in (("TAIL_D", tail_d), ("TAIL_U", tail_u), ("QERR", qerr)):
        claimed = arb(row[name]).upper()
        if claimed < rec.upper():
            why.append(f"s={row['s'][0][:12]}: claimed {name} {claimed.str(4)} < recomputed {rec.upper().str(4)}")
    v = arb(row["value_re"]); scale = (PI ** sig * acb(sig).rgamma().real).upper()
    if v.rad() < ((tail_d + tail_u + qerr) * scale).upper():
        why.append(f"s={row['s'][0][:12]}: value radius {v.rad().str(4)} below the scaled error terms")
    if v.contains(0): why.append(f"s={row['s'][0][:12]}: value interval contains 0")
    signs.append(1 if v > 0 else -1)
if signs[0] == signs[1]: why.append("no sign change between the two points")
print("REFUSE" if why else "ACCEPT", *why, sep="\n  ")
sys.exit(1 if why else 0)
