#!/usr/bin/env python3
"""Z0-d, rejeu : re-certification indépendante des candidats de RESULT_Z0d.json par le principe de l'argument,
avec le critère des certificats du dépôt (F8_decisive/A1_hecke/certify_zeros.py) : chaque segment du bord est couvert
par une boule ; si l'enveloppe Arb (un rectangle) de Z sur la boule exclut 0, l'argument y varie de moins de pi, et
l'argument principal de Z(b)/Z(a), aux extrémités évaluées exactement, est la variation vraie. Subdivision adaptative
(un segment dont l'enveloppe contient 0 est coupé en deux, profondeur <= 14). Code écrit sans reprendre z0d.py ;
caractères reconstruits à partir du symbole de Kronecker calculé ici. Rédigé avec l'assistance d'une IA (Claude).
Usage : z0d_recert.py RESULT_Z0d.json [demi-côté]   ; sortie 0 si tous les candidats sont certifiés, 1 sinon."""
import sys, json, math
from flint import arb, acb, ctx, dirichlet_char, fmpq
ctx.prec = 128
def kron(D, n):                      # symbole de Kronecker (D/n), D discriminant fondamental, n >= 1
    if math.gcd(abs(D), n) > 1: return 0
    r = 1
    while n % 2 == 0: n //= 2; r *= (1 if D % 8 in (1, 7) else -1)
    a = D % n; m = n; t = 1          # Jacobi (a/m), m impair
    while a:
        while a % 2 == 0:
            a //= 2
            if m % 8 in (3, 5): t = -t
        a, m = m, a
        if a % 4 == 3 and m % 4 == 3: t = -t
        a %= m
    return r * (t if m == 1 else 0)
def char(q, D):
    for k in range(1, q):
        if math.gcd(k, q) == 1:
            ch = dirichlet_char(q, k)
            if all(abs(complex(ch(n)) - kron(D, n)) < 1e-12 for n in range(1, 3 * q)): return ch
    raise SystemExit("character not found")
c20, c4, c5 = char(20, -20), char(4, -4), char(5, 5)
def Z(s): return s.zeta() * c20.l(s) + c4.l(s) * c5.l(s)
def ZK(s): return 2 * s.zeta() * c20.l(s)       # somme des deux classes (produit eulérien) : sert aux témoins
def seg(Z, a, b, depth=0):              # a, b : (fmpq, fmpq) ; retourne (variation d'argument en arb, nb de feuilles) ou None
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; rad = (abs(b[0] - a[0]) + abs(b[1] - a[1])) / 2
    box = acb(arb(mx).union(arb(a[0])).union(arb(b[0])), arb(my).union(arb(a[1])).union(arb(b[1])))
    w = Z(box)
    if w.is_finite() and not w.contains(acb(0)):
        q = Z(acb(arb(b[0]), arb(b[1]))) / Z(acb(arb(a[0]), arb(a[1])))
        return q.arg(), 1
    if depth >= 14: return None
    m = (mx, my); l = seg(Z, a, m, depth + 1)
    if l is None: return None
    r = seg(Z, m, b, depth + 1)
    return None if r is None else (l[0] + r[0], l[1] + r[1])
def winding(Z, cx, cy, h, nseg=40):
    c = [(cx - h, cy - h), (cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h)]; tot = arb(0); leaves = 0
    for k in range(4):
        (x0, y0), (x1, y1) = c[k], c[(k + 1) % 4]
        for i in range(nseg):
            a = (x0 + (x1 - x0) * fmpq(i, nseg), y0 + (y1 - y0) * fmpq(i, nseg)); b = (x0 + (x1 - x0) * fmpq(i + 1, nseg), y0 + (y1 - y0) * fmpq(i + 1, nseg))
            r = seg(Z, a, b)
            if r is None: return None, leaves
            tot += r[0]; leaves += r[1]
    w = tot / (2 * arb.pi()); n = round(float(w.mid()))
    return (n if (w.contains(n) and float(w.rad()) < 1e-6) else None), leaves
def Q(x): return fmpq(int(round(x * 10**9)), 10**9)
h = fmpq(sys.argv[2]) if len(sys.argv) > 2 else fmpq(5, 1000); bad = 0
w, _ = winding(ZK, fmpq(1, 2), Q(14.134725141734693), h); w0, _ = winding(ZK, fmpq(52, 100), Q(14.134725141734693), h); w1, _ = winding(Z, fmpq(1, 2), Q(14.134725141734693), h)
ok = (w == 1 and w0 == 0 and w1 == 0); bad += not ok
print(f"témoins : 2 zeta L autour du premier zéro de zêta : {w} (attendu 1) ; carré décalé : {w0} (attendu 0) ; Z_Q1 au même endroit : {w1} (attendu 0) -> {'PASS' if ok else 'FAIL'}", flush=True)
d = json.load(open(sys.argv[1])); cands = d["candidats_hors_droite"]
for j, (x, y) in enumerate(cands):
    cx, cy = Q(x), Q(y); assert abs(float(cx) - 0.5) - float(h) > 0.02
    w, lv = winding(Z, cx, cy, h); w0, _ = winding(Z, cx + fmpq(2, 100), cy, h)
    good = (w == 1 and w0 == 0); bad += not good
    print(f"{j + 1:2d}  {x:.9f} + {y:.9f} i : enroulement {w}, carré décalé de 0,02 : {w0}, feuilles {lv} -> {'CERTIFIÉ' if good else 'NON CERTIFIÉ'}", flush=True)
print(f"{len(cands) - bad} certifiés sur {len(cands)} (demi-côté {h})"); sys.exit(1 if bad else 0)
