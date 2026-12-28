"""PB stage B, checker. Reads a certificate written by pb_stageB.py and accepts a bracket of two real points s_a < s_b only if
(0) the whole certificate (every point, selected or not) has exactly the schema pb_stageB.py writes: known keys only, no duplicate
    keys, JSON types exact, numbers written as ASCII decimal strings or Arb balls "[mid +/- rad]" with an unsigned radius, every
    number finite; crystal nacl, cscl or zns, T a nonempty set of distinct odd primes, q = prod T, 128 <= prec <= 4096, the only
    control C-fourier passed at its threshold 2^(30 - prec); both bracket points real, pinpoint and > 3/2, s_a < s_b; the
    parameters satisfy the hypotheses of the tail bounds (t0 > 0, pi N t0 > 2 (sigma - 1), geometric ratio < 1, c U >= 1,
    GLn >= 1); U is the plain decimal pb_stageB.py writes;
(1) each stored error term is nonnegative, tight (relative radius < 2^-30) and at least the bound recomputed here from the stored
    parameters, by code written separately from pb_stageB.py (same formulas, see its header and ADDENDUM_PB_B section 2):
    TAIL_D, TAIL_U, QERR; every recomputed quantity is finite (NaN or infinity refuses); the stored Wmax, sum_abs_What, U and
    segment count agree with the recomputed ones;
(2) each real-part ball has an explicit positive radius (the radius written in the string, not a conversion radius) not below
    2^-prec times its midpoint, excludes 0, and its radius is at least the larger of the stored and the recomputed error terms
    scaled by pi^s / Gamma(s); each imaginary-part ball contains 0;
(3) the two signs are opposite and equal to the stored sign_re.
Two-adic mode (ADDENDUM_PB_ZNS2): crystal zns with 2 in T, written by pb_stageB2.py; q = product of the odd primes; the
    checker recomputes SA, Wmax, L = ord_q(4), the polar constant C (by the density) and the bounds with c2 = pi/(64 q^2), K = 38;
    after V2 agy VR-25 (F2-F5): the value radius covers the uncertainty of C, T entries are exact ints, C-polar numbers are read,
    and L, C, Re s > 3/2 are checked on every row.
What it certifies (fifth V2 pass, B5-F1..F4): each value ball encloses F at SOME real point of its stored s ball (pb_stageB.py
evaluates on its input ball, which the stored decimal ball contains), the error bounds being uniform over the s ball; the two s
balls are disjoint and ordered; hence, by the intermediate value theorem, F has a real root in the closed hull
[lower(s_a), upper(s_b)], which is printed with outward rounding. It certifies nothing at a decimal written on the command line or
at a midpoint; the command-line points only select the stored points whose balls contain them.
It cannot check the midpoints of the values, nor that the declared precision was the one used:
both are the evaluation's claims, and an independent recomputation is the V2's job.
History (28 Dec 2026, VR-23): V2 agy pass 1 (F1 Gauss-Legendre exponent n = GLn - 1, F2 well-formedness, F3 outward endpoints,
F4 point selection); pass 2 (B2-F1..F4); pass 3 (B3-F1..F8, FR1-FR2: strict schema); pass 4 (B4-F1..F9, FR1-FR2: NaN-safe
bounds and comparisons, Bernstein-ellipse constants computed from each segment, plain U, unsigned radii and full-string matches,
duplicate keys, validation of unselected points, complex control points allowed outside the bracket); pass 5 (B5-F1..F5: the
bracket is the outward hull of the s balls, which must be disjoint; command-line points must lie in a stored ball; up to
10000 points); pass 6 (accept_with_notes): printed lower end > 3/2, REL_S = 2^-90.
Exit 0 = ACCEPT, 1 = REFUSE. Usage: python -I pb_check.py <certificate.json> [s_a s_b]   (default: the file's two points)
"""
import sys, json, math, re
from flint import arb, acb, ctx

DEC = r"[-+]?[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?"
UDEC = r"[0-9]+(?:\.[0-9]+)?(?:e[-+]?[0-9]+)?"
RE_PLAIN = re.compile(DEC)
RE_BALL = re.compile(rf"\[({DEC}) \+/- ({UDEC})\]")
RE_ZERO = re.compile(rf"\[\+/- ({UDEC})\]")
TOP_KEYS = {"crystal", "T", "q", "prec", "controls", "values"}
TOP_OPTIONAL = {"note"}
ROW_KEYS = {"s", "value_re", "value_im", "sign_re", "seconds", "t0", "N", "U", "U_exact", "segments", "TAIL_D", "TAIL_U",
            "Wmax", "sum_abs_What", "QERR", "GLn"}


