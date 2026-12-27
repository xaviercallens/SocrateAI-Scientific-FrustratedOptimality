#!/usr/bin/env python3
"""L3 : certificat pour l'argument de Landau (PREREG.md). Arb (python-flint). Assistance IA.
Usage : landau.py CERT_N3.json CERT_B8.json N3_ARB.py   ; sortie non nulle si un controle echoue."""
import sys, json
from fractions import Fraction as Q
from flint import arb, acb, ctx, fmpz_poly
ctx.prec = 160
NL = 4000
c = [0]*NL; k = 0
while k*(k+1)//2 < NL: c[k*(k+1)//2] = (-1)**k*(2*k+1); k += 1
p = fmpz_poly(c)
for _ in range(3): p = fmpz_poly((p*p).coeffs()[:NL])
pc = p.coeffs(); TAU = [0] + [int(x) for x in pc] + [0]*(NL-len(pc))
assert TAU[1:6] == [1, -24, 252, -1472, 4830]
K = arb(65520)/691; KQ = Q(65520, 691)
HS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
NT = 600
def Lreal(s):
    """L(Delta, s), s boule reelle, s >= 10.9 : somme partielle + queue de Deligne 2 N^(7-s)/(s-7)"""
    tot = arb(0)
    for n in range(1, NT+1):
        if TAU[n]: tot += TAU[n]*arb(n)**(-s)
    lo_ = arb(s.lower()); tail = 2*arb(NT)**(7-lo_)/(lo_-7)
    return tot + arb(0, float(tail.upper())*1.0000001)
def Zreal(h, s): return K*s.zeta()*(s-11).zeta() + (24*h-K)*Lreal(s)
def ball(a, b): a, b = arb(a.numerator)/a.denominator, arb(b.numerator)/b.denominator; return a.union(b)
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}", flush=True)
    if not ok: fails.append(name)
# C4
s11 = [0]*(NL+1)
for d in range(1, NL+1):
    for m in range(d, NL+1, d): s11[m] += d**11
check("C4 a(n) > 0 pour n <= 4000, 18 valeurs de h", all(KQ*s11[n] + (24*h-KQ)*TAU[n] > 0 for h in HS for n in range(1, NL+1)))
# C5 (version 2, apres verification croisee) : la queue de Deligne est presente et domine un vrai reste
_s = arb("11.3"); _rem = sum((abs(TAU[n])*arb(n)**(-_s) for n in range(NT+1, NL+1)), arb(0)); _rad = Lreal(_s).rad()
check("C5 queue de Deligne de Lreal >= somme des |tau(n)| n^-s pour 600 < n <= 4000 (s = 11.3)", bool(arb(_rad) > _rem) and bool(_rem > 0), f"rayon {float(_rad):.3e}, reste {float(_rem.mid()):.3e}")
# C1
src = open(sys.argv[3], encoding="utf-8").read().split("def seg_arg(")[0]; ns = {}; sv = sys.argv; sys.argv = [sv[0], "none"]; exec(src, ns); sys.argv = sv
ok = True; det = []
for h, x in [(9, "11.3"), (4, "11.7"), (30, "11.95")]:
    s = arb(x); a = Zreal(h, s); sc = acb(s); b = (ns["K"]*ns["Ldelta"](sc)*(ns["G"](sc) - ns["w_of"](h))).real
    ok &= bool(a.overlaps(b)) and float(abs(a.mid()-b.mid())) < 1e-9*(1+abs(float(a.mid()))); det.append(f"h={h} s={x}: {float(a.mid()):.9f} / {float(b.mid()):.9f}")
check("C1 evaluateur reel contre n3_arb.py", ok, " ; ".join(det))
def real_zero(h):
    """zero reel dans ]11, 12[ par bissection certifiee (changement de signe certifie aux deux bouts), ou None"""
    a, b = Q(11), Q(12) - Q(1, 1000)
    fa = Zreal(h, arb(a.numerator)/a.denominator); fb = Zreal(h, arb(b.numerator)/b.denominator)
    if not (fa > 0 and fb < 0): return None, (fa, fb)
    for _ in range(60):
        m = (a+b)/2; fm = Zreal(h, arb(m.numerator)/m.denominator)
        if fm > 0: a = m
        elif fm < 0: b = m
        else: break
    return (a, b), None
