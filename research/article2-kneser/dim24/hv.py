#!/usr/bin/env python3
"""Article 2, round PREREG_HV: automorphism orders (PARI qfauto), Minkowski-Siegel weights, harmony, the degree-one
coordinate, and the controls K0-K5 of PREREG_HV.md. Exact rationals throughout. Written with AI assistance.
Usage: hv.py <niemeier24_gram.json> <out.json> <orders_cache.json> [names,without,qfauto]"""
import cypari2, json, sys, os, time, random
from fractions import Fraction as Fr
pari = cypari2.Pari(); pari.allocatemem(6 * 10**9, silent=True); pari.read("kneser24.gp")
fails = []
def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} {detail}", flush=True)
    if not ok: fails.append(name)
def bern(n): return Fr(int(pari.bernfrac(n).numerator()), int(pari.bernfrac(n).denominator()))
def mass(n):                                    # even unimodular, rank n = 8k
    k = n // 2; m = abs(bern(k)) / n            # PREREG_HV K0: |B_{n/2}|/n times prod_{j<n/2} |B_{2j}|/(4j)
    for j in range(1, k): m *= abs(bern(2 * j)) / (4 * j)
    return m
def gram(M): return pari.matrix(len(M), len(M), [x for r in M for x in r])
def aut(G): return int(pari("(G) -> qfauto(G)[1]")(G))
WEYL = {"E6": 51840, "E7": 2903040, "E8": 696729600}
def weyl(comp):
    if comp in WEYL: return WEYL[comp]
    n = int(comp[1:]); f = 1
    for i in range(2, n + 2 if comp[0] == "A" else n + 1): f *= i
    return f if comp[0] == "A" else 2 ** (n - 1) * f
def aut_chamber(G, name, cap=200000):
    """|O(L)| = |W(R)| x (number of automorphisms of the Dynkin diagram that map L to L), for a lattice whose roots span
    rank 24. Simple roots from a generic linear form; diagram automorphisms by backtracking. None if more than cap."""
    R = pari("(G) -> qfminim(G, 2)[3]")(G); n = int(pari("(R) -> matsize(R)[2]")(R))
    rng = random.Random(7); f = pari([rng.randint(-10**6, 10**6) for _ in range(24)]).Col()
    vals = [int(x) for x in pari("(R,G,f) -> (f~*G*R)")(R, G, f)]
    assert all(vals)
    cols = [[int(R[j][i]) * (1 if vals[j] > 0 else -1) for i in range(24)] for j in range(n)]
    pos = {tuple(c) for c in cols}
    sums = {tuple(a + b for a, b in zip(x, y)) for x in pos for y in pos}
    simple = [c for c in cols if tuple(c) not in sums]
    assert len(simple) == 24, len(simple)
    Sm = pari.matrix(24, 24, [simple[j][i] for i in range(24) for j in range(24)])
    C = pari("(S,G) -> S~*G*S")(Sm, G); C = [[int(C[i][j]) for j in range(24)] for i in range(24)]
    Si = pari("(S) -> S^(-1)")(Sm)
    order = []; seen = set()
    for st in range(24):                       # breadth-first order, so that each new node is constrained by earlier ones
        if st in seen: continue
        q = [st]; seen.add(st)
        while q:
            u = q.pop(0); order.append(u)
            for v in range(24):
                if v not in seen and C[u][v]: seen.add(v); q.append(v)
    deg = [sum(1 for v in range(24) if v != u and C[u][v]) for u in range(24)]
    count = 0; total = 0; img = {}; used = set()
    def rec(k):
        nonlocal count, total
        if total > cap: return
        if k == 24:
            total += 1
            perm = [img[i] for i in range(24)]
            Sp = pari.matrix(24, 24, [simple[perm[j]][i] for i in range(24) for j in range(24)])
            if int(pari("(A,B) -> denominator(A*B)")(Sp, Si)) == 1: count += 1
            return
        u = order[k]
        for v in range(24):
            if v in used or deg[v] != deg[u]: continue
            if all(C[u][w] == C[v][img[w]] for w in order[:k]):
                img[u] = v; used.add(v); rec(k + 1); used.discard(v); del img[u]
    rec(0)
    if total > cap: return None
    w = 1
    for comp in name.split(): w *= weyl(comp)
    return w * count, total, count
