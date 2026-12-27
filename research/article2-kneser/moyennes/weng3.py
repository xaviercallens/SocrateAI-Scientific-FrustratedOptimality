import sys, json, math, numpy as np
sys.argv = ["x", "2500", "0.35"]
exec(open("weng1b.py").read().split('R = {"NQ"')[0])
rot = np.exp(1j * PHI * .75); line = .75 + 1j * np.linspace(1, 40, 40000)
def fam(lo, hi, K=32):
    x, w = np.polynomial.legendre.leggauss(K); L = (math.log(hi) - math.log(lo)) / 2; lr = math.log(lo) + L * (x + 1)
    acc = {+1: [0, 0], -1: [0, 0]}
    for li, wi in zip(lr, w):
        gp = gpair(math.exp(li))
        for k in (1, -1): acc[k][0] = acc[k][0] + wi * L * gp[k][0]; acc[k][1] = acc[k][1] + wi * L * gp[k][1]
    return {k: tuple(v) for k, v in acc.items()}, 2 * L
R = {}
for a in (.5, .6, .65, .68, .70, 2 ** -.5, .715, .73, .76, .8, .9, 1.0, 1.1):
    FG, M = fam(a, 2 ** .5 / a); f = lambda s: Bfun(s, FG, M)
    tot = winding(f, -1.5, 3.0, 1, 40); fl = f(line) * rot; on = int(np.sum(np.diff(np.sign(fl.real)) != 0))
    R[f"{a:.4f}"] = {"total": round(tot, 3), "sur_droite": on, "hors_droite": round(tot - on, 3)}; print(f"a={a:.4f}", R[f"{a:.4f}"], flush=True)
json.dump(R, open("RESULT_WENG3.json", "w"), indent=1)
