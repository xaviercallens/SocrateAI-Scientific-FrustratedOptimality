#!/usr/bin/env python3
"""Article 2: direct constructions of the three Niemeier lattices the neighbour walk did not reach (D24+, A24+, Leech).
D24+ = D24 + (1/2,...,1/2); A24+ = A24 + glue [5]; Leech = (1/sqrt 8)(2*Golay, 4(e_i+e_j), (-3,1,...,1)).
Each is checked: even, unimodular, root system named by kneser24.gp. Written with AI assistance.
Usage: build_missing3.py <niemeier_gram.json> <out.json>"""
import cypari2, json, sys, itertools
pari = cypari2.Pari(); pari.allocatemem(2 * 10**9, silent=True); pari.read("kneser24.gp")
def lattice(gens, scale):
    """gens: integer generators (rows); returns the LLL-reduced Gram matrix of their span divided by scale."""
    M = pari.matrix(len(gens), len(gens[0]), [x for g in gens for x in g]).mattranspose()
    B = pari("(M) -> my(H = mathnf(M)); H")(M)
    assert int(pari("(B) -> #B")(B)) == 24, "rank"
    G = pari("(B,s) -> my(G = B~*B/s); G = qflllgram(G)~*G*qflllgram(G); G")(B, scale)
    return G
e = lambda n, i, v=1: [v if k == i else 0 for k in range(n)]
add = lambda a, b: [x + y for x, y in zip(a, b)]
# D24+ (coordinates times 2, Gram divided by 4)
gens = [add(e(24, i, 2), e(24, i + 1, -2)) for i in range(23)] + [add(e(24, 22, 2), e(24, 23, 2)), [1] * 24]
D24 = lattice(gens, 4)
# A24+ (coordinates times 25 in Z^25, Gram divided by 625)
gens = [add(e(25, i, 25), e(25, i + 1, -25)) for i in range(24)] + [[5] * 20 + [-20] * 5]
A24 = lattice(gens, 625)
# Golay code: cyclic code of length 23 with generator x^11+x^10+x^6+x^5+x^4+x^2+1, extended by a parity bit
g = [0] * 23
for k in (0, 2, 4, 5, 6, 10, 11): g[k] = 1
rows = []
for s in range(12):
    r = g[-s:] + g[:-s] if s else g[:]
    rows.append(r + [sum(r) % 2])
weights = {}
for m in range(1 << 12):
    c = [0] * 24
    for i in range(12):
        if m >> i & 1: c = [(x + y) % 2 for x, y in zip(c, rows[i])]
    weights[sum(c)] = weights.get(sum(c), 0) + 1
print("Golay weight distribution:", dict(sorted(weights.items())))
assert weights == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
gens = [[2 * x for x in r] for r in rows] + [add(e(24, 0, 4), e(24, i, 4)) for i in range(1, 24)] + [e(24, 0, 8)] + [[-3] + [1] * 23]
LEECH = lattice(gens, 8)
res = {}
for name, G in (("D24+", D24), ("A24+", A24), ("Leech", LEECH)):
    ok = int(pari("evenuni")(G)); rs = str(pari("rootsys")(G)); nr = int(pari("nroots")(G))
    n4 = int(pari("(G) -> qfminim(G, 4, 0)[1]")(G)) - nr
    print(f"{name}: even unimodular = {ok}, root system = {rs}, roots = {nr}, norm-4 vectors = {n4}, expected 196560-576h = {196560 - 24 * nr}")
    assert ok == 1 and n4 == 196560 - 24 * nr
    res[rs] = [[int(G[i][j]) for j in range(24)] for i in range(24)]
d = json.load(open(sys.argv[1])); L = dict(d["lattices"])
for k, v in res.items():
    assert k not in L, k
    L[k] = v
print("total root systems:", len(L))
json.dump({"source": "21 by neighbour walk (build_niemeier.py), 3 by direct construction (build_missing3.py)", "lattices": L}, open(sys.argv[2], "w"))
sys.exit(0 if len(L) == 24 else 1)
