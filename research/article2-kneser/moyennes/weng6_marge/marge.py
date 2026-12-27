#!/usr/bin/env python3
"""Marge m_a du troisième addendum de WENG6 (exploratoire). Rédigé avec l'assistance d'une IA (Claude Code).
Décomposition et contrôles : CHOIX.md. Usage : marge.py <out_prefix> [controls-only]"""
import sys, os, json, math, itertools, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "weng6_arb"))
from flint import arb, acb, ctx
import weng6_arb as W

CFG = {"prec": 300, "NQ": 2000, "delta_num": 35, "delta_den": 100, "xmax": 200}
S = W.Setup(CFG); pi = arb.pi(); sq2 = arb(2).sqrt(); T0 = time.time()
A_VALS = [(1 / sq2, "2^(-1/2)"), (arb(74) / 100, "0.74"), (arb(77) / 100, "0.77"), (arb(80) / 100, "0.80")]
avals = [a for a, _ in A_VALS]; names = [n for _, n in A_VALS]
out = sys.argv[1]
def log(*x):
    print(*x, flush=True)

def xi(w, mutant=False):
    return (1 if mutant else 2) * (pi ** (-w / 2)) * (w / 2).gamma() * w.zeta()
def h(a, s, mutant=False):
    b = sq2 / a; e = -4 * s / 3
    return xi(2 * s, mutant) * (acb(2) ** (-2 * s / 3)) * (3 / (4 * s)) * (acb(a) ** e - acb(b) ** e)

G, masses = W.build_family(S, avals, 24, 8, 48, log)
C0 = W.c0_matrix(S, G); del G
def F(s):
    """F_a(s) for the four values of a (list of acb)."""
    As = W.A_direct(S, C0, s); Ac = W.A_direct(S, C0, arb(3) / 2 - s.conjugate())
    fac = (-S.phi * s.imag).exp()
    return [W.assemble(S, s, As[j], Ac[j], masses[j]) * fac for j in range(len(avals))]

fails = []
def check(name, ok, detail):
    log(f"[{'PASS' if ok else 'FAIL'}] {name}  {detail}")
    if not ok: fails.append(name)

# C1 direct lattice sum at s = 6 + 3i, integrated over the window (Gauss-Legendre in log r)
def lam_direct(r, s, K=14):
    al = (arb(2) / r) ** (arb(2) / 3); cnt = {}
    for i, j, k in itertools.product(range(-K, K + 1), repeat=3):
        if (i, j, k) == (0, 0, 0): continue
        key = ((2 * i + k) ** 2 + (2 * j + k) ** 2, k * k); cnt[key] = cnt.get(key, 0) + 1
    tot = acb(0)
    for (m, kk), c in cnt.items(): tot += c * (acb(al * (arb(m) + r * r * kk) / 4) ** (-s))
    return (pi ** (-s)) * s.gamma() * tot
s1 = acb(6, 3); xs, ws = W.gauss(24); Fv = F(s1)
for j in (0, 3):
    a = avals[j]; lo = a.log(); hi = (sq2 / a).log(); half = (hi - lo) / 2; d = acb(0)
    for x, w in zip(xs, ws): d += half * w * lam_direct((lo + half * (x + 1)).exp(), s1)
    rel = float((abs(Fv[j] - d) / abs(d)).mid())
    check("C1 evaluator against direct lattice sum at 6+3i", rel < 1e-5, f"a = {names[j]}: relative gap {rel:.2e}")
# C2, C3 pole at 3/2
eps = arb(10) ** -6; s2 = acb(arb(3) / 2 + eps, eps); Fv = F(s2)
for j in range(4):
    D = Fv[j] - h(avals[j], s2) - h(avals[j], arb(3) / 2 - s2)
    Dm = Fv[j] - h(avals[j], s2, True) - h(avals[j], arb(3) / 2 - s2, True)
    check("C2 pole at 3/2 cancelled", float(abs(D).mid()) < 50, f"a = {names[j]}: |F| = {float(abs(Fv[j]).mid()):.3e}, |D| = {float(abs(D).mid()):.3e}")
    check("C3 mutant (factor 2 dropped) must not cancel", float(abs(Dm).mid()) > 1e4, f"a = {names[j]}: |D_mutant| = {float(abs(Dm).mid()):.3e}")
