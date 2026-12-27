#!/usr/bin/env python3
"""Article 2, step 3: rows of the 24 x 24 matrix of 2-neighbours of the Niemeier lattices (PREREG_STEP3.md).
For each lattice with roots: generators of a subgroup of O(L) (24 simple reflections, plus lattice-preserving diagram
automorphisms, or the generators of PARI qfauto for three lattices with small roots), orbits on L/2L by the compiled program
orbits/, one exact neighbour per orbit of isotropic classes, named by its root system. Checkpoint after each lattice.
Written with AI assistance. Usage: step3.py <niemeier24_gram.json> <rows.json> [only-name ...]"""
import cypari2, json, sys, os, time, random, subprocess
pari = cypari2.Pari(); pari.allocatemem(4 * 10**9, silent=True); pari.read("kneser24.gp")
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = os.path.join(HERE, "orbits", "target", "release", "orbits24")
QFAUTO = {"A1 " * 23 + "A1", "A2 " * 11 + "A2", "A3 " * 7 + "A3"}
def gram(M): return pari.matrix(24, 24, [x for r in M for x in r])
def ent(M): return [[int(M[j][i]) for j in range(24)] for i in range(24)]            # rows of a PARI matrix
def simple_roots(G):
    R = pari("(G) -> qfminim(G, 2)[3]")(G); n = int(pari("(R) -> matsize(R)[2]")(R))
    rng = random.Random(7); f = pari([rng.randint(-10**6, 10**6) for _ in range(24)]).Col()
    vals = [int(x) for x in pari("(R,G,f) -> (f~*G*R)")(R, G, f)]
    cols = [[int(R[j][i]) * (1 if vals[j] > 0 else -1) for i in range(24)] for j in range(n)]
    pos = {tuple(c) for c in cols}; sums = {tuple(a + b for a, b in zip(x, y)) for x in pos for y in pos}
    simple = [c for c in cols if tuple(c) not in sums]; assert len(simple) == 24
    return simple
def diagram_automorphisms(G, simple, want=12, cap=100000):
    Sm = pari.matrix(24, 24, [simple[j][i] for i in range(24) for j in range(24)])
    C = ent(pari("(S,G) -> S~*G*S")(Sm, G)); Si = pari("(S) -> S^(-1)")(Sm)
    order = []; seen = set()
    for st in range(24):
        if st in seen: continue
        q = [st]; seen.add(st)
        while q:
            u = q.pop(0); order.append(u)
            for v in range(24):
                if v not in seen and C[u][v]: seen.add(v); q.append(v)
    deg = [sum(1 for v in range(24) if v != u and C[u][v]) for u in range(24)]
    found = []; tried = [0]; img = {}; used = set(); rng = random.Random(11)
    def rec(k):
        if tried[0] > cap or len(found) >= want: return
        if k == 24:
            tried[0] += 1; perm = [img[i] for i in range(24)]
            if perm == list(range(24)): return
            Sp = pari.matrix(24, 24, [simple[perm[j]][i] for i in range(24) for j in range(24)])
            M = pari("(A,B) -> A*B")(Sp, Si)
            if int(pari("denominator")(M)) == 1: found.append(M)
            return
        u = order[k]; cand = list(range(24)); rng.shuffle(cand)
        for v in cand:
            if v in used or deg[v] != deg[u]: continue
            if all(C[u][w] == C[v][img[w]] for w in order[:k]):
                img[u] = v; used.add(v); rec(k + 1); used.discard(v); del img[u]
    rec(0)
    return found, tried[0]
def generators(G, name):
    simple = simple_roots(G); gens = []
    for a in simple:
        al = pari(a).Col(); gens.append(pari("(a,G) -> matid(24) - a*(a~*G)")(al, G))
    extra = "none"
    if name in QFAUTO:
        qa = pari("(G) -> qfauto(G)[2]")(G); k = int(pari("(v) -> #v")(qa)); gens += [qa[i] for i in range(k)]; extra = f"{k} qfauto generators"
    else:
        f, tried = diagram_automorphisms(G, simple); gens += f; extra = f"{len(f)} diagram automorphisms ({tried} tried)"
    for M in gens: assert int(pari("(M,G) -> denominator(M) == 1 && M~*G*M == G")(M, G)) == 1
    return gens, extra
def masks(G, gens):
    g = ent(G); d = sum(1 << i for i in range(24) if (g[i][i] // 2) % 2)
    u = [sum(1 << j for j in range(i + 1, 24) if g[i][j] % 2) for i in range(24)]
    lines = [" ".join(map(str, [d] + u))]
    for M in gens:
        e = ent(M); lines.append(" ".join(str(sum(1 << i for i in range(24) if e[i][j] % 2)) for j in range(24)))
    return "\n".join(lines) + "\n"
def main():
    L = json.load(open(sys.argv[1]))["lattices"]; out = sys.argv[2]; only = sys.argv[3:]
    rows = json.load(open(out)) if os.path.exists(out) else {}
    names = sorted((k for k in L if k != "none"), key=lambda k: -sum(1 for _ in k.split()) if False else k)
    for name in names:
        if name in rows or (only and name not in only): continue
        t0 = time.time(); G = gram(L[name]); gens, extra = generators(G, name)
        res = subprocess.run([BIN], input=masks(G, gens), capture_output=True, text=True, check=True).stdout.split("\n")
        iso = int(res[0].split()[1]); orbs = [tuple(map(int, l.split())) for l in res[1:] if l.strip()]
        print(f"{name}: {len(gens)} generators (24 reflections + {extra}); isotropic classes {iso}; orbits {len(orbs)}; {time.time()-t0:.0f} s", flush=True)
        assert iso == 8390655 and sum(s for _, s in orbs) == iso
        row = {}; t1 = time.time()
        for i, (rep, size) in enumerate(orbs):
            c = pari([rep >> b & 1 for b in range(24)]).Col(); N = pari("nb")(G, c)
            assert N != 0, "neighbour check failed"
            nm = str(pari("rootsys")(N)); assert "?" not in nm, nm
            row[nm] = row.get(nm, 0) + size
            if i and i % 500 == 0: print(f"   {i}/{len(orbs)} orbits, {time.time()-t1:.0f} s", flush=True)
        rows[name] = {"row": row, "orbits": len(orbs), "generators": len(gens), "extra": extra, "seconds": round(time.time() - t0)}
        json.dump(rows, open(out, "w"), indent=1)
        print(f"   row sum {sum(row.values())}; neighbours: {dict(sorted(row.items(), key=lambda kv: -kv[1]))}; {time.time()-t0:.0f} s", flush=True)
if __name__ == "__main__": main()
