#!/usr/bin/env python3
"""L6 : verdicts a partir de out/main.json (et out/k3.json, out/k1.txt s'ils existent). Python pur. Redige avec l'assistance d'une IA.
Usage : l6_post.py [REPERTOIRE_DU_BALAYAGE_DE_NUIT] > out/l6.txt"""
import sys, json, math, glob, os
HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(f"{HERE}/out/main.json"))
SIG = R["sigma"]; PL = R["P"]; FLOOR = 1e-11
S0 = {10: 11.516527294, 12: 11.612969403, 13: 11.647992054, 14: 11.677182561, 16: 11.723092469, 18: 11.757580050, 22: 11.805982176, 25: 11.831306417, 30: 11.861531212, 46: 11.912309489}
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}"); 
    if not ok: fails.append(name)
def series(key, h, P, sig=None, R_=None):
    R_ = R_ or R; ip = R_["P"].index(P); return [(s, R_[key][i][ip][str(h)]) for i, s in enumerate(R_["sigma"]) if sig is None or s in sig]
def integ(pts, a, b):
    """integrale de a a b, interpolation log-lineaire entre les noeuds ; valeurs sous le plancher numerique comptees pour 0 (signalees)."""
    tot = 0.0; under = 0; n = 400
    xs = [a + (b-a)*(k+0.5)/n for k in range(n)]
    for x in xs:
        j = max(i for i, (s, _) in enumerate(pts) if s <= x + 1e-12); j = min(j, len(pts)-2)
        (s1, d1), (s2, d2) = pts[j], pts[j+1]
        if d1 <= FLOOR or d2 <= FLOOR: under += 1; continue
        tot += math.exp(math.log(d1) + (math.log(d2)-math.log(d1))*(x-s1)/(s2-s1))*(b-a)/n
    return tot, under/n
def c(h, P, upper=11.99, key="D", sig=None, R_=None): return integ(series(key, h, P, sig, R_), S0[h], upper)
print(f"Grille : |xi| <= {R['XI']}, pas {R['dxi']}, {len(SIG)} abscisses de {SIG[0]} a {SIG[-1]} ; coupures P : {PL}")
check("K2 normalisation (probabilite du grand rectangle = 1 a 1e-6) et bord de grille negligeable", all(abs(b-1) < 1e-6 for b in R["big"]) and max(R["border"]) < 1e-9, f"max |1 - p| = {max(abs(b-1) for b in R['big']):.1e}, bord {max(R['border']):.1e}")
WIN = [(2e3, 2e4, 6325), (2e4, 4e5, 89443), (4e5, 1e6, 632456)]; OBS = {10: [110, 7125, 14918], 12: [0, 8, 35], 13: [0, 0, 1]}
print("\n h | fenetre | P | densite c (zeros par unite de hauteur) | attendu | observe (candidats du balayage L4) | rapport")
exp_ = {}
for h in (10, 12, 13):
    for (t1, t2, P), ob in zip(WIN, OBS[h]):
        cc, und = c(h, P); e = cc*(t2-t1); exp_[(h, P)] = e
        print(f" {h} | ]{t1:.0e}, {t2:.0e}] | {P} | {cc:.4e} | {e:.2f} | {ob} | {e/ob if ob else float('nan'):.3f}" + (f" (part sous le plancher {und:.0%})" if und else ""))
ok10 = all(0.5 <= exp_[(10, P)]/ob <= 2 for (_, _, P), ob in zip(WIN, OBS[10])); t12 = sum(exp_[(12, P)] for _, _, P in WIN)
print(f"\nL6-a : h = 10, trois comptes a un facteur 2 pres : {'oui' if ok10 else 'non'} ; h = 12, total attendu {t12:.2f} pour 43 observes, a un facteur 3 pres : {'oui' if 43/3 <= t12 <= 43*3 else 'non'}")
print("L6-a :", "TENUE" if ok10 and 43/3 <= t12 <= 43*3 else "MANQUEE")
print("\nConstat (sans effet sur le verdict) : attendu par fenetre selon la coupure P")
for h in (10, 12, 13):
    for (t1, t2, _), ob in zip(WIN, OBS[h]):
        print(f" h = {h} ]{t1:.0e}, {t2:.0e}] observe {ob} : " + " ; ".join(f"P={P:.0e}: {c(h, P)[0]*(t2-t1):.3g}" for P in PL))
