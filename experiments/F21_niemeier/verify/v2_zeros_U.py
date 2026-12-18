"""F21 verifier, checks 4 and 7: independent recomputation (mpmath, 50 digits, verifier's own tau table from v1_theta.py).
 A. Newton (own iteration, started OFF the producer's values) for the six certified zeros; test that the limit lies in
    the producer's square, |Z'| != 0, winding number on the producer's square by a numerical contour sum, and a
    Rouche-type comparison with the linearisation on the boundary.
 B. U(h) for all 19 h with each criterion on the grid 12 + k/1000 (bisection + check of k-1 / k + monotonicity samples).
 C. Mutants: the same comparisons with wrong formulas.
Not a certificate (floating point, truncated series with a tail estimate); it is a cross-check of the Arb run.
Usage: python3 -I v2_zeros_U.py <tau.json> <producer e1b_results.json> <out.json>
"""
import sys, json, time
from mpmath import mp, mpf, mpc, zeta, exp, log, pi, arg, fabs
mp.dps = 50
t0 = time.time()
TAU = json.load(open(sys.argv[1])); PROD = json.load(open(sys.argv[2])); OUT = sys.argv[3]
NS = 3000; assert len(TAU) >= NS + 1
LOGN = [None] + [log(mpf(n)) for n in range(1, NS + 1)]
K0 = mpf(65520) / 691
HS = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]

def LD(s, N=NS):
    """L(Delta, s), sum to N.  Tail <= sum_{n>N} d(n) n^(5.5-sigma) < 1e-18 for sigma >= 12.04, N = 3000."""
    return sum(TAU[n] * exp(-s * LOGN[n]) for n in range(1, N + 1) if TAU[n])
def LDp(s, N=NS):
    return sum(-LOGN[n] * TAU[n] * exp(-s * LOGN[n]) for n in range(2, N + 1) if TAU[n])

def Z(s, h, mut=None, N=NS):
    K = K0; shift = 11; sign = 1
    if mut == "K_inverted": K = mpf(691) / 65520
    if mut == "delta_sign": sign = -1
    if mut == "zeta_s_minus_12": shift = 12
    if mut == "roots_12h": h = h / mpf(2)
    return K * zeta(s) * zeta(s - shift) + sign * (24 * h - K) * LD(s, N)
def Zp(s, h):
    return K0 * (zeta(s, derivative=1) * zeta(s - 11) + zeta(s) * zeta(s - 11, derivative=1)) + (24 * h - K0) * LDp(s)

def newton(s, h):
    for it in range(60):
        st = Z(s, h) / Zp(s, h)
        s = s - st
        if fabs(st) < mpf(10) ** -35: return s, it + 1
    return None, 60

def winding(h, c, hs, per_side=16, mut=None):
    cs = [c + mpc(-hs, -hs), c + mpc(hs, -hs), c + mpc(hs, hs), c + mpc(-hs, hs)]
    pts = [cs[i] + (cs[(i + 1) % 4] - cs[i]) * mpf(k) / per_side for i in range(4) for k in range(per_side)]
    vals = [Z(p, h, mut) for p in pts]
    tot = mpf(0); maxstep = mpf(0)
    for i in range(len(vals)):
        d = arg(vals[(i + 1) % len(vals)] / vals[i]); tot += d; maxstep = max(maxstep, fabs(d))
    return tot / (2 * pi), maxstep, pts, vals

res = {"zeros": [], "U": {}, "mutants": {}}
# ---------------- A. zeros.  Targets = every certified square of the producer's run 2 (controls C1, HA1, h = 0, h = 2)
targets = [(0, PROD["controls"]["C1"], "C1")] + [(2, z, "HA1") for z in PROD["HA1"]]
for h in ("0", "2"):
    targets += [(int(h), z, "search") for z in PROD["zeros"][h]["certified"]]
