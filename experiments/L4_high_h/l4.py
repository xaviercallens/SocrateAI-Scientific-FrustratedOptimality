#!/usr/bin/env python3
"""L4 (PREREG.md), etage 2 : certification en boules (python-flint Arb). Pour chaque hauteur h >= 10, a partir des
candidats du balayage Rust : Newton, nombre de tours certifie de Z_h sur un petit carre, puis boites Z_h < 0 de
(Re rho - rayon) a 12 - 1e-3. Redige avec l'assistance d'une IA.
Usage : l4.py BIN_HISCAN FICHIER_DE_BALAYAGE [...]    ; sortie non nulle si un controle echoue."""
import sys, re, subprocess
from fractions import Fraction as Q
from flint import arb, acb, ctx, fmpz_poly
ctx.prec = 140
NL = 4000; NT = 600
c = [0]*NL; k = 0
while k*(k+1)//2 < NL: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p*p).coeffs()[:NL])
pc = p.coeffs(); TAU = [0] + [int(x) for x in pc] + [0]*(NL-len(pc))
assert TAU[1:6] == [1, -24, 252, -1472, 4830]
K = arb(65520)/691
SREAL = {10: "11.514527294", 12: "11.610969403", 13: "11.645992054", 14: "11.675182561", 16: "11.721092469",
         18: "11.755580050", 22: "11.803982176", 25: "11.829306417", 30: "11.859531212", 46: "11.910309489"}
def Lc(s):
    """L(Delta, s), s boule complexe, Re s >= 10.9 : somme partielle + queue de Deligne 2 N^(7-sigma)/(sigma-7)"""
    tot = acb(0)
    for n in range(1, NT+1):
        if TAU[n]: tot += TAU[n]*acb(n)**(-s)
    lo_ = arb(s.real.lower()); assert lo_ > 7
    tail = 2*arb(NT)**(7-lo_)/(lo_-7); tu = arb(0, float(tail.upper())*1.0000001)
    return tot + acb(tu, tu)
def Z(h, s): return K*s.zeta()*(s-11).zeta() + (24*h-K)*Lc(s)
def Gc(h, s): return s.zeta()*(s-11).zeta()/Lc(s)
def Zreal(h, s): return Z(h, acb(s)).real
def newton(h, s0):
    s = acb(s0); d = acb("1e-12")
    for _ in range(60):
        f = Z(h, s); fp = (Z(h, s+d) - Z(h, s-d))/(2*d); ds = f/fp
        s = acb(arb(s.real.mid() - ds.real.mid()), arb(s.imag.mid() - ds.imag.mid()))
        if abs(complex(ds)) < 1e-25: return s
        if not (10.9 < float(s.real.mid()) < 13): return None
    return None
def pt(q): return acb(arb(q[0].numerator)/q[0].denominator, arb(q[1].numerator)/q[1].denominator)
def seg_turn(h, a, b, depth=0):
    """variation certifiee de l'argument de Z_h de a a b (points rationnels) ; None si non certifiee"""
    pa, pb = pt(a), pt(b); S = acb(pa.real.union(pb.real), pa.imag.union(pb.imag))
    fa = Z(h, pa); q = Z(h, S)/fa
    if q.real > 0:
        q2 = Z(h, pb)/fa
        if q2.real > 0: return (q2.imag/q2.real).atan()
    if depth >= 12: return None
    m = ((a[0]+b[0])/2, (a[1]+b[1])/2); x = seg_turn(h, a, m, depth+1)
    if x is None: return None
    y = seg_turn(h, m, b, depth+1)
    return None if y is None else x + y
def winding(h, cx, cy, r):
    """nombre de tours de Z_h sur le bord du carre de centre (cx, cy), demi-cote r (rationnels) ; boule arb ou None"""
    P = [(cx-r, cy-r), (cx+r, cy-r), (cx+r, cy+r), (cx-r, cy+r)]; tot = arb(0)
    for i in range(4):
        for j in range(4):
            a = (P[i][0] + (P[(i+1) % 4][0]-P[i][0])*Q(j, 4), P[i][1] + (P[(i+1) % 4][1]-P[i][1])*Q(j, 4))
            b = (P[i][0] + (P[(i+1) % 4][0]-P[i][0])*Q(j+1, 4), P[i][1] + (P[(i+1) % 4][1]-P[i][1])*Q(j+1, 4))
            x = seg_turn(h, a, b)
            if x is None: return None
            tot += x
    return tot/(2*arb.pi())
