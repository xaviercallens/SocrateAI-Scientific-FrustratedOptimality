"""F21 E1b (addendum 7: certification ladder (hs, Kseg) changed, nothing else): the Epstein zeta functions of the 24 Niemeier lattices (19 distinct Coxeter numbers h), in Arb.

theta_h = E12 + (24h - K) Delta, K = 65520/691  =>  for Re s > 12 (norm |x|^2/2 = n):
    Z_h(s) = sum_{n>=1} a_h(n) n^-s = K zeta(s) zeta(s-11) + (24h - K) L(Delta, s),   a_h(1) = 24h.
Z_h(s) = 0  <=>  G(s) := zeta(s) zeta(s-11) / L(Delta, s) = w_h := 1 - 24h/K.

Part A (zeros): floating scan of G on four vertical lines + Newton (search only), then Arb certification by the
  argument principle on a small square (same method as experiments/F1_leech_zeros/certify_Z.py, re-implemented for
  general h; only tau_list is imported from F1).
Part B (zero-free half-planes): U(h) = smallest sigma0 in {12.001, 12.002, ...} with one certified criterion, each
  monotone in sigma (proofs in PREREG section 3):
   (i)   h >= 1:  Z_h(sigma0) < 48h                (n = 1 term dominates; a_h(n) >= 0)
   (i0)  h = 0:   Z_0(sigma0) < 2 a(2) 2^-sigma0   (n = 2 term dominates; reproduces F2's 13.412)
   (ii)  |w_h| < m(sigma0) := zeta(2s) zeta(2s-22) / (zeta(s) zeta(s-11) zeta(s-11/2)^2)      [|G| >= m]
   (iii) |w_h| > M(sigma0) := zeta(s) zeta(s-11) zeta(s-11/2)^2 / zeta(2s-11)^2               [|G| <= M]
Usage: python3 -I f21_e1.py <out.json>
"""
import sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "F1_leech_zeros"))
from flint import arb, acb, ctx, fmpq
import leech_zeta as L1                      # only tau_list is used

t0 = time.time(); OUT = sys.argv[1]
HS = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
NIEMEIER_H = [46, 30, 30, 25, 22, 18, 18, 16, 14, 13, 12, 12, 10, 10, 9, 8, 7, 6, 6, 5, 4, 3, 2, 0]   # 24 lattices
assert sorted(set(NIEMEIER_H)) == HS and len(NIEMEIER_H) == 24
N = 500
TAU = L1.tau_list(N)
assert TAU[1] == 1 and TAU[2] == -24 and TAU[3] == 252 and TAU[11] == 534612
KQ = fmpq(65520, 691)
DRIVE_TABLE = {0: 12.912, 2: 12.539, 3: 12.270, 4: 12.116, 5: 12.167, 6: 12.174, 7: 12.176, 8: 12.177, 12: 12.176,
               46: 12.159}
DRIVE_H2 = [("12.366224027678608", "14.008192766624866"), ("12.048772992845401", "49.441283194600246"),
            ("12.192354941527365", "95.014244914140776")]
LEECH_CONTROL = ("12.3840149465", "23.3299595748")
res = {"controls": {}, "zeros": {}, "U": {}, "hs": HS}

# ---------------- control C2: coefficients a_h(n) are non-negative integers, a_h(1) = 24h, E8^3 value
def sigma11(n): return sum(d ** 11 for d in range(1, n + 1) if n % d == 0)
c2 = True
for h in HS:
    for n in range(1, 41):
        a = KQ * (sigma11(n) - TAU[n]) + 24 * h * TAU[n]
        c2 = c2 and a.q == 1 and a.p >= 0 and (n != 1 or a.p == 24 * h)
a30_2 = KQ * (sigma11(2) - TAU[2]) + 24 * 30 * TAU[2]
c2 = c2 and a30_2 == 179280                   # theta_{E8^3} = E4^3 = 1 + 720 q + 179280 q^2 + ...
print("C2 (a_h(n) integers >= 0 for n <= 40, a_h(1) = 24h, a_30(2) = 179280):", c2, flush=True)
res["controls"]["C2"] = bool(c2)

# ---------------- rigorous evaluation (prec 200)
def LD(s, sig_min):
    """L(Delta, s) for complex acb s with Re s >= sig_min > 7: partial sum + Deligne tail 2 N^(7-sig)/(sig-7)."""
    tail = 2 * arb(N) ** (7 - sig_min) / (sig_min - 7)
    tot = sum((TAU[n] * acb(n) ** (-s) for n in range(1, N + 1)), acb(0))
    return tot + acb(arb(0, tail), arb(0, tail))