def refuse(msg: str) -> None:
    print("REFUSE", msg, sep="\n  "); sys.exit(1)


def is_int(x: object) -> bool:
    return type(x) is int


def num(x: object, name: str) -> arb:
    """A finite number written as an ASCII decimal string or as a ball "[mid +/- rad]" / "[+/- rad]" (whole string)."""
    if type(x) is not str or not x.isascii(): refuse(f"{name} = {x!r} is not an ASCII string")
    if not (RE_PLAIN.fullmatch(x) or RE_BALL.fullmatch(x) or RE_ZERO.fullmatch(x)): refuse(f"{name} = {x!r} is not a decimal or a ball")
    try: a = arb(x)
    except ValueError: refuse(f"{name} = {x!r} is not readable")
    if not a.is_finite(): refuse(f"{name} = {x!r} is not finite")
    return a


def finite(a: arb, name: str) -> arb:
    if not a.is_finite(): refuse(f"{name} is not finite ({a.str(5)})")
    return a


def tight(x: object, name: str, rel: arb) -> arb:
    """A number whose radius is below rel times its absolute midpoint."""
    a = num(x, name)
    if not a.rad() <= abs(a.mid()) * rel: refuse(f"{name} = {x!r} is not tight to relative {rel.str(3)}")
    return a


def pinpoint(x: object, name: str, rel: arb) -> arb:
    a = tight(x, name, rel)
    if not a > 0: refuse(f"{name} = {x!r} is not positive")
    return a


def ball(x: object, name: str) -> tuple:
    """A ball "[mid +/- rad]" or "[+/- rad]"; returns the ball and the radius written in the string."""
    a = num(x, name)
    m = RE_BALL.fullmatch(x) or RE_ZERO.fullmatch(x)
    if not m: refuse(f"{name} = {x!r} is not a ball [mid +/- rad]")
    return a, arb(m.group(m.lastindex))


def up(a: arb, b: arb) -> arb:
    a, b = finite(a, "a bound").upper(), finite(b, "a bound").upper()
    return a if a > b else b


def upmax(xs: list) -> arb:
    m = arb(0)
    for x in xs: m = up(m, x)
    return m


def is_odd_prime(p: object) -> bool:
    return is_int(p) and p > 2 and p % 2 == 1 and all(p % k for k in range(3, math.isqrt(p) + 1, 2))


def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def no_dup(pairs: list) -> dict:
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)): refuse(f"duplicate JSON keys {sorted(k for k in set(keys) if keys.count(k) > 1)}")
    return dict(pairs)


def bad_constant(c: str) -> None:
    refuse(f"JSON constant {c} is not allowed")


if len(sys.argv) not in (2, 4): refuse("usage: pb_check.py <certificate.json> [s_a s_b]")
try: d = json.load(open(sys.argv[1]), object_pairs_hook=no_dup, parse_constant=bad_constant)
except (OSError, ValueError) as e: refuse(f"cannot read {sys.argv[1]}: {type(e).__name__}")
if type(d) is not dict: refuse("the certificate is not a JSON object")
if not TOP_KEYS <= set(d) <= TOP_KEYS | TOP_OPTIONAL: refuse(f"top-level keys {sorted(d)} differ from {sorted(TOP_KEYS)}")
if "note" in d and (type(d["note"]) is not str or not d["note"].isascii()): refuse("note is not an ASCII string")
X, T, q, prec = d["crystal"], d["T"], d["q"], d["prec"]
if X not in ("nacl", "cscl", "zns"): refuse(f"unknown crystal {X!r}")
# Two-adic mode (ADDENDUM_PB_ZNS2, tags prereg/PINCE-PB-ZNS2 and -ZNS2b): ZnS with 2 in T, written by pb_stageB2.py; q is then
# the product of the odd primes of T and the row carries L = ord_q(4) and the polar constant C of Theta(1/u) ~ C u^(3/2).
# V2 agy VR-25 F3: JSON 2.0 == 2 in Python, so the exact int type of every entry is checked first
if type(T) is list and not all(is_int(p) for p in T): refuse(f"T has a non-integer entry: {T!r}")
TWO = type(T) is list and 2 in T and X == "zns"
TO = [p for p in T if p != 2] if TWO else T
if type(T) is not list or not T or not all(is_odd_prime(p) for p in TO) or len(set(T)) != len(T):
    refuse(f"T is not a nonempty set of distinct odd primes (plus 2 for zns): {T!r}")
