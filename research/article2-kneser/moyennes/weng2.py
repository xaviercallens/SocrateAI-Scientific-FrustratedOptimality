import sys, json, math, numpy as np
sys.argv = ["x", "2500", "0.35"]
src = open("weng1b.py").read().split('R = {"NQ"')[0]; exec(src)
z = np.array([.3 + 7.1j, 1.9 + 22.4j, -.4 + 33.3j, .75 + 12j, 1.2 + 39j]); rot = np.exp(1j * PHI * .75); line = .75 + 1j * np.linspace(1, 40, 40000)
def wfam(lo, hi, wf=lambda r: 1.0, K=40):
    x, w = np.polynomial.legendre.leggauss(K); L = (math.log(hi) - math.log(lo)) / 2; lr = math.log(lo) + L * (x + 1)
    acc = {+1: [0, 0], -1: [0, 0]}; M = 0
    for li, wi in zip(lr, w):
        gp = gpair(math.exp(li)); c = wi * L * wf(math.exp(li)); M += c
        for k in (1, -1): acc[k][0] = acc[k][0] + c * gp[k][0]; acc[k][1] = acc[k][1] + c * gp[k][1]
    return {k: tuple(v) for k, v in acc.items()}, M
def report(FG, M):
    f = lambda s: Bfun(s, FG, M); fe = float(np.max(np.abs(f(z) / f(1.5 - z) * np.exp(1.5j * PHI) - 1)))
    fl = f(line) * rot; return {"equation_fonctionnelle": fe, "signe_sur_droite": int(np.sum(np.diff(np.sign(fl.real)) != 0)), **regions(f)}
R = {}
s2 = 2 ** .5
R["Z1"] = report(*wfam(.5, 2 * s2)); print("Z1", R["Z1"], flush=True)
R["Z2"] = report(*wfam(.85, s2 / .85)); print("Z2", R["Z2"], flush=True)
R["Z3"] = report(*wfam(1.1, s2 / 1.1)); print("Z3", R["Z3"], flush=True)
p1, p2 = gpair(1.0), gpair(s2); FG4 = {k: (p1[k][0] + p2[k][0], p1[k][1] + p2[k][1]) for k in (1, -1)}
R["Z4"] = report(FG4, 2.0); print("Z4", R["Z4"], flush=True)
R["Z5"] = report(*wfam(2 ** -.5, 2.0, lambda r: 1 + math.cos(math.log(r / 2 ** .25)) ** 2)); print("Z5", R["Z5"], flush=True)
json.dump(R, open("RESULT_WENG2.json", "w"), indent=1)