print("A. zeros (Newton started at producer centre + (0.004 - 0.003i), i.e. outside the producer's square)")
allok = True
for h, z, tag in targets:
    assert z["certified_one_zero"]
    c = mpc(repr(z["re"]), repr(z["im"])); hs = mpf(repr(z["half_side"]))
    rho, its = newton(c + mpc("0.004", "-0.003"), h)
    inside = rho is not None and fabs(rho.real - c.real) < hs and fabs(rho.imag - c.imag) < hs
    zp = Zp(rho, h)
    # truncation stability: same residual with a 2000-term series
    resid = fabs(Z(rho, h)); resid2 = fabs(Z(rho, h, N=2000))
    w, maxstep, pts, vals = winding(h, c, hs)
    # Rouche-type check on the sampled boundary: |Z(s) - Z'(rho)(s - rho)| < |Z'(rho)(s - rho)|
    rouche = max(fabs(v - zp * (p - rho)) / fabs(zp * (p - rho)) for p, v in zip(pts, vals))
    minZ = min(fabs(v) for v in vals)
    ok = bool(inside and fabs(w - 1) < mpf("1e-20") and rouche < mpf("0.5") and maxstep < 1)
    allok = allok and ok
    rec = {"h": h, "tag": tag, "producer_centre": [z["re"], z["im"]], "half_side": z["half_side"],
           "verifier_zero": [mp.nstr(rho.real, 25), mp.nstr(rho.imag, 25)], "newton_iterations": its,
           "dist_to_producer_centre": mp.nstr(fabs(rho - c), 5), "inside_producer_square": bool(inside),
           "abs_Z_at_zero": mp.nstr(resid, 5), "abs_Z_at_zero_N2000": mp.nstr(resid2, 5), "abs_Zprime": mp.nstr(fabs(zp), 8),
           "winding_numeric": mp.nstr(w, 22), "max_arg_step": mp.nstr(maxstep, 5), "min_abs_Z_on_square": mp.nstr(minZ, 6),
           "rouche_ratio_max": mp.nstr(rouche, 5), "ok": ok}
    res["zeros"].append(rec)
    print(f" h={h} [{tag}] rho = {mp.nstr(rho.real, 16)} + {mp.nstr(rho.imag, 16)} i | dist to centre {rec['dist_to_producer_centre']}"
          f" | inside square {inside} | |Z(rho)| {rec['abs_Z_at_zero']} (N=2000: {rec['abs_Z_at_zero_N2000']}) | |Z'| {rec['abs_Zprime']}"
          f" | winding {mp.nstr(w, 12)} | Rouche ratio {rec['rouche_ratio_max']} | ok {ok}  [{time.time()-t0:.0f}s]", flush=True)
# negative control of my winding routine (producer's C3 square)
c3 = mpc(repr(PROD["HA1"][0]["re"] + 0.05), repr(PROD["HA1"][0]["im"]))
w3 = winding(2, c3, mpf("0.001"))[0]; print(" negative control (C3 square): winding", mp.nstr(w3, 8))
res["C3_winding"] = mp.nstr(w3, 8); allok = allok and fabs(w3) < mpf("1e-20")
res["zeros_all_ok"] = bool(allok)

# ---------------- B. U(h)
mp.dps = 40
NR = 1200                                    # real sigma >= 12.001: tail < sum_{n>1200} d(n) n^-6.5 < 1e-16
def LDreal(sig): return sum(TAU[n] * exp(-sig * LOGN[n]) for n in range(1, NR + 1) if TAU[n])
cache = {}
def quantities(k, mut=None):
    key = (k, mut)
    if key not in cache:
        sig = 12 + mpf(k) / 1000
        sh = 12 if mut == "zeta_s_minus_12" else 11
        z1, z11, z55 = zeta(sig), zeta(sig - sh), zeta(sig - mpf(11) / 2)
        m = zeta(2 * sig) * zeta(2 * sig - 2 * sh) / (z1 * z11 * z55 ** 2)
        M = z1 * z11 * z55 ** 2 / zeta(2 * sig - 11) ** 2
        cache[key] = (sig, z1, z11, m, M, LDreal(sig))
    return cache[key]
def margins(h, k, mut=None):
    """margin > 0 <=> criterion holds at sigma = 12 + k/1000.  Returns dict criterion -> margin."""
    sig, z1, z11, m, M, ld = quantities(k, mut)
    K = mpf(691) / 65520 if mut == "K_inverted" else K0
    hh = h / mpf(2) if mut == "roots_12h" else mpf(h)
    sign = -1 if mut == "delta_sign" else 1
    coef = sign * (24 * hh - K)
    w = fabs(-coef / K)
    Zr = K * z1 * z11 + coef * ld
    a1 = K + coef                                                    # coefficient of 1^-s
    a2 = K * (1 + 2 ** 11) + coef * TAU[2]                           # coefficient of 2^-s
    out = {"ii": m - w, "iii": w - M}
    out["i"] = (2 * a1 - Zr) if h >= 1 else (2 * a2 * mpf(2) ** (-sig) - Zr)
    return out
def first_k(h, crit, mut=None, kmax=2000):
    lo, hi = 0 if mut != "zeta_s_minus_12" else 1000, kmax           # mutant zeta(s-12) only makes sense for sigma > 13
    if not margins(h, hi, mut)[crit] > 0: return None
    lo += 1
    if margins(h, lo, mut)[crit] > 0: return lo
    while hi - lo > 1:                                               # invariant: fails at lo, holds at hi
        mid = (lo + hi) // 2
        if margins(h, mid, mut)[crit] > 0: hi = mid
        else: lo = mid
    return hi
