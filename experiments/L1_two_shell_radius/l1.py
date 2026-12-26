#!/usr/bin/env python3
"""L1 — applicabilite du lemme deux couches (lean/Harmonic/TwoShell.lean). Voir PREREG.md.
Ecrit avec l'assistance d'une IA. Usage : python3 -I l1.py > out/l1.txt ; code de sortie non nul si un controle echoue."""
import sys, math, cmath, random, json
from fractions import Fraction
N = 2000
# --- coefficients exacts
def r3_table(n):
    m = math.isqrt(n); t = [0]*(n+1)
    sq = [x*x for x in range(-m, m+1)]
    for a in sq:
        for b in sq:
            if a+b > n: continue
            for c in sq:
                if a+b+c <= n: t[a+b+c] += 1
    return t
def tau_table(n):
    # q * prod (1-q^k)^24 ; prod^3 = sum (-1)^k (2k+1) q^{k(k+1)/2} (Jacobi), puis puissance 8
    p = [0]*n; k = 0
    while k*(k+1)//2 < n:
        p[k*(k+1)//2] += (-1)**k*(2*k+1); k += 1
    def mul(u, v):
        w = [0]*n
        for i, x in enumerate(u):
            if x:
                for j in range(n-i):
                    if v[j]: w[i+j] += x*v[j]
        return w
    p2 = mul(p, p); p4 = mul(p2, p2); p8 = mul(p4, p4)
    return [0] + p8          # tau(m) = p8[m-1]
def sigma11_table(n):
    t = [0]*(n+1)
    for d in range(1, n+1):
        for m in range(d, n+1, d): t[m] += d**11
    return t
R3 = r3_table(N); TAU = tau_table(N); S11 = sigma11_table(N); K = Fraction(65520, 691)
HS = [2,3,4,5,6,7,8,9,10,12,13,14,16,18,22,25,30,46]
OBJ = [("sel gemme charge", 1.5, [0]+[(-1)**n*R3[n] for n in range(1, N+1)]),
       ("cubique simple", 1.5, R3),
       ("Leech", 12.0, [0]+[K*(S11[n]-TAU[n]) for n in range(1, N+1)])]
OBJ += [(f"Niemeier h={h}", 12.0, [0]+[K*S11[n]+(24*h-K)*TAU[n] for n in range(1, N+1)]) for h in HS]
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}")
    if not ok: fails.append(name)
# --- T5
check("T5 r3", R3[1:7] == [6,12,8,6,24,24])
check("T5 tau", TAU[1:6] == [1,-24,252,-1472,4830])
check("T5 Leech", [OBJ[2][2][n] for n in (1,2,3,4)] == [0,196560,16773120,398034000])
check("T5 Niemeier a(1)=24h", all(OBJ[3+i][2][1] == 24*h for i, h in enumerate(HS)))
# --- grandeurs
def logabs(x): return math.log(abs(x.numerator)) - math.log(x.denominator) if isinstance(x, Fraction) else math.log(abs(x))
def pair_stats(a, n1, n2, absc, nmax):
    w = math.log(n2/n1); s0 = (logabs(a[n2]) - logabs(a[n1]))/w
    if s0 <= absc: return dict(s0=s0, status="hors domaine")
    base = logabs(a[n1]) - s0*math.log(n1)
    best, bn = -1e300, None
    for n in range(1, nmax+1):
        if n in (n1, n2) or a[n] == 0: continue
        v = logabs(a[n]) - s0*math.log(n) - base
        if v > best: best, bn = v, n
    q = math.exp(best) if bn else 0.0
    d = dict(s0=s0, q=q, n_max=bn, w=w)
    if 8*q >= 1: d["status"] = "exclue (8q >= 1)"; return d
    # Q = min_r 2 rho(r) / borne
    Q, rb = 1e300, None
    for i in range(1, 200):
        r = i/200/w
        if s0 - r <= absc: break
        rho = sum(math.exp(logabs(a[n]) - (s0-r)*math.log(n)) for n in range(1, nmax+1) if n not in (n1, n2) and a[n] != 0)
        lb = math.exp(logabs(a[n1]) - math.log(n1)*(s0+r))*w*r*(1-w*r)
        if 2*rho/lb < Q: Q, rb = 2*rho/lb, r
    d.update(Q=Q, r_best=rb, status="SATISFAITE (queue n > nmax non majoree)" if Q < 1 else "non satisfaite (Q >= 1)")
    return d
# --- T1 / T2
syn = [0, 1, -4] + [Fraction(1, 1000)]*48
d1 = pair_stats(syn, 1, 2, -1e9, 50)
check("T1 temoin positif Q < 1", d1.get("Q", 9) < 1, f"sigma0={d1['s0']:.6f} q={d1['q']:.2e} Q={d1.get('Q', float('nan')):.4f} r={d1.get('r_best', 0):.4f}")
# plus petit r satisfaisant le critere
w = math.log(2); rmin = None
for i in range(1, 2000):
    r = i/2000/w
    rho = sum(1e-3*n**(-(2-r)) for n in range(3, 51))
    if 2*rho < w*r*(1-w*r): rmin = r; break
