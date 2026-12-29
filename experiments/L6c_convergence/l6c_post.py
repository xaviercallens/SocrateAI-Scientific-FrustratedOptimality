"""L6c : totaux, controles K-a a K-d et verdicts des cinq paris figes (PREREG.md). Redige avec l'assistance d'une IA.
Palier X (flottant). Usage : python3 -I l6c_post.py > out/l6c.txt"""
import glob, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
EXP = {10: 677477.0, 12: 4718.8, 13: 301.5, 14: 14.02}
def ends(path):
    d = {}
    for l in open(path):
        m = re.match(r"END h=(\d+) .*cumulative_turns=(-?[\d.]+)", l)
        if m: d[int(m.group(1))] = float(m.group(2))
    return d
def events(path, h):
    return [l.strip() for l in open(path) if l.startswith(f"EVENT h={h} ")]
files = sorted(glob.glob(os.path.join(OUT, "w5_*_*.txt")), key=lambda p: int(os.path.basename(p).split("_")[1]))
ok_all = True
def check(name, ok, detail):
    global ok_all; ok_all &= ok; print(f"{'PASS' if ok else 'FAIL'} {name} : {detail}")
print("# L6c : W5 = ]1e7 ; 3e7], pas 0,04 ; tours perdus de G - w_h le long de sigma_h (flottant, palier X)")
tot = {}; mx = {}
for p in files:
    e = ends(p); print(os.path.basename(p), " ".join(f"h={h}:{v:.4f}" for h, v in sorted(e.items())))
    for h, v in e.items(): tot[h] = tot.get(h, 0.0) + v; mx[h] = max(mx.get(h, 0.0), abs(v - round(v)))
rnd = {h: -round(v) for h, v in tot.items()}
for h in sorted(tot): print(f"TOTAL h={h} slices={len(files)} sum={tot[h]:.4f} lost_turns_rounded={rnd[h]} max_frac={mx[h]:.4f}")
# controles
bounds = [(int(os.path.basename(p).split("_")[1]), int(os.path.basename(p).split("_")[2].split(".")[0])) for p in files]
contig = bounds[0][0] == 10**7 and bounds[-1][1] == 3*10**7 and all(bounds[i][1] == bounds[i+1][0] for i in range(len(bounds)-1))
check("K-d 40 tranches contigues de 1e7 a 3e7, chacune terminee par END h=46", len(files) == 40 and contig and all(46 in ends(p) for p in files), f"{len(files)} tranches, contigues={contig}")
check("K-c temoin negatif h = 46 : somme des tours arrondie = 0", round(tot[46]) == 0, f"somme {tot[46]:.4f}")
a = ends(os.path.join(OUT, "ka_10000000_10500000_dt0.02.txt")); b = ends(os.path.join(OUT, "w5_10000000_10500000.txt"))
check("K-a pas 0,02 contre 0,04 sur ]1e7 ; 1,05e7] : memes tours arrondis pour h = 12, 13, 14, 16", all(round(a[h]) == round(b[h]) for h in (12, 13, 14, 16)), " ".join(f"h={h}: {a[h]:.4f} / {b[h]:.4f}" for h in (12, 13, 14, 16)))
kb = os.path.join(OUT, "kb_9500000_10000000.txt"); night = os.path.join(HERE, "../L4_high_h/out/night_9500000_10000000.txt")
lk = [l for l in open(kb) if l.startswith("END")]; ln = [l for l in open(night) if l.startswith("END")]
check("K-b tranche ]9,5e6 ; 1e7] refaite : memes lignes END que le fichier de nuit", lk == ln, f"{len(lk)} lignes contre {len(ln)}, identiques={lk == ln}")
# verdicts
print("# verdicts (attendu / observe, observe = tours perdus arrondis)")
for h in (10, 12, 13, 14): print(f"h={h} attendu={EXP[h]} observe={rnd[h]} r={EXP[h]/rnd[h] if rnd[h] else float('inf'):.4f}")
v = {"L6c-a (h = 12) : observe entre 2527 et 4718": 2527 <= rnd[12] <= 4718,
     "L6c-b (h = 13) : observe entre 53 et 301": 53 <= rnd[13] <= 301,
     "L6c-c (h = 14) : au moins un tour perdu": rnd[14] >= 1,
     "L6c-d (h = 10) : observe entre 698430 et 797031": 698430 <= rnd[10] <= 797031,
     "L6c-e : aucun tour perdu pour h >= 16": all(rnd[h] == 0 for h in tot if h >= 16)}
for k, ok in v.items(): print(f"{'TENUE' if ok else 'MANQUEE'} {k}")
print("EVENTS h=14 :", len([1 for p in files for _ in events(p, 14)]))
print("controles :", "tous PASS" if ok_all else "au moins un FAIL")
