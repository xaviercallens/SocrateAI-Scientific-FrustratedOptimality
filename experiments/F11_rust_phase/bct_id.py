"""F11 E3: identify the 'other' minima of the family f_{a,w} (Tier X). A covolume-one Gram matrix with three equal diagonal
entries d and off-diagonal moduli {b, b, c} with c = |d - 2b| is the Gram matrix of BCT(A, C) in the basis of three
body-diagonal vectors (+-sqrtA/2, +-sqrtA/2, sqrtC/2): d = A/2 + C/4, b = C/4, c = |A/2 - C/4|  ->  C = 4b, A = 2(d - b).
Check det: A^2 C / 4 = 1.  FCC: c/a = sqrt2, BCC: c/a = 1, mcc: c/a = 2^(1/4).
Run: python3 -I bct_id.py runs/family_v2.jsonl"""
import sys, json, math
def det3(g): return (g[0]*(g[4]*g[8]-g[5]*g[7]) - g[1]*(g[3]*g[8]-g[5]*g[6]) + g[2]*(g[3]*g[7]-g[4]*g[6]))
def bct(g):
    d = [g[0], g[4], g[8]]; o = sorted([abs(g[1]), abs(g[2]), abs(g[5])])
    if max(d) - min(d) > 1e-8: return None
    dm = sum(d) / 3
    for b, c in ((o[1], o[0]) if abs(o[1]-o[2]) < 1e-8 else (None, None),):
        if b is None: return None
        if abs(c - abs(dm - 2*b)) > 1e-8: return None
        C = 4*b; A = 2*(dm - b)
        if abs(A*A*C/4 - 1) > 1e-8: return None
        return A, C, math.sqrt(C/A)
    return None
recs = [json.loads(l) for l in open(sys.argv[1])]
def lmin(p): h = p["hess_over_V"]; return h[0] > 1e-9*abs(h[-1])
print("| a | u = w a^{3/2} | w | phase found | BCT? A, C | c/a | V | (V_FCC - V)/V | (V_BCC - V)/V | (V_mcc - V)/V | margin to next local min found | hits | Hessian eig / V | Gram matrix (row-major) |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
n = nb = 0; pairs = {}
for r in recs:
    ph = [p for p in r["phases"] if lmin(p)]
    for i, p in enumerate(ph):
        if p["name"] != "other": continue
        n += 1
        idt = bct(p["gram"])
        if idt: nb += 1; pairs[(r["a"], r["u"])] = idt[2]
        rv = r["refV"]; V = p["V"]
        nxt = ph[i+1]["V"] if i+1 < len(ph) else None
        mg = f"{(nxt - V)/V:.4e} ({ph[i+1]['name']})" if (i == 0 and nxt) else ("-" if i == 0 else "not ground state")
        print(f"| {r['a']:g} | {r['u']:g} | {r['w']:.6g} | {'ground' if i == 0 else 'local'} | "
              + (f"A = {idt[0]:.10f}, C = {idt[1]:.10f}" if idt else "NOT BCT") + f" | {idt[2]:.10f} | " if idt else "| - | "
              + "") if False else None
        ca = f"{idt[2]:.10f}" if idt else "-"
        ac = f"A = {idt[0]:.10f}, C = {idt[1]:.10f}" if idt else "NOT BCT"
        print(f"| {r['a']:g} | {r['u']:g} | {r['w']:.6g} | {'ground state' if i == 0 else 'local min'} | {ac} | {ca} | {V:.10e} | "
              f"{(rv['FCC']-V)/V:.4e} | {(rv['BCC']-V)/V:.4e} | {(rv['mcc']-V)/V:.4e} | {mg} | {p['hits']} | "
              f"{', '.join(f'{x:.6g}' for x in p['hess_over_V'])} | {', '.join(f'{x:.12f}' for x in p['gram'])} |")
print(f"\n'other' strict local minima: {n}; identified as BCT: {nb}")
print("duality check (c/a at u times c/a at 1/u, expected sqrt2 = 1.41421356 for dual BCT lattices):")
for (a, u), ca in sorted(pairs.items()):
    if u < 1 and (a, round(1/u, 10)) in {(k[0], round(k[1], 10)) for k in pairs}:
        k2 = [k for k in pairs if k[0] == a and abs(k[1] - 1/u) < 1e-9]
        if k2: print(f"  a = {a:g}, u = {u:g}: {ca:.10f} x {pairs[k2[0]]:.10f} = {ca*pairs[k2[0]]:.10f}")
