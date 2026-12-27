#!/usr/bin/env python3
"""Article 2, step 3a: collect one Gram matrix for each of the 24 Niemeier lattices by a walk on 2-neighbours.
Start from E8+E8+E8; at each step pick one of the lattices found so far, draw a singular class (random, or sparse in the
reduced basis), build the neighbour (exact, PARI), name it by its root system. (A first version, a plain walk that preferred
fewer roots, stalled at 10 lattices: out/build_niemeier_v1_STOPPED.txt.) Stops when 24 distinct root systems (including "none" = Leech) are found. Seed fixed. Written with AI assistance.
Usage: build_niemeier.py <out.json> [seed]"""
import cypari2, json, random, sys, time
pari = cypari2.Pari(); pari.allocatemem(2 * 10**9, silent=True); pari.read("kneser24.gp")
out = sys.argv[1]; seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261225
rng = random.Random(seed)
EXPECTED = 24
def gram_list(G): return [[int(G[i][j]) for j in range(24)] for i in range(24)]      # symmetric, so index order is harmless
def rand_class(G):
    while True:
        c = [rng.randint(0, 1) for _ in range(24)]
        if any(c) and int(pari("(c,G) -> (c~*G*c) % 4")(pari(c).Col(), G)) == 0: return pari(c).Col()
G0 = pari("my(g = G8()); matconcat([g,0,0; 0,g,0; 0,0,g])")
assert int(pari("evenuni")(G0)) == 1
found = {str(pari("rootsys")(G0)): gram_list(G0)}
pool = [G0]; t0 = time.time(); steps = 0; fails = 0
print("start", list(found), flush=True)
def sparse_class(G):
    """A singular class with one to four non-zero coordinates in the (LLL-reduced) basis: such neighbours keep most roots."""
    for _ in range(200):
        c = [0] * 24
        for i in rng.sample(range(24), rng.randint(1, 4)): c[i] = 1
        if int(q4(pari(c).Col(), G)) == 0: return pari(c).Col()
    return rand_class(G)
q4 = pari("(c,G) -> (c~*G*c) % 4")
while len(found) < EXPECTED and time.time() - t0 < 5 * 3600:
    steps += 1
    cur = rng.choice(pool)                                   # uniform over the lattices found so far (one Gram each)
    c = sparse_class(cur) if rng.random() < 0.5 else rand_class(cur)
    N = pari("nb")(cur, c)
    if N == 0: fails += 1; continue
    name = str(pari("rootsys")(N))
    if "?" in name: fails += 1; print("UNRECOGNISED", name, flush=True); continue
    if name not in found:
        found[name] = gram_list(N); pool.append(N); print(f"{len(found):2d}  {name:<22} step {steps}  {time.time()-t0:.0f}s", flush=True)
        json.dump({"seed": seed, "steps": steps, "lattices": found}, open(out, "w"))
print("done", len(found), "root systems,", steps, "steps,", fails, "failed checks,", round(time.time() - t0), "s", flush=True)
json.dump({"seed": seed, "steps": steps, "failed_checks": fails, "lattices": found}, open(out, "w"))
sys.exit(0 if len(found) == EXPECTED and fails == 0 else 1)
