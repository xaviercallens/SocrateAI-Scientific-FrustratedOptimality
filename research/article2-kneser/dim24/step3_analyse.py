#!/usr/bin/env python3
"""Article 2, step 3: assembles the 24 x 24 matrix, runs the controls S1-S6 and the predictions D1-D3 of PREREG_STEP3.md.
Written with AI assistance. Usage: step3_analyse.py <step3_rows.json> <RESULT_HV.json> <out.json>"""
import cypari2, json, sys
from fractions import Fraction as Fr
pari = cypari2.Pari(); pari.allocatemem(10**9, silent=True)
rows = json.load(open(sys.argv[1])); HV = json.load(open(sys.argv[2]))
norm = lambda s: " ".join(sorted(s.split()))
info = {norm(r["name"]): r for r in HV["lattices"]}
names = sorted(info, key=lambda k: (info[k]["roots"], info[k]["order"]))          # Leech ("none") first
idx = {n: i for i, n in enumerate(names)}; O = [info[n]["order"] for n in names]; h = [Fr(info[n]["h"]) for n in names]
mu = [Fr(info[n]["mu"]) for n in names]
TOT = 2**23 + 2**11 - 1; fails = []
def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}", flush=True)
    if not ok: fails.append(name)
N = [[0] * 24 for _ in range(24)]
for nm, r in rows.items():
    for k, v in r["row"].items(): N[idx[norm(nm)]][idx[norm(k)]] = v
le = idx["none"]
check("S1 enumerated rows add up to 8390655", all(sum(N[i]) == TOT for i in range(24) if i != le), f"23 rows")
bad = [(names[i], names[j]) for i in range(24) for j in range(24) if i != le and j != le and N[i][j] * O[j] != N[j][i] * O[i]]
check("S2 mass symmetry on the 23 enumerated rows", not bad, f"{len(bad)} pairs fail" + (f": {bad[:3]}" if bad else ""))
frac = [Fr(N[j][le] * O[le], O[j]) for j in range(24)]
frac[le] = TOT - sum(f for j, f in enumerate(frac) if j != le)                      # diagonal entry: from the row sum
check("Leech row by symmetry is integral", all(f.denominator == 1 for f in frac))
for j in range(24): N[le][j] = int(frac[j])
print("   Leech row (by symmetry; its diagonal entry is fixed by the row sum, so S1 is NOT a test of that entry):", {names[j]: N[le][j] for j in range(24) if N[le][j]})
M = pari.matrix(24, 24, [x for r in N for x in r])
cp = pari("(M) -> factor(charpoly(M))")(M)
ev = sorted(int(pari("(f,i) -> -polcoeff(f[i,1],0)")(cp, i + 1)) for i in range(int(pari("(f) -> matsize(f)[1]")(cp))))
mult = [int(pari("(f,i) -> f[i,2] * poldegree(f[i,1])")(cp, i + 1)) for i in range(int(pari("(f) -> matsize(f)[1]")(cp)))]
CL = [8390655, 4192830, 2098332, 1049832, 533160, 519120, 268560, 244800, 145152, 126000, 99792, 91152, 89640, 69552, 51552, 45792,
      35640, 21600, 17280, 5040, -7920, -16128, -48528, -98280]
check("S3 eigenvalues equal Chenevier-Lannes Table V.1", ev == sorted(CL) and all(m == 1 for m in mult), f"{len(ev)} simple integer eigenvalues; ours sorted: {sorted(ev, reverse=True)}")
one_ok = all(sum(N[i]) == TOT for i in range(24))
v2 = [hh - Fr(2730, 691) for hh in h]
e2 = all(sum(N[i][j] * v2[j] for j in range(24)) == 4192830 * v2[i] for i in range(24))
check("S4 eigenvectors: constant for 8390655, h - 2730/691 for 4192830", one_ok and e2)
adj = [[j for j in range(24) if j != i and N[i][j] > 0] for i in range(24)]
def dist(src):
    d = {src: 0}; q = [src]
    while q:
        u = q.pop(0)
        for v in adj[u]:
            if v not in d: d[v] = d[u] + 1; q.append(v)
    return [d.get(i) for i in range(24)]