# ---- K0
E8 = pari("G8()"); o8 = aut(E8)
check("K0 rank 8", mass(8) == Fr(1, 696729600) and o8 == 696729600, f"mass(8) = {mass(8)}, |O(E8)| = {o8}")
check("K0 rank 16", mass(16) == Fr(1, 2 * 696729600**2) + Fr(1, 2**15 * 20922789888000), f"mass(16) = {mass(16)}")
M24 = mass(24); print("mass(24) =", M24, "=", float(M24))
# ---- K4 rank 16
e = lambda n, i, v=1: [v if k == i else 0 for k in range(n)]
add = lambda a, b: [x + y for x, y in zip(a, b)]
gens = [add(e(16, i, 2), e(16, i + 1, -2)) for i in range(15)] + [add(e(16, 14, 2), e(16, 15, 2)), [1] * 16]
Mg = pari.matrix(len(gens), 16, [x for g in gens for x in g]).mattranspose()
D16 = pari("(M) -> my(B = mathnf(M), G = B~*B/4, U = qflllgram(G)); U~*G*U")(Mg)
E8E8 = pari("my(g = G8()); matconcat([g,0; 0,g])")
oa, ob = aut(E8E8), aut(D16); wa, wb = Fr(1, oa), Fr(1, ob)
check("K4 rank 16", wa + wb == mass(16) and wa / (wa + wb) == Fr(286, 691) and wb / (wa + wb) == Fr(405, 691),
      f"|O(E8+E8)| = {oa}, |O(D16+)| = {ob}, shares {wa/(wa+wb)}, {wb/(wa+wb)}")
# ---- the 24 lattices
L = json.load(open(sys.argv[1]))["lattices"]
EXPECT = ["D24", "D16 E8", "E8 E8 E8", "A24", "D12 D12", "A17 E7", "D10 E7 E7", "A15 D9", "D8 D8 D8", "A12 A12", "A11 D7 E6",
          "E6 E6 E6 E6", "A9 A9 D6", "D6 D6 D6 D6", "A8 A8 A8", "A7 A7 D5 D5", "A6 A6 A6 A6", "A5 A5 A5 A5 D4", "D4 D4 D4 D4 D4 D4",
          "A4 A4 A4 A4 A4 A4", "A3 " * 7 + "A3", "A2 " * 11 + "A2", "A1 " * 23 + "A1", "none"]
