"""Témoins de NIEMEIER_SUP refaits après VR-32 (défaut D2). Arb, code commun de certify.py et search_zero.py.
T1 : le témoin positif du PREREG (kappa = 1) est impossible : E(s) > 1 pour tout s > 12, donc E(s) = 1 n'a pas de racine.
T2 : témoin positif de remplacement : le bord de Leech (z_2 = -1, z_p = +1 pour p >= 3) redonne sigma*(Leech) de F8-A3.
T3 : témoin négatif du PREREG : h = 2 traité avec la cible de h = 3 ; P3 et P4 doivent échouer.
Chaque contrôle est nommé ; code de sortie 2 si l'un échoue (LL-54)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from flint import arb, acb, ctx
import certify as c
STEPS = int(sys.argv[1]) if len(sys.argv) > 1 else 80
import search_zero as z
HERE = Path(__file__).resolve().parent

def t1():   # illustration en quatre points ; la preuve pour tout s > 12 est dans PREUVE_N1.md (lemme 2 : chaque facteur > 1)
    pts = {s: c.E(arb(s)) for s in ("12.01", "12.9263", "14", "20")}
    return [("T1_kappa1_sans_racine", all(v > 1 for v in pts.values()), {"E": {s: v.str(8) for s, v in pts.items()}})]

def g2(w): return (1-w)*(1-2048*w)/(1+24*w+2048*w*w)
def leech(s):   # exp(A - M) - 1 dans les notations de A3 : A = log g_2(-2^-s), M = somme des m_p, p >= 3
    x = (-s*arb(2).log()).exp(); return g2(-x)*c.G(s)/g2(x) - 1
def t2():
    a, b = c.bisect(lambda s: -leech(s), "12.8", "13.4", STEPS)
    ref = arb("12.926341700473371443327716")
    ok = abs(a-ref) < arb("1e-20") and abs(b-ref) < arb("1e-20")
    return [("T2_bord_de_Leech", ok, {"racine": [a.str(28), b.str(28)], "F8_A3": "12.926341700473371443327716103128"})]

def t3_p3():   # la fausse cible donne une racine à gauche du zéro certifié en Lean (12.366222 < Re s)
    wrong = arb(2730)/arb(2730-691*3)
    a, b = c.bisect(lambda s: c.E(s)-wrong, "12.10", "12.30", STEPS)
    return [("T3_P3_echoue_avec_kappa3", b < arb("12.366222"), {"fausse_racine": b.str(20)})]

def t3_p4():   # sur la boîte du zéro certifié, F contient 0 avec le bon kappa et l'exclut avec kappa(3)
    cert = json.load(open(HERE/"ZERO_h2.json"))["cert"]; r = cert["box_half_width"]
    x, y = (float(v) for v in cert["centre"]); B = acb(arb(x, r), arb(y, r))
    good, _ = z.FdF(B, z.kappa(2)); false, _ = z.FdF(B, z.kappa(3))
    return [("T3_P4_bon_kappa_contient_0", good.contains(0), {"F": good.str(5)}),
            ("T3_P4_echoue_avec_kappa3", not false.contains(0), {"F": false.str(5)})]

if __name__ == "__main__":
    import multiprocessing as mp
    with mp.get_context("fork").Pool(4) as pool:
        out = [x for r in [pool.apply_async(f) for f in (t1, t2, t3_p3, t3_p4)] for x in r.get()]
    for name, ok, info in out: print(name, "OK" if ok else "ECHEC", info)
    bad = [name for name, ok, _ in out if not ok]
    json.dump({n: {"ok": bool(ok), **i} for n, ok, i in out}, open(HERE/"TEMOINS.json", "w"), indent=1, ensure_ascii=False)
    print("ECHECS :", bad) if bad else print("tous les témoins passent")
    sys.exit(2 if bad else 0)
