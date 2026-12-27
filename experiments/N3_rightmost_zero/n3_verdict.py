#!/usr/bin/env python3
"""N3-a : verdict à partir du fichier de certification et du balayage ; contrôles K2, K3, K6a. Assistance IA (Claude Code).
Usage : n3_verdict.py out/scan_full.txt"""
import sys, json
Z = {}; H = {}
for l in open(sys.argv[1]):
    x = l.split()
    if x and x[0] == "Z": Z.setdefault(int(x[1]), []).append((float(x[2]), float(x[3])))
    if x and x[0] == "H": H[int(x[1])] = dict(zip(x[2::2], x[3::2]))
C = {int(k): v for k, v in json.load(open(sys.argv[1] + ".cert.json")).items()}
def near(h, s, t): return any(abs(a - s) < 1e-5 and abs(b - t) < 1e-5 for a, b in Z.get(h, []))
k2 = [near(2, 12.366224, 14.008193), near(2, 12.048773, 49.441283), near(2, 12.192355, 95.014245)]
print("K2 (trois zéros de F21 pour h = 2 retrouvés) :", k2, "PASS" if all(k2) else "FAIL")
k3 = near(0, 12.3840149465, 23.3299595748); print("K3 (zéro de Leech 12,3840149465 + 23,3299595748 i) :", "PASS" if k3 else "FAIL")
k6a = all(H[h]["cells_not_plus1"] == "0" and H[h]["cells_nonzero"] == H[h]["zeros"] and H[h]["unrefined"] == "0" for h in H)
print("K6a (toutes les mailles de tour 0 ou +1 ; mailles +1 = zéros affinés) :", "PASS" if k6a else "FAIL")
print("K6b (sauts de phase >= pi/2, par h) :", {h: H[h]["steps_ge_pi_over_2"] for h in sorted(H)})
hs = [h for h in sorted(C) if h >= 2]; ok = all(C[h] and C[h][0]["certified"] for h in hs)
print(f"{'h':>3} {'zéros dans la fenêtre':>22} {'le plus à droite (certifié)':>36} {'bord gauche certifié':>22} {'sigma_dom':>10}")
for h in sorted(C):
    c = C[h][0]; print(f"{h:>3} {H[h]['zeros']:>22} {c['sigma']:>18.9f} + {c['t']:>13.9f} i {'oui' if c['certified'] else 'NON':>4} {c['left_edge']:>18.9f} {H[h]['sigma_dom']:>12}")
def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
if ok and len(hs) == 18:
    x = rank(hs); y = rank([C[h][0]["sigma"] for h in hs]); n = 18; mx = sum(x) / n; my = sum(y) / n
    rho = sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5
    print(f"N3-a : Spearman(h, Re du zéro certifié le plus à droite) sur 18 points = {rho:.4f} ; critère <= -0.8 : {'TENUE' if rho <= -0.8 else 'ÉCHEC'}")
    inv = [(hs[i], hs[j]) for i in range(n) for j in range(i + 1, n) if C[hs[i]][0]["sigma"] < C[hs[j]][0]["sigma"]]
    print("paires (h1 < h2) où le zéro de h1 est à gauche de celui de h2 :", inv)
else: print("N3-a : sans verdict (un h sans zéro certifié)")
