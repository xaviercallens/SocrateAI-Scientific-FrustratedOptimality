#!/usr/bin/env python3
"""N3-b : changements de signe stricts de M_L(x) (définition de F22) pour les 18 valeurs de h, sommes exactes en entiers.
Rédigé avec l'assistance d'une IA (Claude Code). Usage : n3b.py X  (X = 100000 pour le verdict, 200000 pour le contrôle F22)."""
import sys, json, time
from flint import fmpz_poly
X = int(sys.argv[1]); T0 = time.time()
HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
# tau : q * (eta^3)^8, eta^3 = sum (-1)^k (2k+1) q^(k(k+1)/2)
c = [0] * X; k = 0
while k * (k + 1) // 2 < X: c[k * (k + 1) // 2] = (-1) ** k * (2 * k + 1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p * p).coeffs()[:X])
pc = p.coeffs(); pc += [0] * (X - len(pc)); tau = [0] + [int(x) for x in pc[:X]]
assert tau[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]
s11 = [0] * (X + 1)
for d in range(1, X + 1):
    d11 = d ** 11
    for m in range(d, X + 1, d): s11[m] += d11
spf = list(range(X + 1))
for i in range(2, int(X ** 0.5) + 1):
    if spf[i] == i:
        for j in range(i * i, X + 1, i):
            if spf[j] == j: spf[j] = i
Om = [0] * (X + 1)
for n in range(2, X + 1): Om[n] = Om[n // spf[n]] + 1
mo = max(Om)
def run(h, mutant=False):
    a = [0] * (X + 1)
    for n in range(1, X + 1):
        num = 65520 * s11[n] + (24 * h * 691 - 65520) * tau[n]
        assert num % 691 == 0; a[n] = num // 691
    a1 = a[1]; assert a1 == 24 * h
    pows = [a1 ** k for k in range(mo + 1)]
    A = [0] * (X + 1)
    for d in range(2, X + 1): A[d] = a[d] * pows[Om[d] - 1]
    M = [0] * (X + 1); M[1] = 1                     # M[n] = a1^Om[n] * m(n) * a1  (m(1) = 1/a1), exact
    for k in range(1, X // 2 + 1):
        Mk = M[k]
        if Mk == 0: continue
        kd = k
        for d in range(2, X // k + 1):
            kd += k; M[kd] -= A[d] * Mk
    # exact check of the Dirichlet inverse at a few n : sum_{d|n} a(d) m(n/d) = [n = 1], scaled by a1^(Om[n]+1)
    for n in (2, 6, 12, 360, 720, 9973):
        if n <= X:
            tot = sum((a[d] * pows[Om[d] - 1] if d > 1 else 1) * M[n // d] for d in range(1, n + 1) if n % d == 0)
            assert tot == 0, (h, n)
    run_sum = 0; prev = 0; changes = 0; first = None; last = None
    for n in range(1, X + 1):
        if M[n] != 0:
            run_sum += M[n] * pows[mo - Om[n]]
            sg = (run_sum > 0) - (run_sum < 0)
            if mutant: sg = (M[n] > 0) - (M[n] < 0)      # mutant : signe du terme au lieu de la somme
            if sg != 0:
                if prev != 0 and sg != prev:
                    changes += 1; last = n
                    if first is None: first = n
                prev = sg
    return {"h": h, "a1": a1, "sign_changes": changes, "first_change_n": first, "last_change_n": last, "final_sign": prev}
res = {"X": X, "rows": []}
for h in HS:
    r = run(h); res["rows"].append(r)
    print(f"h = {h:2d}  a(1) = {r['a1']:5d}  changements de signe = {r['sign_changes']:6d}  premier n = {r['first_change_n']}  dernier n = {r['last_change_n']}  ({time.time() - T0:.0f} s)", flush=True)
mu = run(7, True); res["mutant_h7_sign_of_term"] = mu["sign_changes"]
print("mutant (signe du terme, h = 7) :", mu["sign_changes"])
json.dump(res, open(f"out/n3b_X{X}.json", "w"), indent=1)
d = {r["h"]: r["sign_changes"] for r in res["rows"]}
if X == 200000:
    ok = (d[2], d[3], d[4], d[46]) == (130, 386, 1831, 1)
    print("contrôle F22 (130, 386, 1831, 1) :", "PASS" if ok else "FAIL", (d[2], d[3], d[4], d[46])); sys.exit(0 if ok else 1)
print(f"N3-b : h = 7 : {d[7]} ; h = 8 : {d[8]} ; rapport = {d[7] / d[8] if d[8] else float('inf'):.3f} ; critère : rapport >= 5 et h = 8 <= 50")