norm = lambda s: " ".join(sorted(s.split()))
check("K1 root systems", sorted(norm(k) for k in L) == sorted(norm(k) for k in EXPECT), f"{len(L)} lattices")
def d4_glue_count(G):
    """Number of automorphisms of the Dynkin diagram 6 D4 (S3^6 : S6, 33 592 320 elements) that preserve the lattice, counted
    on the glue code L/R inside (D4*/D4)^6 = (Z/2 x Z/2)^6: a class is the sum of the outer nodes with odd coefficient."""
    R = pari("(G) -> qfminim(G, 2)[3]")(G); n = int(pari("(R) -> matsize(R)[2]")(R))
    rng = random.Random(7); f = pari([rng.randint(-10**6, 10**6) for _ in range(24)]).Col()
    vals = [int(x) for x in pari("(R,G,f) -> (f~*G*R)")(R, G, f)]
    cols = [[int(R[j][i]) * (1 if vals[j] > 0 else -1) for i in range(24)] for j in range(n)]
    pos = {tuple(c) for c in cols}; sums = {tuple(a + b for a, b in zip(x, y)) for x in pos for y in pos}
    simple = [c for c in cols if tuple(c) not in sums]; assert len(simple) == 24
    Sm = pari.matrix(24, 24, [simple[j][i] for i in range(24) for j in range(24)])
    C = pari("(S,G) -> S~*G*S")(Sm, G); C = [[int(C[i][j]) for j in range(24)] for i in range(24)]
    GS = pari("(S,G) -> G*S")(Sm, G); GS = [[int(GS[j][i]) for j in range(24)] for i in range(24)]      # GS[v][j] = e_v . alpha_j
    centres = [u for u in range(24) if sum(1 for v in range(24) if v != u and C[u][v]) == 3]; assert len(centres) == 6
    outer = [[v for v in range(24) if v != u and C[u][v]] for u in centres]
    code_of = (0, 1, 2, 3)                                    # classes: 0, a = 1, b = 2, c = 3 = a xor b
    def word(v): return tuple((GS[v][o[0]] % 2) * 1 ^ (GS[v][o[1]] % 2) * 2 ^ (GS[v][o[2]] % 2) * 3 for o in outer)
    gens = {word(v) for v in range(24)}; code = {(0,) * 6}
    for g in gens: code |= {tuple(x ^ y for x, y in zip(g, c)) for c in code}
    assert len(code) == 64, len(code)
    import itertools
    perms3 = [dict(zip((0, 1, 2, 3), (0,) + p)) for p in itertools.permutations((1, 2, 3))]
    words = sorted(code); count = 0
    def rec(i, targets, images):
        nonlocal count
        if i == 6: count += 1; return
        for t in range(6):
            if t in targets: continue
            tt = targets + [t]; proj = {tuple(w[x] for x in tt) for w in words}
            for sg in perms3:
                im = [images[k] + (sg[words[k][i]],) for k in range(64)]
                if all(x in proj for x in im): rec(i + 1, tt, im)
    rec(0, [], [()] * 64)
    return count
rows = []
cache_file = sys.argv[3]; CACHE = json.load(open(cache_file)) if os.path.exists(cache_file) else {}
NOQF = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else set()        # lattices for which qfauto is not attempted
LEECH_LIT = 8315553613086720000
for name in sorted(L, key=lambda k: (k == "none", k)):
    G = gram(L[name]); t = time.time(); nr = int(pari("nroots")(G)); how = []
    o = CACHE.get(name)
    if o is not None: how.append("qfauto (earlier run, cached)")
    elif name not in NOQF:
        o = aut(G); how.append("qfauto"); CACHE[name] = o; json.dump(CACHE, open(cache_file, "w"))
    if name != "none":
        ch = aut_chamber(G, name)
        if ch is None and o is None and norm(name) == norm("D4 " * 5 + "D4"):
            cnt = d4_glue_count(G); ch = (192 ** 6 * cnt, 6 ** 6 * 720, cnt); how.append("glue-code count (qfauto ran out of memory)")
        if ch is None: how.append("chamber method: too many diagram automorphisms, not run")
        else:
            how.append(f"chamber method: {ch[2]} of {ch[1]} diagram automorphisms preserve the lattice, order {ch[0]}")
            if o is None: o = ch[0]
            else: check(f"two methods agree for {name}", o == ch[0])
    if o is None: o = LEECH_LIT; how.append("LITERATURE VALUE |Co0| (not computed here); K1 then tests it")
    rows.append({"name": name, "roots": nr, "h": Fr(nr, 24), "order": o, "how": how}); print(f"  {name:<28} roots {nr:5d}  |O| = {o}  ({time.time()-t:.0f} s)  {'; '.join(how)}", flush=True)
W = sum(Fr(1, r["order"]) for r in rows)
check("K1 mass", W == M24, f"sum 1/|O| = {W}")
hs = Fr(2730, 691)
for r in rows: r["mu"] = Fr(1, r["order"]) / W; r["phi"] = 1 - r["h"] / hs
check("K2 mean Coxeter number", sum(r["mu"] * r["h"] for r in rows) == hs, f"sum mu h = {sum(r['mu'] * r['h'] for r in rows)}")
bymu = sorted(rows, key=lambda r: -r["mu"]); mud = next(r for r in rows if r["name"] == "D24")["mu"]
top3 = float(sum(r["mu"] for r in bymu[:3]))
check("K3 literature values", f"{float(mud):.2e}" == "2.42e-17" and f"{float(bymu[0]['mu']):.3f}" == "0.426" and f"{top3:.3f}" == "0.906",
      f"mu(D24) = {float(mud):.3e}, max mu = {float(bymu[0]['mu']):.4f} ({bymu[0]['name']}), top three = {top3:.4f}")
