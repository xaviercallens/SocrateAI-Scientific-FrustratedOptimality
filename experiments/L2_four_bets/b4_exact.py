#!/usr/bin/env python3
"""B4, version exacte (ajoutee apres la verification croisee) : sigma0 <= 1 equivaut a |a(n2)| n1 <= |a(n1)| n2, test en
entiers. Sel gemme charge, 6 premieres couches. Assistance IA. Sortie non nulle si une paire a sigma0 > 1 sans etre
dans le domaine (sigma0 > 3/2)."""
import sys, itertools
r3 = {n: sum(1 for v in itertools.product(range(-3, 4), repeat=3) if sum(c*c for c in v) == n) for n in range(1, 7)}
assert [r3[n] for n in range(1, 7)] == [6, 12, 8, 6, 24, 24]
le1 = []; dom = []; bad = []
for n1, n2 in itertools.combinations(range(1, 7), 2):
    a1, a2 = r3[n1], r3[n2]
    if a2*n1 <= a1*n2: le1.append((n1, n2, "= 1 exactement" if a2*n1 == a1*n2 else "< 1"))
    elif (a2*a2)*(n1**3) > (a1*a1)*(n2**3): dom.append((n1, n2))          # sigma0 > 3/2  <=>  (a2/a1)^2 > (n2/n1)^3
    else: bad.append((n1, n2))
for p in le1: print("sigma0", p[2], ": couches", p[0], p[1])
print(len(le1), "paires avec sigma0 <= 1 ;", len(dom), "paires avec sigma0 > 3/2 :", dom, "; entre 1 et 3/2 :", bad)
ok = len(le1) == 11 and len(dom) == 4 and not bad
print("B4, test exact :", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