# C4 on the critical line
for t in (10, 60, 200):
    s3 = acb(arb(3) / 4, t); Fv = F(s3); As = W.A_direct(S, C0, s3)
    for j in (0, 2):
        ref = W.f_line(S, arb(t), As[j], masses[j]) * (-S.phi * t).exp()
        # F_a(s) = e^{i phi s} B(s); on the line e^{i phi 3/4} B is real up to the factor in f_line
        rel = float((abs(abs(Fv[j]) - abs(ref)) / abs(ref)).mid())
        check("C4 |F| on the line against f_line", rel < 1e-20, f"a = {names[j]}, t = {t}: relative gap {rel:.2e}")
log(f"controls done {time.time() - T0:.0f} s; failures: {fails}")
if fails: sys.exit(1)
if len(sys.argv) > 2: sys.exit(0)

# sweep s = 0.80 + i t
sg = arb(4) / 5; sc = arb(7) / 10; step = arb(1) / 20; n = 319 * 20 + 1; one = arb(1)
res = {nm: {"t": [], "m": [], "den": [], "absD": [], "absF": []} for nm in names}
g1 = W.scan(S, C0, sg, one, step, n); g2 = W.scan(S, C0, sc, one, step, n); bad = 0
for (j, r1), (_, r2) in zip(g1, g2):
    t = one + step * j; s = acb(sg, t); fac = (-S.phi * t).exp()
    for col in range(4):
        Fv = W.assemble(S, s, r1[col], r2[col], masses[col]) * fac
        h1 = h(avals[col], s); h2 = h(avals[col], arb(3) / 2 - s); h2b = h(avals[col], arb(3) / 2 - s.conjugate())
        D = Fv - h1 - h2; den = abs(h1) - abs(h2b); m = abs(D) / den
        if den.contains(0) or float(D.rad() if hasattr(D, 'rad') else 0) > 0: pass
        if not (abs(D).rad() < abs(D).mid() * 1e-6): bad += 1
        nrm = float(abs(h1).mid())
        r = res[names[col]]; r["t"].append(round(1 + j / 20, 2)); r["m"].append(float(m.mid())); r["den"].append(float((den / abs(h1)).mid()))
        r["absD"].append(float((abs(D) / abs(h1)).mid())); r["absF"].append(float((abs(Fv) / abs(h1)).mid()))
    if j % 640 == 0: log(f"sweep j = {j}/{n} {time.time() - T0:.0f} s")
json.dump({"sigma": 0.8, "config": CFG, "points_with_wide_ball": bad, "note": "den, absD, absF are divided by |h_a(s)|", "series": res}, open(out + "_series.json", "w"))
lines = [f"marge m_a(t), s = 0.80 + i t, pas 0.05 ; points dont la boule de |D| est large (> 1e-6 relatif) : {bad}"]
for nm in names:
    r = res[nm]; lines.append(f"a = {nm}")
    for lo, hi in ((1, 20), (20, 40), (40, 80), (80, 160), (160, 320)):
        idx = [i for i, t in enumerate(r["t"]) if lo <= t <= hi]; ms = sorted(r["m"][i] for i in idx)
        neg = sum(1 for i in idx if r["den"][i] <= 0); below = sum(1 for i in idx if 0 <= r["m"][i] < 1 and r["den"][i] > 0)
        imax = max(idx, key=lambda i: r["m"][i])
        lines.append(f"  t in [{lo};{hi}] : points {len(idx)}, denominateur <= 0 : {neg}, m < 1 : {below} ({100 * below / len(idx):.1f} %), "
                     f"mediane {ms[len(ms) // 2]:.4f}, max {r['m'][imax]:.4f} a t = {r['t'][imax]}, min den/|h| {min(r['den'][i] for i in idx):.4f}")
open(out + "_summary.txt", "w").write("\n".join(lines) + "\n"); log("\n".join(lines)); log(f"done {time.time() - T0:.0f} s")