D = [dist(i) for i in range(24)]; diam = max(max(r) for r in D)
check("S5 graph: Leech adjacent to 24 A1 only; diameter 5", [names[j] for j in adj[le]] == [norm("A1 " * 24)] and diam == 5, f"neighbours of Leech: {[names[j] for j in adj[le]]}; diameter {diam}")
N2 = [r[:] for r in N]; N2[3], N2[7] = N2[7], N2[3]
cp2 = pari("(M) -> factor(charpoly(M))")(pari.matrix(24, 24, [x for r in N2 for x in r]))
ev2 = sorted(int(pari("(f,i) -> if(poldegree(f[i,1]) == 1, -polcoeff(f[i,1],0), 0)")(cp2, i + 1)) for i in range(int(pari("(f) -> matsize(f)[1]")(cp2))))
check("S6 negative control: two rows swapped changes the spectrum", ev2 != sorted(CL))
print("\nmatrix rows (number of 2-neighbours of the row lattice in each class), lattices ordered by number of roots:")
for i in range(24): print(f"  {names[i][:26]:<26} " + " ".join(str(x) for x in N[i]))
a3 = idx[norm("A3 " * 8)]; dA = D[a3]; dL = D[le]; F = [1 - m for m in mu]
print("\n lattice                     h    d(8 A3)  d(Leech)   F = 1 - mu")
for i in sorted(range(24), key=lambda i: h[i]): print(f"  {names[i][:26]:<26} {float(h[i]):4.0f}   {dA[i]}        {dL[i]}        {float(F[i]):.6f}")
viol1 = [(names[i][:14], names[j][:14]) for i in range(24) for j in range(24) if dA[i] < dA[j] and F[i] > F[j]]
rooted = [i for i in range(24) if i != le]
def ranks(x):
    s = sorted(range(len(x)), key=lambda k: x[k]); r = [0.0] * len(x); k = 0
    while k < len(s):
        m = k
        while m + 1 < len(s) and x[s[m + 1]] == x[s[k]]: m += 1
        for t in range(k, m + 1): r[s[t]] = (k + m) / 2 + 1
        k = m + 1
    return r
def pearson(a, b):
    n = len(a); ma = sum(a) / n; mb = sum(b) / n
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
rho = pearson(ranks([dL[i] for i in rooted]), ranks([float(h[i]) for i in rooted]))
DEPTH = [0, 2, 3, 9, 10, 8, 12, 7, 13, 14, 16, 6, 18, 22, 25, 5, 30, 46, 4]          # deepest first (PREREG_STEP3, D3)
dep = {hh: k for k, hh in enumerate(DEPTH)}                                          # smaller = deeper
viol3 = [(names[i][:14], names[j][:14]) for i in rooted for j in rooted if dL[i] < dL[j] and dep[int(h[i])] > dep[int(h[j])]]
verd = {"D1 (d to 8 A3 monotone in F)": "held" if not viol1 else f"refuted ({len(viol1)} violating pairs, e.g. {viol1[:2]})",
        "D2 (Spearman(d_Leech, h) >= 0.8)": f"{'held' if rho >= 0.8 else 'refuted'} (rho = {rho:.4f})",
        "D3 (depth monotone in d_Leech)": "held" if not viol3 else f"refuted ({len(viol3)} violating pairs, e.g. {viol3[:2]})"}
print()
for k, v in verd.items(): print(f"  {k}: {v}")
json.dump({"names": names, "matrix": N, "eigenvalues": sorted(ev, reverse=True), "d_8A3": dA, "d_Leech": dL, "verdicts": verd, "controls_failed": fails,
           "leech_row": "by mass symmetry, diagonal from the row sum"}, open(sys.argv[3], "w"), indent=1)
print("CONTROLS:", "ALL PASS" if not fails else f"FAILED {fails}"); sys.exit(1 if fails else 0)