def Zh(s, h, sig_min):
    K = arb(65520) / 691
    return K * s.zeta() * (s - 11).zeta() + (24 * h - K) * LD(s, sig_min)

def ball(z, rad): return acb(arb(z.real, rad), arb(z.imag, rad))

def winding(h, re, im, hs, Kseg):
    """Argument principle on the square centre (re, im) (floats), half-side hs; None if some segment ball contains 0."""
    sig_min = arb(re) - arb(hs) * arb("1.1")
    if not (sig_min > 12): return None
    s0 = complex(re, im)
    cs = [s0 + complex(-hs, -hs), s0 + complex(hs, -hs), s0 + complex(hs, hs), s0 + complex(-hs, hs)]
    total = arb(0)
    for c in range(4):
        p, q = cs[c], cs[(c + 1) % 4]
        for k in range(Kseg):
            a = p + (q - p) * k / Kseg; b = p + (q - p) * (k + 1) / Kseg
            if Zh(ball((a + b) / 2, abs(b - a) / 2 * 1.001), h, sig_min).contains(0): return None
            total += (Zh(acb(b.real, b.imag), h, sig_min) / Zh(acb(a.real, a.imag), h, sig_min)).arg()
    return total / (2 * arb.pi())

def certify(h, re, im):
    ctx.prec = 200
    for hs, Kseg in ((1e-3, 64), (1e-3, 256), (1e-4, 256)):      # addendum 7: more segments, see PREREG
        w = winding(h, re, im, hs, Kseg)
        if w is not None and w > arb("0.5") and w < arb("1.5"):
            return {"re": re, "im": im, "half_side": hs, "winding": w.str(8), "certified_one_zero": True,
                    "re_lower_bound": re - hs}
    return {"re": re, "im": im, "certified_one_zero": False}

# ---------------- control C1 (Leech, h = 0) and C3 (negative control: shifted square has winding 0)
c1 = certify(0, float(LEECH_CONTROL[0]), float(LEECH_CONTROL[1]))
print("C1 (Leech zero of F1/F5 re-certified):", c1, flush=True); res["controls"]["C1"] = c1
ctx.prec = 200
w3 = winding(2, float(DRIVE_H2[0][0]) + 0.05, float(DRIVE_H2[0][1]), 1e-3, 16)
c3 = {"winding": None if w3 is None else w3.str(8), "ok": bool(w3 is not None and abs(w3) < arb("0.5"))}
print("C3 (square shifted by 0.05 from an h = 2 zero: winding 0):", c3, flush=True); res["controls"]["C3"] = c3

# ---------------- HA1: the three h = 2 centres of the Drive document
ha1 = [certify(2, float(a), float(b)) for a, b in DRIVE_H2]
for z in ha1: print("HA1 h=2 Drive centre:", z, flush=True)
res["HA1"] = ha1

# ---------------- Part B: zero-free half-planes
ctx.prec = 200
K = arb(65520) / 691
def LDreal(sig):
    tail = 2 * arb(N) ** (7 - sig) / (sig - 7)
    return sum((TAU[n] * arb(n) ** (-sig) for n in range(1, N + 1)), arb(0)) + arb(0, tail)
first = {h: {} for h in HS}
for k in range(1, 2001):
    sig = arb(12) + arb(k) / 1000
    z1, z11 = sig.zeta(), (sig - 11).zeta()
    z55 = (sig - arb(11) / 2).zeta()
    m = (2 * sig).zeta() * (2 * sig - 22).zeta() / (z1 * z11 * z55 * z55)
    M = z1 * z11 * z55 * z55 / ((2 * sig - 11).zeta() ** 2)
    ld = None
    done = True
    for h in HS:
        w = abs(1 - 24 * h / K); f = first[h]
        if "ii" not in f and w < m: f["ii"] = k
        if "iii" not in f and w > M: f["iii"] = k
        if "i" not in f:
            if ld is None: ld = LDreal(sig)
            Z = K * z1 * z11 + (24 * h - K) * ld
            if h >= 1 and Z < 48 * h: f["i"] = k
            if h == 0 and Z < 2 * arb(196560) * arb(2) ** (-sig): f["i"] = k
        if "i" not in f: done = False
    if done: break
for h in HS:
    f = first[h]; kbest = min(f.values()) if f else None
    res["U"][str(h)] = {"U": None if kbest is None else 12 + kbest / 1000,
                        "criteria_first_sigma": {c: 12 + v / 1000 for c, v in f.items()},
                        "w": float((1 - 24 * h / K).mid()), "drive_estimate": DRIVE_TABLE.get(h)}
    print(f"B: h={h:>2} w={float((1 - 24*h/K).mid()):+.4f}  no zero for Re s >= U = {res['U'][str(h)]['U']}  "
          f"(first certified: {res['U'][str(h)]['criteria_first_sigma']})  Drive estimate {DRIVE_TABLE.get(h)}  "
          f"[{time.time()-t0:.0f}s]", flush=True)

