import sys, math, numpy as np, json
sys.argv = ["x", "3000", "0.2"]
exec(open("weng1b.py").read().split('R = {"NQ"')[0].replace('NCUT = 50.0','NCUT = 60.0'))
rot = np.exp(1j * PHI * .75); line = .75 + 1j * np.linspace(1, 80, 60000); R = {}
for a in (2 ** -.5, .74, .77, .69, .65, 1.0, 1.06):
    FG, M = family(a, 2 ** .5 / a, K=56); f = lambda s: Bfun(s, FG, M)
    on = 0
    for k in range(0, len(line), 3000):
        seg = line[max(k - 1, 0):k + 3000]; on += int(np.sum(np.diff(np.sign((f(seg) * rot).real)) != 0))
    tot = sum(winding(f, -1.5, 3.0, lo, lo + 10 if lo > 1 else 10, n=2500) for lo in (1, 10, 20, 30, 40, 50, 60, 70))
    R[f"{a:.4f}"] = {"total": round(tot, 2), "sur_droite": on, "hors": round(tot - on, 2)}; print(f"a={a:.4f}", R[f"{a:.4f}"], flush=True)
json.dump(R, open("RESULT_WENG5_check.json", "w"), indent=1)