print("\nConstat : part des zeros a droite de 11.99 (integrale jusqu'a 12.40), h = 10 :", " ; ".join(f"P={P:.0e}: +{(c(10, P, 12.40)[0]/c(10, P)[0]-1):.2%}" for P in (6325, 89443, 632456)))
# L6-b
def pois_int(lam):
    if lam > 500: s = math.sqrt(lam); return (int(lam-1.96*s), int(lam+1.96*s)+1)
    p = math.exp(-lam); cdf = p; k = 0; lo = None; hi = None
    while True:
        if lo is None and cdf >= 0.025: lo = k
        if cdf >= 0.975: hi = k; break
        k += 1; p *= lam/k; cdf += p
    return lo, hi
print("\nL6-b : fenetre ]1e6, 1e7], P = 3162278\n h | densite c | attendu sur 9e6 | intervalle de Poisson a 95 % | hauteur typique du premier zero (1/c) | part sous le plancher")
P4 = 3162278; pred = {}
for h in (14, 16, 18, 22, 25, 30, 46):
    cc, und = c(h, P4); lam = cc*9e6; pred[h] = (cc, lam); lo, hi = pois_int(lam)
    print(f" {h} | {cc:.3e} | {lam:.3g} | [{lo}, {hi}] | {1/cc if cc > 0 else float('inf'):.2e} | {und:.0%}")
if len(sys.argv) > 1:
    fs = sorted(glob.glob(os.path.join(sys.argv[1], "night_*_*.txt"))); ev = {}; cover = 0.0; ev_late = {}
    for f in fs:
        a, b = [int(x) for x in os.path.basename(f)[:-4].split("_")[1:3]]; cover += b-a
        for l in open(f):
            if l.startswith("EVENT"):
                h = int(l.split("h=")[1].split()[0]); ev[h] = ev.get(h, 0) + 1
                if a >= 4500000: ev_late[h] = ev_late.get(h, 0) + 1
    print(f"\nBalayage de nuit lu : {len(fs)} tranches, {cover:.3g} de hauteur couverte ; evenements par h : {ev} ; dont au-dela de 4.5e6 : {ev_late}")
    if len(fs) == 18:
        cc, lam = pred[14]; lo, hi = pois_int(lam); o = ev.get(14, 0); lam2 = cc*5.5e6; lo2, hi2 = pois_int(lam2); o2 = ev_late.get(14, 0)
        print(f"L6-b (h = 14, fenetre entiere) : observe {o}, attendu {lam:.3g}, intervalle [{lo}, {hi}] :", "TENUE" if lo <= o <= hi else "MANQUEE")
        print(f"L6-b (h = 14, partie non lue avant le gel, ]4.5e6, 1e7]) : observe {o2}, attendu {lam2:.3g}, intervalle [{lo2}, {hi2}] :", "TENUE" if lo2 <= o2 <= hi2 else "MANQUEE")
# K4, K3, K1
m = [integ(series("mut", 10, P), S0[10], 11.99)[0]*(t2-t1)/ob for (t1, t2, P), ob in zip(WIN, OBS[10])]
check("K4 mutant sans |Lambda'|^2 : sort de la fenetre facteur 2 pour h = 10", not all(0.5 <= x <= 2 for x in m), f"rapports {[round(x, 4) for x in m]}")
if os.path.exists(f"{HERE}/out/k3.json"):
    R3 = json.load(open(f"{HERE}/out/k3.json")); s3 = R3["sigma"]
    if len(s3) == 13:
        w = 0.0
        for P in R3["P"]:
            a = integ(series("D", 10, P, s3), s3[0], s3[-1])[0]; b = integ(series("D", 10, P, None, R3), s3[0], s3[-1])[0]; w = max(w, abs(a/b-1))
        check("K3 stabilite (pas de Fourier divise par 2, quadrature doublee, memes abscisses) : ecart relatif < 1 % sur c(10)", w < 0.01, f"{w:.2e}")
    else: print("K3 : calcul incomplet", len(s3), "abscisses sur 13")
else: print("K3 : pas encore calcule")
a = c(10, 89443)[0]; b = integ(series("D", 10, 89443, [s for i, s in enumerate(SIG) if i % 2 == 0]), S0[10], 11.99)[0]
print(f"Constat : pas en abscisse 0.01 contre 0.02 sur c(10, P = 89443) : ecart relatif {abs(a/b-1):.2e}")
if os.path.exists(f"{HERE}/out/k1.txt"): print(open(f"{HERE}/out/k1.txt").read().strip())
else: print("K1 : pas encore calcule")
print("controles en echec :", fails)