qq = 1
for p in TO: qq *= p
if not is_int(q) or q != qq: refuse(f"q = {q!r} differs from prod T = {qq}")
if not is_int(prec) or not 128 <= prec <= 4096: refuse(f"prec = {prec!r} is not an integer in [128, 4096]")
ctx.prec = prec
PI = arb.pi()
if type(d["controls"]) is not dict or set(d["controls"]) != ({"C-fourier", "C-polar"} if TWO else {"C-fourier"}):
    refuse("controls must hold exactly C-fourier" + (" and C-polar" if TWO else ""))
if TWO:
    cp = d["controls"]["C-polar"]
    if type(cp) is not list or not cp or not all(type(e) is dict and set(e) == {"s", "gauss", "mean", "ok"} and e["ok"] is True
                                                  and all(type(e[k]) is str and e[k].isascii() for k in ("s", "gauss", "mean")) for e in cp):
        refuse("the C-polar control is malformed or failed")
    for i, e_ in enumerate(cp):   # VR-25 F4: the control's numbers are finite and the two values agree
        g_, m_ = num(e_["gauss"], f"C-polar {i} gauss"), num(e_["mean"], f"C-polar {i} mean"); num(e_["s"], f"C-polar {i} s")
        if not g_.overlaps(m_): refuse(f"C-polar {i}: gauss and mean disagree")
cf = d["controls"]["C-fourier"]
if type(cf) is not dict or set(cf) != {"max_abs_diff", "ok"} or cf["ok"] is not True:
    refuse("the C-fourier control is missing or failed")
cfd = num(cf["max_abs_diff"], "C-fourier max_abs_diff")
if not (cfd.lower() >= 0 and cfd < arb(2) ** (30 - prec)): refuse("the C-fourier difference is negative or above 2^(30 - prec)")

REL_S, REL_T0, REL_ERR = arb(2) ** -90, arb(2) ** -100, arb(2) ** -30

# (0) every point, selected or not
rows = d["values"]
if type(rows) is not list or not 2 <= len(rows) <= 10000: refuse("values is not a list of 2 to 10000 points")
for i, r in enumerate(rows):
    keys = ROW_KEYS | ({"L", "C_polar_re", "C_polar_im"} if TWO else set())
    if type(r) is not dict or set(r) != keys: refuse(f"point {i}: keys differ from {sorted(keys)}")
    if TWO:
        if not is_int(r["L"]): refuse(f"point {i}: L is not an integer")
        cre = tight(r["C_polar_re"], f"point {i} C_polar_re", REL_ERR); cim = num(r["C_polar_im"], f"point {i} C_polar_im")
        if not (cim.contains(0) and cim.rad() <= abs(cre.mid()) * REL_ERR): refuse(f"point {i}: C_polar_im is not a tight ball around 0 (VR-25 F2)")
    if type(r["s"]) is not list or len(r["s"]) != 2: refuse(f"point {i}: s is not a pair [Re s, Im s]")
    r["_sig"] = pinpoint(r["s"][0], f"point {i} Re s", REL_S)
    r["_im"] = num(r["s"][1], f"point {i} Im s")
    for k in ("N", "GLn", "segments", "sign_re"):
        if not is_int(r[k]): refuse(f"point {i}: {k} = {r[k]!r} is not an integer")
    if type(r["seconds"]) not in (int, float) or not (math.isfinite(r["seconds"]) and r["seconds"] >= 0):
        refuse(f"point {i}: seconds = {r['seconds']!r} is not a finite nonnegative number")
    if r["sign_re"] not in (-1, 0, 1): refuse(f"point {i}: sign_re = {r['sign_re']!r}")
    if not (1 <= r["N"] <= 10 ** 9 and 1 <= r["GLn"] <= 1000 and 1 <= r["segments"] <= 10000):
        refuse(f"point {i}: N, GLn or segments out of range")
    pinpoint(r["t0"], f"point {i} t0", REL_T0)
    if type(r["U_exact"]) is not str or not RE_PLAIN.fullmatch(r["U_exact"]): refuse(f"point {i}: U_exact is not a plain decimal")
    pinpoint(r["U_exact"], f"point {i} U_exact", REL_T0)
    tight(r["U"], f"point {i} U", arb("1e-3")); tight(r["Wmax"], f"point {i} Wmax", arb("1e-6"))
    tight(r["sum_abs_What"], f"point {i} sum_abs_What", arb("1e-6"))
    for k in ("TAIL_D", "TAIL_U", "QERR"):
        a = tight(r[k], f"point {i} {k}", REL_ERR)
        if not a.lower() >= 0: refuse(f"point {i}: {k} is not nonnegative")
    ball(r["value_re"], f"point {i} value_re"); ball(r["value_im"], f"point {i} value_im")