def is_int(w, n): return w is not None and float(w.rad()) < 0.01 and abs(float(w.mid()) - n) < 0.01
def ball(a, b): return (arb(a.numerator)/a.denominator).union(arb(b.numerator)/b.denominator)
def certify_negative(h, left, right=Q(12)-Q(1, 1000), w=Q(1, 500), maxdepth=6):
    nb = 0; und = []
    def box(x1, x2, d):
        nonlocal nb
        v = Zreal(h, ball(x1, x2))
        if v < 0: nb += 1; return
        if d == maxdepth: und.append((float(x1), float(x2))); return
        m = (x1+x2)/2; box(x1, m, d+1); box(m, x2, d+1)
    x = left
    while x < right:
        y = min(x+w, right); box(x, y, 0); x = y
    return nb, und
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}", flush=True)
    if not ok: fails.append(name)
BIN = sys.argv[1]
# K1 : evaluateur Rust contre Arb
worst = 0; det = []
for h, sg, t in ((10, "11.52", "2000.3"), (14, "11.68", "10000.7"), (46, "11.912", "100000.3"), (12, "11.613", "500000.1"), (10, "11.516", "999999.3"), (10, "11.493889228", "1379.405028")):
    r = subprocess.run([BIN, "eval", str(h), sg, t], capture_output=True, text=True).stdout.split(); g = Gc(h, acb(arb(sg), arb(t)))
    e = abs(complex(float(r[0]), float(r[1])) - complex(g)); worst = max(worst, e); det.append(f"t={t}: {e:.2e}")
check("K1 evaluateur Rust contre Arb (seuil 0,1)", worst < 0.1, " ; ".join(det))
# K4 : zero connu de h = 10, et carre decale
z0 = newton(10, acb(arb("11.4939"), arb("1379.405"))); cx = Q(str(round(float(z0.real.mid()), 9))); cy = Q(str(round(float(z0.imag.mid()), 6)))
w1 = winding(10, cx, cy, Q(1, 10**5)); w0 = winding(10, cx + Q(1, 100), cy, Q(1, 10**5))
check("K4 zero connu de h = 10 : un tour ; carre decale de 0,01 : zero tour", is_int(w1, 1) and is_int(w0, 0), f"{float(cx)} + {float(cy)} i ; tours {w1} et {w0}")
nb, und = certify_negative(10, Q("11.40"))
check("K5 mutant (zero complexe fictif a gauche du zero reel, h = 10) : le certificat reel echoue", len(und) > 0, f"{len(und)} boites non decidees")
# candidats
cand = {h: [] for h in SREAL}; last = {}
for f in sys.argv[2:]:
    last = {}
    for line in open(f):
        m = re.match(r"EVENT h=(\d+) t=([\d.]+) turns=(-?\d+)", line)
        if m:
            h, t, n = int(m.group(1)), m.group(2), int(m.group(3))
            if n < last.get(h, 0): cand[h].append(t)
            last[h] = n
print("\n h | candidats du balayage | zero certifie (Re, Im) | Re - zero reel | boites Z<0 certifiees | non decidees | conclusion")
res = {}
for h in SREAL:
    sr = Q(SREAL[h]); found = None; tried = 0
    for t in cand[h][:40]:
        tried += 1
        for off in ("0.004", "0.02", "0.06", "0.15"):
            z = newton(h, acb(arb(SREAL[h]) + arb(off), arb(t)))
            if z is None or abs(float(z.imag.mid()) - float(t)) > 1.5 or float(z.real.mid()) < float(sr) + 2e-4: continue
            cx = Q(str(round(float(z.real.mid()), 9))); cy = Q(str(round(float(z.imag.mid()), 6))); r = Q(1, 10**5)
            w = winding(h, cx, cy, r)
            if is_int(w, 1) and cx - r > sr + Q(1, 10**4): found = (cx, cy, r); break
        if found: break
    if not found:
        print(f"{h:>3} | {len(cand[h])} (essayes : {tried}) | aucun | - | - | - | pas de zero certifie a droite du zero reel dans la fenetre"); res[h] = False; continue
    cx, cy, r = found; nb, und = certify_negative(h, cx - r)
    res[h] = not und
    print(f"{h:>3} | {len(cand[h])} (essayes : {tried}) | {float(cx):.9f} + {float(cy):.6f} i (rayon 1e-5) | {float(cx - sr):+.6f} | {nb} | {len(und)} | {'INFINITE de changements de signe' if not und else 'certificat reel incomplet'}", flush=True)
a_ok = all(res[h] for h in (10, 12, 13, 14, 16, 18)); b_ok = not res[46]
print("\nL4-a (h = 10, 12, 13, 14, 16, 18 : zero certifie a droite et certificat reel) :", "TENUE" if a_ok else "MANQUEE", [h for h in (10, 12, 13, 14, 16, 18) if res[h]])
print("L4-b (h = 46 : rien trouve) :", "TENUE" if b_ok else "MANQUEE")
print("h = 22, 25, 30 (sans prediction) :", {h: res[h] for h in (22, 25, 30)})
print("controles en echec :", fails); sys.exit(1 if fails else 0)