print("B. U(h) (verifier, mpmath) vs producer")
Uok = True
for h in HS:
    f = {}
    for crit in ("i", "ii", "iii"):
        k = first_k(h, crit)
        if k is not None: f[crit] = k
    kb = min(f.values()); cb = [c for c in f if f[c] == kb][0]
    pk = {("i" if c == "i" else c): round((v - 12) * 1000) for c, v in PROD["U"][str(h)]["criteria_first_sigma"].items()}
    pU = round((PROD["U"][str(h)]["U"] - 12) * 1000)
    # the producer's loop stops at k = 1412, so criteria first true beyond the k where every h has (i) are absent there
    agree = (kb == pU) and all(f.get(c) == v for c, v in pk.items()) and all(c in pk or f[c] > 1412 for c in f)
    mk = margins(h, kb)[cb]; mk1 = margins(h, kb - 1)[cb] if kb > 1 else None
    # monotonicity samples of each margin-defining quantity along the grid (every 37th k)
    Uok = Uok and agree
    res["U"][str(h)] = {"U": 12 + kb / 1000, "criterion": cb, "first_k": f, "producer_first_k": pk, "agree": bool(agree),
                        "margin_at_U": mp.nstr(mk, 6), "margin_at_U_minus_0.001": None if mk1 is None else mp.nstr(mk1, 6)}
    print(f" h={h:>2}: U = {12 + kb/1000:.3f} ({cb}); first k: {f}; producer: U k={pU}, {pk}; agree {agree};"
          f" margin at U {mp.nstr(mk, 4)}, at U-0.001 {None if mk1 is None else mp.nstr(mk1, 4)}", flush=True)
res["U_all_agree"] = bool(Uok)
# monotonicity of m (increasing), M (decreasing), Z_h(sigma) (decreasing), 2^sigma Z_0(sigma) (decreasing) on samples
ks = list(range(1, 2001, 37)) + [2000]
q = [quantities(k) for k in ks]
mono = {"m_increasing": all(q[i][3] < q[i + 1][3] for i in range(len(q) - 1)),
        "M_decreasing": all(q[i][4] > q[i + 1][4] for i in range(len(q) - 1)),
        "Zh_decreasing_all_h": all((K0 * q[i][1] * q[i][2] + (24 * h - K0) * q[i][5]) > (K0 * q[i + 1][1] * q[i + 1][2] + (24 * h - K0) * q[i + 1][5])
                                   for h in HS for i in range(len(q) - 1)),
        "2^sigma_Z0_decreasing": all(2 ** q[i][0] * (K0 * q[i][1] * q[i][2] - K0 * q[i][5]) > 2 ** q[i + 1][0] * (K0 * q[i + 1][1] * q[i + 1][2] - K0 * q[i + 1][5])
                                     for i in range(len(q) - 1))}
print(" monotonicity on", len(ks), "grid samples:", mono); res["monotonicity_samples"] = mono
print(f" [{time.time()-t0:.0f}s]", flush=True)

# ---------------- C. mutants: would the comparison with the producer's numbers catch a wrong formula?
print("C. mutants")
mp.dps = 30
for mut in ("delta_sign", "K_inverted", "zeta_s_minus_12", "roots_12h"):
    # zeros: is the producer's square still a 'one zero' square for the mutated function?  (HA1 centre 1 and Leech C1)
    zc = []
    for h, z, tag in targets[:2]:
        c = mpc(repr(z["re"]), repr(z["im"])); hs = mpf(repr(z["half_side"]))
        if mut == "zeta_s_minus_12" and c.real < 13.01:
            w = None; a0 = fabs(Z(c, h, mut, N=1500))               # outside the mutant's half-plane; evaluate anyway
            w = winding(h, c, hs, per_side=8, mut=mut)[0]
        else:
            a0 = fabs(Z(c, h, mut, N=1500)); w = winding(h, c, hs, per_side=8, mut=mut)[0]
        zc.append({"h": h, "abs_Zmut_at_centre": mp.nstr(a0, 5), "winding": mp.nstr(w, 6), "caught": bool(fabs(w - 1) > mpf("0.5"))})
    diffs = []
    mp.dps = 40
    for h in (0, 2, 3, 4, 8, 46):
        f = {}
        for crit in ("i", "ii", "iii"):
            k = first_k(h, crit, mut)
            if k is not None: f[crit] = k
        kb = min(f.values()) if f else None
        pU = round((PROD["U"][str(h)]["U"] - 12) * 1000)
        diffs.append({"h": h, "U_mutant": None if kb is None else 12 + kb / 1000, "U_producer": 12 + pU / 1000, "caught": kb != pU})
    mp.dps = 30
    res["mutants"][mut] = {"zeros": zc, "U": diffs}
    print(f" {mut}: zero squares caught {[x['caught'] for x in zc]} (|Zmut(centre)| {[x['abs_Zmut_at_centre'] for x in zc]}, winding {[x['winding'] for x in zc]});"
          f" U caught {[(d['h'], d['caught'], d['U_mutant']) for d in diffs]}  [{time.time()-t0:.0f}s]", flush=True)
json.dump(res, open(OUT, "w"), indent=1)
print("zeros_all_ok", res["zeros_all_ok"], "U_all_agree", res["U_all_agree"], f"total {time.time()-t0:.0f}s")