def f_syn(s): return 1 - 4*cmath.exp(-s*w) + 1e-3*sum(cmath.exp(-s*math.log(n)) for n in range(3, 51))
def df_syn(s): return 4*w*cmath.exp(-s*w) - 1e-3*sum(math.log(n)*cmath.exp(-s*math.log(n)) for n in range(3, 51))
okz = True; dist = []
for k in (1, 7, 50, 333, 1000):
    c = complex(2, 2*math.pi*k/w); z = c
    for _ in range(60): z = z - f_syn(z)/df_syn(z)
    dist.append(abs(z-c)); okz &= abs(f_syn(z)) < 1e-12 and abs(z-c) < rmin
check("T1 zeros pres de 5 points de battement", okz, f"r_min={rmin:.5f} distances=" + " ".join(f"{x:.2e}" for x in dist))
syn2 = [0, 1, -4] + [1]*48
d2 = pair_stats(syn2, 1, 2, -1e9, 50)
check("T2 temoin negatif 8q >= 1 (tel qu'ecrit au PREREG)", d2["status"].startswith("exclue"), f"q={d2['q']:.3f}")
check("T2' (addendum 1) meme serie non satisfaite", not d2["status"].startswith("SATISFAITE"), d2["status"] + (f" Q={d2['Q']:.2f}" if 'Q' in d2 else ""))
d3 = pair_stats([0, 1, -4] + [4]*48, 1, 2, -1e9, 50)
check("T2'' (addendum 1) a(n)=4 : 8q >= 1", d3["status"].startswith("exclue"), f"q={d3['q']:.3f}")
# --- T3 / T4
random.seed(20261227); worst = 1e300; viol_mut = 0
for _ in range(10000):
    a = complex(random.gauss(0, 1), random.gauss(0, 1)); b = complex(random.gauss(0, 1), random.gauss(0, 1))
    l1 = random.uniform(0, 3); ww = random.uniform(1e-3, 2); l2 = l1 + ww
    c = -cmath.log(-a/b)/ww
    assert abs(1 + (b/a)*cmath.exp(-ww*c)) < 1e-9
    r = random.uniform(1e-3, 1)/ww; z = c + r*cmath.exp(1j*random.uniform(0, 2*math.pi))
    lr = -l1*(z.real - c.real - r) + math.log(abs(1 + (b/a)*cmath.exp(-ww*z)))   # log of |P(z)| / (|a| e^{-l1 (Re c + r)})
    if ww*r < 1: worst = min(worst, lr - math.log(ww*r*(1-ww*r)))
    if lr < math.log(ww*r) - 1e-9: viol_mut += 1
check("T3 inegalite Lean, 10^4 tirages", worst >= -1e-12, f"marge logarithmique minimale {worst:.3e}")
check("T4 mutant (sans le facteur 1 - w r) viole", viol_mut > 0, f"{viol_mut} violations")
# --- objets
print("\nobjet | couches | n1 n2 | sigma0 | q | n du max | statut")
tot = dict(); rows = []
for name, absc, a in OBJ:
    shells = [n for n in range(1, N+1) if a[n] != 0][:6]
    for i in range(6):
        for j in range(i+1, 6):
            d = pair_stats(a, shells[i], shells[j], absc, N)
            st = d["status"].split(" (")[0]; tot[st] = tot.get(st, 0)+1
            rows.append(dict(obj=name, n1=shells[i], n2=shells[j], **d))
            print(f"{name} | {shells[i]} {shells[j]} | {d['s0']:.4f} | " + (f"{d['q']:.4f} | {d['n_max']} | " if 'q' in d else "- | - | ") + d["status"] + (f" Q={d['Q']:.3f}" if 'Q' in d else ""))
print("\nTOTAL", len(rows), "paires :", tot)
ind = [r for r in rows if 'q' in r]
if ind:
    qs = sorted(r['q'] for r in ind); m = min(ind, key=lambda r: r['q'])
    print(f"q sur les {len(ind)} paires du domaine : min {qs[0]:.4f} (objet {m['obj']}, couches {m['n1']} {m['n2']}), mediane {qs[len(qs)//2]:.4f}, max {qs[-1]:.4g}")
sat = [r for r in rows if r['status'].startswith('SATISFAITE')]
print("L1 :", "TENUE (aucune paire ne satisfait l'hypothese)" if not sat else f"MANQUEE ({len(sat)} paires satisfont l'hypothese)")
json.dump(rows, open("out/l1_rows.json", "w"), indent=1, default=str)
print("controles en echec :", fails)
sys.exit(1 if [f for f in fails if "tel qu'ecrit" not in f] else 0)
