import sys, json, math, numpy as np
sys.argv = ["x", "2000", "0.35"]
exec(open("weng1b.py").read().split('R = {"NQ"')[0])
rot = np.exp(1j * PHI * .75)
def fam(lo, hi, K=20):
    x, w = np.polynomial.legendre.leggauss(K); L = (math.log(hi) - math.log(lo)) / 2; lr = math.log(lo) + L * (x + 1)
    acc = {+1: [0, 0], -1: [0, 0]}
    for li, wi in zip(lr, w):
        gp = gpair(math.exp(li))
        for k in (1, -1): acc[k][0] = acc[k][0] + wi * L * gp[k][0]; acc[k][1] = acc[k][1] + wi * L * gp[k][1]
    return {k: tuple(v) for k, v in acc.items()}, 2 * L
R = {}
for a in np.round(np.arange(.50, 1.2001, .01), 2):
    FG, M = fam(a, 2 ** .5 / a); f = lambda s: Bfun(s, FG, M); out = {}
    for T1 in (40, 60):
        ts = np.linspace(1, T1, 30000 * T1 // 40); fl = (f(.75 + 1j * ts) * rot).real
        idx = np.where(np.diff(np.sign(fl)) != 0)[0]; on = len(idx); tot = winding(f, -1.5, 3.0, 1, T1, n=2500 * T1 // 40)
        zs = ts[idx]; gaps = np.diff(zs)
        out[T1] = {"total": round(tot, 2), "sur_droite": on, "hors": round(tot - on, 2), "zeros_droite": np.round(zs, 3).tolist(),
                   "plus_petit_ecart": float(gaps.min()) if len(gaps) else None, "ou": float(zs[np.argmin(gaps)]) if len(gaps) else None}
    R[f"{a:.2f}"] = out; print(f"a={a:.2f} T40: hors={out[40]['hors']:5} (tot {out[40]['total']}) écart min {out[40]['plus_petit_ecart']:.3f} à T={out[40]['ou']:.1f} | T60: hors={out[60]['hors']} (tot {out[60]['total']})", flush=True)
json.dump(R, open("RESULT_WENG6.json", "w"), indent=1)