def certify_negative(h, left, right=Q(12)-Q(1, 1000), w=Q(1, 500), maxdepth=6):
    nb = 0; und = []; worst = None
    def box(x1, x2, d):
        nonlocal nb, worst
        v = Zreal(h, ball(x1, x2))
        if v < 0:
            nb += 1; u = float(v.upper()); worst = u if worst is None or u > worst else worst; return
        if d == maxdepth: und.append((float(x1), float(x2))); return
        m = (x1+x2)/2; box(x1, m, d+1); box(m, x2, d+1)
    x = left
    while x < right:
        y = min(x+w, right); box(x, y, 0); x = y
    return nb, und, worst
C = {}
for f in sys.argv[1:3]:
    for hk, v in json.load(open(f)).items():
        for z in v:
            if z["certified"] and (int(hk) not in C or z["sigma"] > C[int(hk)]["sigma"]): C[int(hk)] = z
# C2
ref = {8: 11.352356682, 9: 11.445335562, 10: 11.514527294}; ok = True; det = []
RZ = {}
for h in HS:
    iv, info = real_zero(h); RZ[h] = iv
for h, v in ref.items():
    iv = RZ[h]; ok &= iv is not None and abs(float(iv[0]) - v) < 1e-8; det.append(f"h={h}: {float(iv[0]):.9f}" if iv else f"h={h}: aucun")
check("C2 zeros reels du verificateur retrouves", ok, " ; ".join(det))
# C3 mutant
nb, und, worst = certify_negative(9, Q("11.40") - Q(1, 1000))
check("C3 mutant (zero complexe fictif a gauche du zero reel, h = 9) : le certificat echoue", len(und) > 0, f"{len(und)} boites non decidees")
print("\n h | meilleur zero complexe certifie (source) | borne gauche | zero reel dans ]11,12[ | boites certifiees Z<0 sur [borne gauche, 12 - 1e-3] | non decidees | conclusion")
resA = {}; resB = {}
for h in HS:
    z = C[h]; left = Q(str(z["sigma"])) - Q(1, 1000); rz = RZ[h]
    rzs = f"{float(rz[0]):.9f}" if rz else "aucun (pas de changement de signe certifie entre 11 et 12 - 1e-3)"
    if rz is not None and rz[0] >= left:
        concl = "ne conclut pas : le zero reel est a droite du zero complexe"; nb, und = 0, []; resB[h] = True
    else:
        nb, und, worst = certify_negative(h, left); concl = "INFINITE de changements de signe" if not und else "non certifie"
        resA[h] = not und; resB[h] = False
    print(f"{h:>3} | {z['sigma']:.9f} + {z['t']:.6f} i | {float(left):.9f} | {rzs} | {nb} | {len(und)} | {concl}", flush=True)
a_ok = all(resA.get(h, False) for h in range(2, 10)); b_ok = all(resB[h] for h in HS if h >= 10)
print("\nL3-a (h = 2 a 9 : certificat complet) :", "TENUE" if a_ok else "MANQUEE")
print("L3-b (h >= 10 : l'argument ne conclut pas) :", "TENUE" if b_ok else "MANQUEE")
# C6 (version 2) : la couverture va bien jusqu'a 12 - 1e-3 (une couverture tronquee a 11.55 doit certifier moins de boites)
nb_full, _, _ = certify_negative(9, Q("11.506378269")); nb_cut, _, _ = certify_negative(9, Q("11.506378269"), right=Q(1155, 100))
check("C6 couverture complete : boites jusqu'a 11.999 > boites jusqu'a 11.55", nb_full == 247 and nb_cut < nb_full, f"{nb_full} contre {nb_cut}")
print("controles en echec :", fails); sys.exit(0 if (not fails and a_ok and b_ok) else 1)