# ---------------- Part A: search (floating, not a certificate) then certification
ctx.prec = 80
LOGN = [None] + [arb(n).log() for n in range(1, 201)]
def G(s):
    ld = acb(0)
    for n in range(1, 201):
        if TAU[n]: ld += TAU[n] * (-s * LOGN[n]).exp()
    return s.zeta() * (s - 11).zeta() / ld
LINES = [12.03, 12.1, 12.25, 12.45]; DT = 0.05; TMAX = 1500.0
nT = int(TMAX / DT)
vals = {}
for sg in LINES:
    vals[sg] = [complex(G(acb(sg, DT * k))) for k in range(1, nT + 1)]
    print(f"A: scanned line sigma = {sg} ({nT} points)  [{time.time()-t0:.0f}s]", flush=True)
Kf = 65520 / 691
def newton(s, w):
    d = 1e-6
    for _ in range(40):
        z = acb(s.real, s.imag)
        f = complex(G(z)) - w
        df = (complex(G(z + d)) - complex(G(z - d))) / (2 * d)
        if df == 0: return None
        step = f / df
        if abs(step) > 0.5: return None
        s = s - step
        if not (11.9 < s.real < 14.5 and -1 < s.imag < TMAX + 2): return None
        if abs(step) < 1e-13: return s
    return None
BUDGET_A = 1320.0                                 # stop the search/certification loop in time for the 30 min budget
for h in HS:
    if time.time() - t0 > BUDGET_A:
        res["zeros"][str(h)] = {"status": "not run: budget"}; print(f"A: h={h}: not run (budget)", flush=True); continue
    w = 1 - 24 * h / Kf
    starts = []
    for sg in LINES:
        v = vals[sg]
        for k in range(1, nT - 1):
            a = abs(v[k] - w)
            if a < abs(v[k - 1] - w) and a <= abs(v[k + 1] - w) and a < 0.3 * abs(w) + 0.005:
                starts.append((a, sg, DT * (k + 1)))
    starts.sort(); starts = starts[:300]
    found = []
    for a, sg, t in starts:
        r = newton(complex(sg, t), w)
        if r is None or r.real <= 12.003 or r.imag <= 0: continue
        if all(abs(r - x) > 1e-6 for x in found): found.append(r)
    found.sort(key=lambda z: -z.real)
    cert = [certify(h, z.real, z.imag) for z in found[:3]]
    ok = [c for c in cert if c["certified_one_zero"]]
    lo = max((c["re_lower_bound"] for c in ok), default=None)
    res["zeros"][str(h)] = {"starts": len(starts), "candidates_re_gt_12.003": len(found),
                            "candidates": [[z.real, z.imag] for z in found[:20]], "certified": cert, "Lo": lo}
    ctx.prec = 80
    print(f"A: h={h:>2}: {len(starts)} starts, {len(found)} candidates with Re > 12.003; certified {len(ok)}/{len(cert)}; "
          f"Lo(h) = {lo}; top: {[(round(z.real, 6), round(z.imag, 4)) for z in found[:3]]}  [{time.time()-t0:.0f}s]",
          flush=True)

# ---------------- verdicts
U = {h: res["U"][str(h)]["U"] for h in HS}
Lo = {h: res["zeros"].get(str(h), {}).get("Lo") for h in HS}
res["verdicts"] = {
    "HA1_h2_three_drive_zeros_certified": all(z["certified_one_zero"] for z in ha1),
    "HA2_h3_at_least_one_certified_zero": Lo[3] is not None,
    "HB1_U4_le_12.02": U[4] is not None and U[4] <= 12.02,
    "HB1_U3_le_12.25": U[3] is not None and U[3] <= 12.25,
    "HB1_U46_le_12.12": U[46] is not None and U[46] <= 12.12,
    "drive_estimates_above_certified_U": [h for h in HS if h in DRIVE_TABLE and U[h] is not None and DRIVE_TABLE[h] > U[h]],
    "HBmin_U4_below_Lo": {str(h): (None if Lo[h] is None else bool(U[4] is not None and U[4] < Lo[h])) for h in HS if h != 4},
    "brackets_Lo_U": {str(h): [Lo[h], U[h]] for h in HS},
    "controls_ok": bool(c2 and c1["certified_one_zero"] and c3["ok"])}
print("VERDICTS:", json.dumps(res["verdicts"]), flush=True)
print(f"total elapsed {time.time()-t0:.1f}s", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