rng = random.Random(20261225); bad = 0; hl = [r["h"] for r in rows]
for _ in range(1000):
    p = hl[:]; rng.shuffle(p); bad += sum(r["mu"] * x for r, x in zip(rows, p)) != hs
check("K5 negative control", bad >= 990, f"K2 fails for {bad} of 1000 random permutations of h")
S2 = sum(r["mu"] * r["phi"] ** 2 for r in rows)
for r in rows: r["f2"] = r["mu"] * r["phi"] ** 2 / S2
print("\n name                          h      mu (harmony)   phi       f2 (degree-one share)   rest")
for r in bymu: print(f"  {r['name']:<28} {float(r['h']):5.1f}  {float(r['mu']):.6e}  {float(r['phi']):+8.4f}  {float(r['f2']):.6e}        {float(1 - r['mu'] - r['f2']):.6f}")
get = lambda n: next(r for r in rows if norm(r["name"]) == norm(n))
leech, a1, a2 = get("none"), get(EXPECT[22]), get(EXPECT[21])
byf2 = sorted(rows, key=lambda r: -r["f2"])
N1 = sum(r["mu"] for r in rows if r["phi"] > 0); N2 = leech["mu"] + a1["mu"]
verd = {
 "H1a (8A3 most harmonious)": "held" if norm(bymu[0]["name"]) == norm(EXPECT[20]) else "refuted",
 "H1b (mu(Leech) < mu(24A1))": "held" if leech["mu"] < a1["mu"] else "refuted",
 "V3 signed coordinate (Leech maximises |phi|)": "held" if max(rows, key=lambda r: abs(r["phi"]))["name"] == "none" else "refuted",
 "V3 share f2 (Leech maximises f2)": "held" if byf2[0]["name"] == "none" else "refuted",
 "Claude: argmax f2 is 12A2 or 6A4": "held" if norm(byf2[0]["name"]) in (norm(EXPECT[21]), norm(EXPECT[19])) else "refuted",
 "N1 in [0.15, 0.40]": "held" if Fr(15, 100) <= N1 <= Fr(40, 100) else "refuted",
 "N2 in [0.02, 0.05]": "held" if Fr(2, 100) <= N2 <= Fr(5, 100) else "refuted",
 "N3 in [0.02, 0.2]": "held" if Fr(2, 100) <= S2 <= Fr(20, 100) else "refuted"}
print(f"\nphi > 0 lattices: {[r['name'][:12] for r in rows if r['phi'] > 0]}")
print(f"N1 = {float(N1):.6f}   N2 = {float(N2):.6f}   N3 = sum mu phi^2 = {float(S2):.6f}")
print(f"argmax mu: {bymu[0]['name']} ; argmax f2: {byf2[0]['name']} (f2 = {float(byf2[0]['f2']):.4f}) ; argmax |phi|: {max(rows, key=lambda r: abs(r['phi']))['name']}")
print(f"mu(Leech) = {float(leech['mu']):.4e}, mu(24A1) = {float(a1['mu']):.4e}, f2(Leech) = {float(leech['f2']):.4e}")
for k, v in verd.items(): print(f"  {k}: {v}")
print("pairs with equal h:", [(a["name"], b["name"]) for i, a in enumerate(rows) for b in rows[i + 1:] if a["h"] == b["h"]])
json.dump({"mass24": str(M24), "controls_failed": fails, "verdicts": verd, "N1": str(N1), "N2": str(N2), "N3": str(S2),
           "lattices": [{k: (str(v) if isinstance(v, Fr) else v) for k, v in r.items()} for r in rows]}, open(sys.argv[2], "w"), indent=1)
print("CONTROLS:", "ALL PASS" if not fails else f"FAILED {fails}"); sys.exit(1 if fails else 0)
