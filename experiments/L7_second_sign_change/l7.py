#!/usr/bin/env python3
"""L7 (PREREG.md, ADDENDUM_1.md) : assemblage. Recensement -> residus -> somme de type Skewes -> x2(T), avec les controles K-a a K-e.
Redige avec l'assistance d'une IA. Palier X. Usage : l7.py > out/l7.txt  (venv Arb ; appelle rust/target/release/census)"""
import sys, os, math, cmath, glob, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, "rust/target/release/census"); OUT = os.path.join(HERE, "out")
SR = 11.445335562; KK = 65520/691; LN10 = math.log(10)
fails = []
def check(name, ok, detail=""):
    print(f"{name} : {'PASS' if ok else 'FAIL'} {detail}", flush=True)
    if not ok: fails.append(name)
def resid(b, g, gp, L): return 1/(complex(b, g)*KK*L*gp)
# --- recensement bas (boules) ---
low = []; reals = []; head = open(f"{OUT}/low_zeros.txt").readline()
for l in open(f"{OUT}/low_zeros.txt"):
    v = l.split()
    if v[0] == "REAL": reals.append((float(v[1]), 1/(float(v[1])*KK*float(v[5])*float(v[3]))))   # colonnes : s, 0, Re G', Im G', Re L, Im L (une premiere version lisait la colonne 2 : division par zero, journal garde)
    if v[0] == "ZERO": low.append((float(v[1]), float(v[2]), resid(float(v[1]), float(v[2]), complex(float(v[3]), float(v[4])), complex(float(v[5]), float(v[6])))))
nlow = int(head.split("zeros trouves :")[1].split(";")[0]); wind = float(head.split("2 pi :")[1])
check("K-a (bas) zeros trouves = variation d'argument sur le bord", abs(wind - nlow) < 0.01, f"{nlow} zeros, variation {wind:.4f}")
rz = [r for r in reals if abs(r[0] - SR) < 1e-6]; assert len(rz) == 1; AR = rz[0][1]
print(f"zero reel {rz[0][0]:.9f} ; A_r = {AR:.9e} ; autres zeros reels dans [10.5, 11.99] : {[round(r[0], 6) for r in reals if abs(r[0]-SR) > 1e-6]}")
# --- recensement haut (Rust) ---
def read_census(path):
    zs = []; ends = []; rng = None
    for l in open(path):
        v = l.split()
        if l.startswith("# census"): rng = (float(l.split("t0=")[1].split()[0]), float(l.split("t1=")[1].split()[0]))
        elif v[0] == "ZERO": zs.append((float(v[1]), float(v[2]), complex(float(v[3]), float(v[4])), complex(float(v[5]), float(v[6]))))
        elif v[0] == "END": ends.append((float(v[1].split("=")[1]), float(v[2].split("=")[1])))
    return rng, zs, ends
def dedupe(zs):
    zs = sorted(zs, key=lambda z: (z[1], z[0])); out = []
    for z in zs:
        if any(abs(z[1]-q[1]) < 2e-3 and abs(z[0]-q[0]) < 2e-5 for q in out[-8:]): continue
        out.append(z)
    return out
files = [f"{OUT}/pilot_300_20000.txt"] + sorted(glob.glob(f"{OUT}/census_[0-9]*.txt"), key=lambda p: int(os.path.basename(p).split("_")[1]))
high = []; worst = 0.0; covered = []
print("\n fichier | droite : zeros trouves a droite / tours perdus")
for p in files:
    rng, zs, ends = read_census(p); zs = dedupe(zs); inr = [z for z in zs if rng[0] < z[1] <= rng[1]]; covered.append(rng); row = []
    for s, cum in ends:
        n = sum(1 for z in inr if z[0] > s); lost = -cum; row.append(f"{s:.4f} : {n} / {lost:.1f}")
        if lost > 50: worst = max(worst, abs(n-lost)/lost)
    print(f" {os.path.basename(p)} | " + " ; ".join(row)); high += inr