real = [r for r in rows if r["_im"] == 0]
if len(sys.argv) == 4:
    pick = [pinpoint(sys.argv[2], "s_a", REL_S), pinpoint(sys.argv[3], "s_b", REL_S)]
    if not pick[0] < pick[1]: refuse("command line: s_a < s_b is required")
    sel = []
    for z in pick:
        hit = [r for r in real if r["_sig"].contains(z)]
        if len(hit) != 1: refuse(f"command line: {z.str(6)} matches {len(hit)} real points of the certificate")
        sel.append(hit[0])
    rows = sel
if len(rows) != 2: refuse(f"need exactly two points, found {len(rows)} (give s_a s_b)")
for r in rows:
    if not r["_im"] == 0: refuse("a bracket point is not real")
if not rows[0]["_sig"] < rows[1]["_sig"]: refuse("the s balls are not disjoint and in increasing order s_a < s_b")


def lhat_abs_sum(p: int, sig: arb) -> tuple:
    x = arb(p) ** (-2 * sig); D = (1 - x) * (1 - p * x)
    al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
    vals = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
    tot = arb(0)
    for k in range(p):
        z = acb(0)
        for r in range(p): z += acb(vals[r]) * acb(0, -2 * PI * k * r / p).exp()
        tot += abs(z / p)
    return finite(tot, "sum |lhat|").upper(), upmax([abs(v) for v in vals])


def two_adic(sig: arb) -> tuple:
    """For the two-adic mode: SA = sum |Vh| + sum |Wh| / 2, Wmax = max(max |Vt|, max |W| / 2), the polar constant C by the density
    (1/8)[mean_{x mod 4q} Vt(|x|^2) - (1/2) mean_{y mod q} W(|y|^2)], and L = ord_q(4); written separately from pb_stageB2.py."""
    L = 1
    while pow(4, L, q) != 1 % q: L += 1
    M = 4 * q
    W = [arb(1)] * q
    for p in TO:
        x = arb(p) ** (-2 * sig); D = (1 - x) * (1 - p * x)
        lp = [1 + 2 * x * (p + 1 - p * x) / D + (-2 / D if r == 0 else 0) - 2 * x / D * leg(-r, p) for r in range(p)]
        W = [W[n] * lp[n % p] for n in range(q)]
    D4 = 1 - arb(4) ** (-L * sig)
    V = []
    for r in range(M):
        if r % 2: V.append(sum((arb(4) ** (-(i + 1) * sig) * W[(r * 4 ** (i + 2)) % q] for i in range(L)), arb(0)) / D4)
        elif r % 4 == 2: V.append(-sum((arb(4) ** (-i * sig) * W[(r * 4 ** (i + 1)) % q] for i in range(L)), arb(0)) / D4)
        else: V.append(arb(0))
    def dft_abs(vals: list, n: int, mult: int) -> arb:
        tot = arb(0)
        for k in range(n):
            z = acb(0)
            for r in range(n): z += acb(vals[r]) * acb(0, -2 * PI * ((k * r) % n) / n).exp()
            tot += abs(z / n)
        return tot
    SA = finite(dft_abs(V, M, 1) + dft_abs(W, q, 1) / 2, "SA").upper()
    Wm = up(upmax([abs(v) for v in V]), upmax([abs(w) / 2 for w in W]))
    sq = [0] * M
    for x in range(M): sq[(x * x) % M] += 1
    c3 = [0] * M
    two = [0] * M
    for a in range(M):
        if sq[a]:
            for b in range(M):
                if sq[b]: two[(a + b) % M] += sq[a] * sq[b]
    for a in range(M):
        if two[a]:
            for b in range(M):
                if sq[b]: c3[(a + b) % M] += two[a] * sq[b]
    sqq = [0] * q
    for x in range(q): sqq[(x * x) % q] += 1
    cq = [0] * q
    for a in range(q):
        for b in range(q):
            for c_ in range(q): cq[(a + b + c_) % q] += sqq[a] * sqq[b] * sqq[c_]
    C = (sum((V[r] * c3[r] for r in range(M)), arb(0)) / M ** 3 - sum((W[r] * cq[r] for r in range(q)), arb(0)) / (2 * q ** 3)) / 8
    return SA, Wm, finite(C, "C"), L


