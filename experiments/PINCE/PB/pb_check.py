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
outward ball endpoints (F3), point selection (F4). Second pass (B2-F1..F4): t0 and U must be plain numbers (no ball), the dyadic
segments are decided without ambiguity and counted, working precision = the certificate's, value radii must be explicit and
positive, stored error terms nonnegative, sign_re and the C-fourier control consistent, strict command-line arguments.
Exit 0 = ACCEPT, 1 = REFUSE. Usage: python -I pb_check.py <certificate.json> [s_a s_b]   (default: the file's two points)
"""
import sys, json, math
from flint import arb, acb, ctx
if len(sys.argv) not in (2, 4): print("REFUSE", "  usage: pb_check.py <certificate.json> [s_a s_b]", sep="\n"); sys.exit(1)
d = json.load(open(sys.argv[1])); X, T, q = d.get("crystal"), d.get("T"), d.get("q")
ctx.prec = max(128, int(d.get("prec", 128)))
PI = arb.pi()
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
if (d.get("controls", {}).get("C-fourier", {}).get("ok")) is not True: refuse("the C-fourier control is missing or failed")


def plain(x: object, name: str) -> arb:
    # a plain positive number written as a decimal string (no ball), parsed to a ball of relative radius < 2^-100
    if not isinstance(x, str) or "[" in x or "+/-" in x: refuse(f"{name} = {x!r} is not a plain number")
    try: f = float(x)
    except ValueError: refuse(f"{name} = {x!r} is not a number")
    if not (math.isfinite(f) and f > 0): refuse(f"{name} = {x!r} is not a positive finite number")
    try: a = arb(x)
    except ValueError: refuse(f"{name} = {x!r} is not a number")
    if not a.rad() < abs(a.mid()) * arb(2) ** -100: refuse(f"{name} = {x!r} is not pinpoint")
    return a


def ball(x: object, name: str) -> arb:
    # a ball written as "[mid +/- rad]" with an explicit positive radius
    if not isinstance(x, str) or "+/-" not in x: refuse(f"{name} = {x!r} has no explicit radius")
    try: a = arb(x)
    except ValueError: refuse(f"{name} = {x!r} is not a ball")
    if not a.rad() > 0: refuse(f"{name} = {x!r} has zero radius")
    return a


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
    pick = [plain(sys.argv[2], "s_a"), plain(sys.argv[3], "s_b")]
    if not pick[0] < pick[1]: refuse("command line: s_a < s_b is required")
    sel = []
    for z in pick:
        hit = [r for r in rows if arb(r["s"][0]).overlaps(z)]
        if len(hit) != 1: refuse(f"command line: {z.str(6)} matches {len(hit)} points of the certificate")
        sel.append(hit[0])
    rows = sel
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
    t0 = plain(row.get("t0"), "t0"); N = int(row["N"]); GLn = int(row["GLn"])
    if "U_exact" not in row: refuse("no exact U stored (certificate written before the 28 Dec fix)")
    U = plain(row["U_exact"], "U_exact")
    c = PI / (4 * q * q)
    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    if not (t0 > 0 and N >= 1 and GLn >= 1 and PI * N * t0 > 2 * (su - 1) and ratio < 1 and c * U >= 1):
        refuse(f"s={row['s'][0][:12]}: parameters outside the hypotheses of the bounds")
    tail_d = Wm * 108 / PI * up(t0 ** (sl - 1), t0 ** (su - 1)) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)
    tail_u = SAW * (64 if X == "nacl" else 75) / c * (-c * U).exp()
    # QERR: sum over the dyadic segments [u, 2u] from 1/t0 to U of (64/15) M rho^-2(GLn-1) / (rho^2 - 1) h, rho = 4
    # segments [u1, min(2 u1, U)] from u1 = 1/t0; every comparison must be decided (no overlapping balls), and the count must be
    # the stored one
    qerr = arb(0); u1 = 1 / t0; nseg = 0
    if not (u1 < U): refuse(f"s={row['s'][0][:12]}: 1/t0 < U is not decided")
    while True:
        if u1 * 2 < U: u2, last = u1 * 2, False
        elif u1 * 2 >= U: u2, last = U, True
        else: refuse(f"s={row['s'][0][:12]}: segment end 2u = U is not decided")
        h = (u2 - u1) / 2; nseg += 1
        if nseg > 10000: refuse("too many segments")
        rez = u1 * arb("0.4375"); absz = u2 * arb("1.28125")
        a1 = (PI / (c * rez)).sqrt() / 2; a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp()); E = a1 if a1 < a2 else a2
        phi = 8 * absz ** arb(1.5) * E ** 3 if X == "nacl" else arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        qerr += arb(64) / 15 * up(rez ** (-sl - 1), rez ** (-su - 1)) * SAW * phi * arb(4) ** (-2 * (GLn - 1)) / 15 * h
        u1 = u2
        if last: break
    if nseg != row.get("segments"): refuse(f"s={row['s'][0][:12]}: {nseg} segments recomputed, {row.get('segments')!r} stored")
    for name, rec in (("TAIL_D", tail_d), ("TAIL_U", tail_u), ("QERR", qerr)):
        st = arb(row[name])
        if not st.lower() >= 0: refuse(f"s={row['s'][0][:12]}: stored {name} is not a nonnegative number")
        claimed = st.upper()
        if claimed < rec.upper():
            why.append(f"s={row['s'][0][:12]}: claimed {name} {claimed.str(4)} < recomputed {rec.upper().str(4)}")
    v = ball(row["value_re"], "value_re"); scale = (PI ** sig * acb(sig).rgamma().real).upper()
    if v.rad() < ((tail_d + tail_u + qerr) * scale).upper():
        why.append(f"s={row['s'][0][:12]}: value radius {v.rad().str(4)} below the scaled error terms")
    if v.contains(0): why.append(f"s={row['s'][0][:12]}: value interval contains 0")
    signs.append(1 if v > 0 else -1)
    if row.get("sign_re") != signs[-1]: why.append(f"s={row['s'][0][:12]}: stored sign_re {row.get('sign_re')!r} contradicts the value")
if signs[0] == signs[1]: why.append("no sign change between the two points")
print("REFUSE" if why else "ACCEPT", *why, sep="\n  ")
sys.exit(1 if why else 0)