high = dedupe(high); covered.sort(); TMAX = covered[-1][1]
gaps = [(a[1], b[0]) for a, b in zip(covered, covered[1:]) if abs(a[1]-b[0]) > 1e-6]
check("K-a (haut) zeros trouves = tours perdus a 1 % pres sur chaque droite (droites a plus de 50 tours)", worst < 0.01, f"pire ecart relatif {worst:.4%}")
check("couverture en hauteur sans trou de 300 a T", not gaps and abs(covered[0][0]-300) < 1e-6, f"T = {TMAX:.0f}, trous {gaps}")
H = [(b, g, resid(b, g, gp, L)) for b, g, gp, L in high]
# recouvrement Rust / boules sur 300 < Im <= 600, Re >= 11.30
lo_ov = [z for z in low if 300 < z[1] <= 600 and z[0] >= 11.301]; hi_ov = [z for z in H if 300 < z[1] <= 600 and z[0] >= 11.301]
mism = [z for z in lo_ov if not any(abs(z[0]-q[0]) < 1e-4 and abs(z[1]-q[1]) < 1e-3 and abs(z[2]/q[2]-1) < 0.01 for q in hi_ov)]
check("K-b recouvrement Rust / boules sur 300 < Im <= 600 (Re >= 11.301) : memes zeros, memes residus a 1 %", len(lo_ov) == len(hi_ov) and not mism, f"boules {len(lo_ov)}, Rust {len(hi_ov)}, sans correspondant {len(mism)}")
# K-b : 30 zeros du Rust refaits en boules
src = open(os.path.join(HERE, "l7_low.py")).read().split("DS, DT =")[0]; ns = {}; sys_argv = sys.argv; sys.argv = ["x", str(TMAX + 10)]; exec(src, ns); sys.argv = sys_argv
random.seed(20261227); samp = random.sample(H, min(28, len(H))) + [max(H, key=lambda z: z[1]), max(H, key=lambda z: z[0])]
wr = 0.0; wc = 0.0; bad = 0
for b, g, c in samp:
    r = ns["newton"](complex(b, g))
    if r is None: bad += 1; continue
    s, d, L = r; c2 = resid(s.real, s.imag, d, L); wr = max(wr, abs(s - complex(b, g))); wc = max(wc, abs(c/c2 - 1))
check("K-b 30 zeros du Rust refaits en boules : ecart < 1e-4 sur rho, < 1 % sur le residu", bad == 0 and wr < 1e-4 and wc < 0.01, f"pire ecart rho {wr:.2e}, residu {wc:.2e}, Newton en echec {bad}")
# --- K-c, K-d : temoin exact ---
tab = [tuple(map(float, l.split())) for l in open(f"{OUT}/m9_smoothed.txt") if not l.startswith("#")]; EPS0 = 0.01
def S(y, zs, eps, pair=2.0, conj=False):
    tot = AR + sum(c*math.exp((b-SR)*y + (b-SR)**2*eps*eps/2) for b, c in reals if abs(b-SR) > 1e-6)
    for b, g, c in zs:
        r = complex(b-SR, -g if conj else g); tot += pair*(c*cmath.exp(r*y + r*r*eps*eps/2)).real
    return tot
lowc = [z for z in low if z[1]*EPS0 < 7]
def rms(fn): return math.sqrt(sum((F - fn(y))**2 for y, F, _ in tab)/len(tab))/abs(AR)
r_full = rms(lambda y: S(y, lowc, EPS0)); r_ar = rms(lambda y: AR); r_m1 = rms(lambda y: S(y, lowc, EPS0, pair=1.0)); r_m2 = rms(lambda y: S(y, lowc, EPS0, conj=True))
check("K-c temoin exact (M_9 jusqu'a 1e6, lisse, 40 points) : ecart quadratique / |A_r| < 0.02 et 3 fois plus petit qu'avec A_r seul", r_full < 0.02 and 3*r_full < r_ar, f"somme sur les zeros {r_full:.5f} ; A_r seul {r_ar:.5f} ; {len(lowc)} zeros utilises")
check("K-d mutant sans le facteur 2 : K-c echoue", not (r_m1 < 0.02 and 3*r_m1 < r_ar), f"{r_m1:.5f}")
check("K-d mutant phase conjuguee : K-c echoue", not (r_m2 < 0.02 and 3*r_m2 < r_ar), f"{r_m2:.5f}")
# --- somme principale ---
def zero_set(T, left):
    zs = [z for z in low if z[1] <= 300] + [z for z in H if z[1] <= T]
    return [z for z in zs if z[0] >= left]