if TWO:   # VR-25 F5: L, C and Re s > 3/2 are checked on every row, selected or not
    for i, r in enumerate(d["values"]):
        if not r["_sig"].lower() > arb(1.5): refuse(f"point {i}: Re s <= 3/2")
        _, _, Ci, Li = two_adic(r["_sig"])
        if r["L"] != Li or not num(r["C_polar_re"], f"point {i} C").overlaps(Ci):
            refuse(f"point {i}: stored L or polar constant C disagrees with the recomputed values")


why, signs = [], []
for row in rows:
    # the value ball encloses F at some point of the stored s ball; the bounds are taken over the whole s ball
    sig = row["_sig"]; sl, su = sig.lower(), sig.upper(); tag = f"s={row['s'][0][:12]}"
    if not sl > arb(1.5): refuse(f"{tag}: Re s <= 3/2")
    N, GLn = row["N"], row["GLn"]
    if TWO:
        SAW, Wm, Crec, Lrec = two_adic(sig)
        if row["L"] != Lrec: refuse(f"{tag}: stored L = {row['L']!r} differs from ord_q(4) = {Lrec}")
        if not (num(row["C_polar_re"], f"{tag} C").overlaps(Crec) and num(row["C_polar_im"], f"{tag} C im").contains(0)):
            refuse(f"{tag}: stored polar constant C disagrees with the recomputed {Crec.str(12)}")
    else:
        SAW, Wm = arb(1), arb(1)
        for p in T:
            a_, m_ = lhat_abs_sum(p, sig); SAW *= a_; Wm *= m_
    for k, rec in (("Wmax", Wm), ("sum_abs_What", SAW)):
        if not num(row[k], f"{tag} {k}").overlaps(rec): refuse(f"{tag}: stored {k} disagrees with the recomputed {rec.str(8)}")
    t0 = num(row["t0"], f"{tag} t0"); U = num(row["U_exact"], f"{tag} U_exact")
    if not num(row["U"], f"{tag} U").overlaps(U): refuse(f"{tag}: stored U disagrees with U_exact")
    # zns (ADDENDUM_PB_ZNS 2): theta_4 = theta_3(tau + 1) has dual period 2q, so its Poisson exponent is pi/(16 q^2)
    # two-adic zns (ADDENDUM_PB_ZNS2 3): theta_3(c/(2q) + 4it) has dual period 4q: pi/(64 q^2)
    c = PI / (64 * q * q) if TWO else (PI / (16 * q * q) if X == "zns" else PI / (4 * q * q))
    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    if not (t0 > 0 and PI * N * t0 > 2 * (su - 1) and ratio < 1 and c * U >= 1):
        refuse(f"{tag}: parameters outside the hypotheses of the bounds")
    tail_d = finite(Wm * 108 / PI * up(t0 ** (sl - 1), t0 ** (su - 1)) * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio), "TAIL_D")
    tail_u = finite(SAW * (38 if TWO else {"nacl": 64, "cscl": 75, "zns": 42}[X]) / c * (-c * U).exp(), "TAIL_U")
    # QERR: sum over the segments [u1, u2], u2 = min(2 u1, U), from 1/t0 to U, of (64/15) M rho^-2(GLn-1) / (rho^2 - 1) h, rho = 4,
    # M bounding the integrand on the Bernstein ellipse E_4 around [u1, u2]: with m = (u1 + u2)/2, h = (u2 - u1)/2, on E_4
    # Re z >= m - (17/8) h and |z| <= m + (17/8) h  (for u2 = 2 u1: 0.4375 u1 and 2.5625 u1). A segment end 2 u1 that overlaps U
    # (balls not separated) closes the last segment with the union ball; the constants are then computed from that ball.
    qerr = arb(0); u1 = 1 / t0; nseg = 0
    if not u1 < U: refuse(f"{tag}: 1/t0 < U does not hold")
    while True:
        if u1 * 2 < U: u2, last = u1 * 2, False
        elif u1 * 2 >= U: u2, last = U, True
        else: u2, last = (u1 * 2).union(U), True
        nseg += 1
        if nseg > 10000: refuse("too many segments")
        m, h = (u1 + u2) / 2, (u2 - u1) / 2
        rez = (m - arb(17) / 8 * h).lower(); absz = (m + arb(17) / 8 * h).upper(); hu = h.upper()
        if not rez > 0: refuse(f"{tag}: the Bernstein ellipse of segment {nseg} reaches Re z <= 0")
        # both a1 and a2 bound E from above; a2 only when its denominator is positive
        a1 = finite((PI / (c * rez)).sqrt() / 2, "E bound a1")
        den = 1 - (-3 * c * rez).exp()
        a2 = (-c * rez).exp() / den if den > 0 else None
        E = a2 if (a2 is not None and a2.is_finite() and a2 < a1) else a1
        if X == "nacl": phi = 8 * absz ** arb(1.5) * E ** 3
        elif X == "cscl": phi = arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
        elif TWO: phi = absz ** arb(1.5) * E * (1 + 2 * E) ** 2 * 3 / 4   # |R| bound of ADDENDUM_PB_ZNS2 3
        else: phi = absz ** arb(1.5) * E * ((1 + 2 * E) ** 2 * 3 / 4 + E * E / 2)   # (1/2)[(3/2) E (1+2E)^2 + E^3], E built on c'
        qerr += arb(64) / 15 * up(rez ** (-sl - 1), rez ** (-su - 1)) * SAW * phi * arb(4) ** (-2 * (GLn - 1)) / 15 * hu
        u1 = u2
        if last: break
    finite(qerr, "QERR")
    if nseg != row["segments"]: refuse(f"{tag}: {nseg} segments recomputed, {row['segments']!r} stored")
    stored = arb(0)
    for name, rec in (("TAIL_D", tail_d), ("TAIL_U", tail_u), ("QERR", qerr)):
        st = num(row[name], f"{tag} {name}"); stored += st.upper()
        if not st.upper() >= rec.upper():
            why.append(f"{tag}: claimed {name} {st.upper().str(4)} < recomputed {rec.upper().str(4)}")
    v, vr = ball(row["value_re"], f"{tag} value_re")
    vi, _ = ball(row["value_im"], f"{tag} value_im")
    if not vi.contains(0): why.append(f"{tag}: the imaginary part excludes 0")
    scale = finite((PI ** sig * acb(sig).rgamma().real).upper(), "pi^s / Gamma(s)")
    need = (up(tail_d + tail_u + qerr, stored) * scale).upper()
    if TWO:   # VR-25 F2: the value depends on C through C U^(3/2-s)/(s-3/2); the stored C's uncertainty must fit in the radius
        cball = num(row["C_polar_re"], f"{tag} C").union(Crec)
        dC = (abs(cball - Crec).upper() + cball.rad() + num(row["C_polar_im"], f"{tag} C im").rad() * 2)
        need = (need + dC * up(U ** (arb(1.5) - sl), U ** (arb(1.5) - su)) / (sl - arb(1.5)) * scale).upper()
    need = up(need, abs(v.mid()) * arb(2) ** (-prec))
    if not vr >= need: why.append(f"{tag}: value radius {vr.str(4)} below the scaled error terms {need.str(4)}")
    if not (v > 0 or v < 0): why.append(f"{tag}: value interval contains 0")
    signs.append(1 if v > 0 else -1)
    if row["sign_re"] != signs[-1]: why.append(f"{tag}: stored sign_re {row['sign_re']!r} contradicts the value")
if len(signs) == 2 and signs[0] == signs[1]: why.append("no sign change between the two points")


def outward(x: arb, down: bool) -> str:
    """A 36-digit decimal that is <= x (down) or >= x (up), checked in ball arithmetic."""
    y, step = x, abs(x) * arb(10) ** -34
    for _ in range(4):
        t = y.str(36, radius=False)
        if (arb(t) <= x) if down else (arb(t) >= x): return t
        y = y - step if down else y + step
    refuse("cannot round the bracket outward")


if not why:
    lo = outward(rows[0]['_sig'].lower(), True)
    if not arb(lo) > arb(1.5): refuse(f"the printed lower end {lo} does not exceed 3/2 (sixth V2, B6-F1)")
    why = [f"real root of F in [{lo}, {outward(rows[1]['_sig'].upper(), False)}] (outward hull of the two s balls)"]
print("ACCEPT" if why[0].startswith("real root") else "REFUSE", *why, sep="\n  ")
sys.exit(0 if why[0].startswith("real root") else 1)