def run_sum(T, left, tag):
    eps = 5.0/T; zs = zero_set(T, left)
    amp = [(b-SR, g, c*cmath.exp(complex(b-SR, g)**2*eps*eps/2)) for b, g, c in zs]
    def env(y, sel=None): return sum(2*abs(c)*math.exp(d*y) for d, g, c in (sel or amp))
    y = 14.0
    while y < 120 and env(y) < abs(AR): y += 0.5
    y_env = y - 0.5
    keep = []; drop = []
    for (b, g, c), a in zip(zs, amp):
        (keep if 2*abs(a[2])*math.exp(a[0]*(120 if a[0] > 0 else y_env)) >= 1e-4*abs(AR) else drop).append((b, g, c, a))
    path = f"{OUT}/sumzeros_{tag}.txt"
    with open(path, "w") as fh:
        for b, g, c, a in keep: fh.write(f"{b-SR:.12f} {g:.9f} {c.real:.15e} {c.imag:.15e}\n")
    dropped_env = sum(2*abs(a[2])*math.exp(a[0]*120) for b, g, c, a in drop)/abs(AR)
    # K-e : somme Rust contre somme Python directe
    ys = [y_env + 1.234567, y_env + 7.7, 60.0123, 75.5, 90.25]; zz = [tuple(map(float, l.split())) for l in open(path)]
    o = subprocess.run([B, "sum1", path, repr(AR), repr(eps)] + [repr(q) for q in ys], capture_output=True, text=True).stdout.split(); we = 0.0
    for q, v in zip(ys, o):
        ref = AR + sum(2*(complex(cr, ci)*cmath.exp(complex(d, g)*q + complex(d, g)**2*eps*eps/2)).real for d, g, cr, ci in zz); we = max(we, abs(float(v) - ref)/max(abs(ref), 1e-300))
    check(f"K-e [{tag}] somme Rust contre somme Python directe en 5 points (ecart relatif < 1e-9)", we < 1e-9, f"{we:.2e}")
    r = subprocess.run(["taskset", "-c", "4", B, "sum", path, repr(AR), repr(eps), repr(math.floor(y_env)), "120", repr(eps/5), "3000"], capture_output=True, text=True).stdout.strip().split("\n")
    open(f"{OUT}/sum_{tag}.txt", "w").write("\n".join(r) + "\n"); last = r[-1]
    x2 = float(last.split("log10x=")[1].split()[0]) if last.startswith("FIRST") else None
    print(f"[{tag}] T = {T:.0f}, eps = {eps:.1e}, bord gauche {left} : {len(zs)} zeros, {len(keep)} gardes (enveloppe des ecartes a y = 120 : {dropped_env:.2e} |A_r|), enveloppe = |A_r| vers y = {y_env:.1f} (log10 x = {y_env/LN10:.2f}) ; {last}")
    return x2
print()
res = {}
for T, tag in ((1e5, "T1e5"), (1e6, "T1e6")):
    if TMAX + 1 >= T: res[tag] = run_sum(T, 10.5, tag)
if "T1e5" in res: res["T1e5_left1142"] = run_sum(1e5, 11.42, "T1e5_left1142")
print("\nlog10 x2 :", res)
if res.get("T1e6") is not None:
    print("L7-a (log10 x2(1e6) entre 22 et 36) :", "TENUE" if 22 <= res["T1e6"] <= 36 else "MANQUEE", res["T1e6"])
    if res.get("T1e5") is not None: print("L7-b (|log10 x2(1e6) - log10 x2(1e5)| < 3) :", "TENUE" if abs(res["T1e6"] - res["T1e5"]) < 3 else "MANQUEE", abs(res["T1e6"] - res["T1e5"]))
print("controles en echec :", fails); sys.exit(1 if fails else 0)
