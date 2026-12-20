"""T-691b, n = 24: classify doubly even self-dual binary codes of length 24 without any table from the literature.

1. Draw random doubly even self-dual codes (grow from the all-ones word by random doubly even words of the dual;
   a second batch of the same size prefers weight-4 words, to reach the codes with huge automorphism groups).
2. Split them into classes by an invariant (weight distribution + coordinate incidence profile of the weight-4
   and weight-8 words + component sizes of the weight-4 hypergraph) and keep one representative per class.
3. Compute |Aut(C)| exactly for each representative by a stabiliser chain: for each base point, the orbit under the
   pointwise stabiliser of the previous base points is found by an exact backtracking search for an automorphism.
4. Certificate: the mass formula sum_C 24!/|Aut(C)| = prod_{i=0}^{10} (2^i + 1) (number of doubly even self-dual
   codes on 24 labelled coordinates). If a class is missing, two classes are merged, or an order is wrong, the
   identity fails (exit 1).
5. Then the weighted mean of A4 is compared with C(24,4)/(2^10+1) = 10626/1025.
Negative control: dropping any one class must break the mass identity.
Standard library only.  Usage: python3 -I t691b_n24.py [seed] [draws]
"""
import sys, random
from fractions import Fraction
from math import comb, factorial
from itertools import combinations

n = 24
FULL = (1 << n) - 1
pc = int.bit_count


def span(basis):
    words = [0]
    for b in basis:
        words += [w ^ b for w in words]
    return words


def reduce(v, piv):
    # piv: dict leading-bit -> row (row echelon on the fly)
    for lb in sorted(piv, reverse=True):
        if v >> lb & 1:
            v ^= piv[lb]
    return v


def add_row(piv, v):
    v = reduce(v, piv)
    if v:
        piv[v.bit_length() - 1] = v
        return True
    return False


def dual_basis(basis):
    # brute: solve for vectors orthogonal to all basis rows (n = 24, Gaussian elimination over GF(2))
    rows = [b for b in basis]
    m = len(rows); pivcols = []; R = rows[:]
    r = 0
    for c in range(n):
        p = next((i for i in range(r, m) if R[i] >> c & 1), None)
        if p is None: continue
        R[r], R[p] = R[p], R[r]
        for i in range(m):
            if i != r and R[i] >> c & 1: R[i] ^= R[r]
        pivcols.append(c); r += 1
    free = [c for c in range(n) if c not in pivcols]
    out = []
    for f in free:
        v = 1 << f
        for i, c in enumerate(pivcols):
            if R[i] >> f & 1: v |= 1 << c
        out.append(v)
    return out


W4 = [sum(1 << i for i in c) for c in combinations(range(n), 4)]


def random_code(rng, p_tetrad=0.0):
    """Grow a doubly even self-dual code. With probability p_tetrad per step, the next word is a uniformly random
    weight-4 word of the dual not yet in the code (if any): this reaches the codes rich in tetrads, which have huge
    automorphism groups and are almost never drawn by the uniform growth."""
    piv = {}; basis = [FULL]; add_row(piv, FULL)
    while len(basis) < n // 2:
        if rng.random() < p_tetrad:
            cand = [v for v in W4 if all(pc(v & b) % 2 == 0 for b in basis) and reduce(v, piv) != 0]
            if cand:
                v = rng.choice(cand); basis.append(v); add_row(piv, v); continue
        D = dual_basis(basis)
        while True:
            v = 0
            for d in D:
                if rng.random() < 0.5: v ^= d
            if pc(v) % 4 == 0 and reduce(v, piv) != 0:
                break
        basis.append(v); add_row(piv, v)
    return basis


def check_code(words):
    assert len(words) == 1 << (n // 2)
    assert all(pc(w) % 4 == 0 for w in words)
    S = set(words)
    assert len(S) == len(words)
    # self-orthogonal (doubly even span of pairwise orthogonal rows) and of dimension n/2 => self-dual
    return S


def invariant(words):
    wd = [0] * (n + 1)
    for w in words: wd[pc(w)] += 1
    prof = []
    for k in (4, 8):
        deg = [0] * n
        for w in words:
            if pc(w) == k:
                for i in range(n):
                    if w >> i & 1: deg[i] += 1
        prof.append(tuple(sorted(deg)))
    # connected components of the weight-4 hypergraph (sizes), to separate codes with equal weight enumerators
    parent = list(range(n))
    def find(x):
        while parent[x] != x: parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for w in words:
        if pc(w) == 4:
            idx = [i for i in range(n) if w >> i & 1]
            for i in idx[1:]: parent[find(i)] = find(idx[0])
    comp = {}
    for i in range(n): comp[find(i)] = comp.get(find(i), 0) + 1
    return (tuple(wd), tuple(prof), tuple(sorted(comp.values())))


def aut_order(words):
    S = set(words)
    dmin = min(pc(w) for w in words if w)
    mins = [w for w in words if pc(w) == dmin]
    # constraint words: minimum weight words, indexed by their highest coordinate in the base order later
    basis = []
    piv = {}
    for w in words:
        if add_row(piv, w): basis.append(w)
        if len(basis) == n // 2: break

    deg = [sum(1 for w in mins if w >> i & 1) for i in range(n)]

    def consistent(img, dommask, imgmask):
        # necessary condition: for every minimum word w, pi(w & dom) = m & pi(dom) for some minimum word m
        keys = {m & imgmask for m in mins}
        for w in mins:
            part = w & dommask
            if not part: continue
            im = 0
            while part:
                low = part & -part; i = low.bit_length() - 1; part ^= low
                im |= 1 << img[i]
            if im not in keys: return False
        return True

    def extend(fixed):
        """Find one automorphism extending the partial map `fixed` (dict i -> image), or None. Exhaustive search."""
        order = list(fixed) + [i for i in range(n) if i not in fixed]
        img = [None] * n; dommask = 0; imgmask = 0
        for i, j in fixed.items():
            if deg[i] != deg[j]: return None
            img[i] = j; dommask |= 1 << i; imgmask |= 1 << j
        if not consistent(img, dommask, imgmask): return None

        def rec(k, dommask, imgmask):
            if k == n:
                for bvec in basis:
                    m = 0
                    for i in range(n):
                        if bvec >> i & 1: m |= 1 << img[i]
                    if m not in S: return False
                return True
            c = order[k]
            for j in range(n):
                if imgmask >> j & 1 or deg[j] != deg[c]: continue
                img[c] = j
                if consistent(img, dommask | 1 << c, imgmask | 1 << j) and rec(k + 1, dommask | 1 << c, imgmask | 1 << j):
                    return True
            img[c] = None
            return False
        return dict(enumerate(img)) if rec(len(fixed), dommask, imgmask) else None

    total = 1; fixed = {}
    for b in range(n):
        orbit = 0
        for j in range(n):
            if j in fixed.values(): continue
            trial = dict(fixed); trial[b] = j   # orbit of b under the pointwise stabiliser of the earlier base points
            if extend(trial) is not None: orbit += 1
        total *= orbit
        fixed[b] = b
    return total


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    draws = int(sys.argv[2]) if len(sys.argv) > 2 else 1500   # the archived run used: python3 -I t691b_n24.py 1 1500
    rng = random.Random(seed)
    reps = {}
    for t in range(2 * draws):
        p_tet = 0.0 if t < draws else [0.3, 0.6, 0.9, 1.0][t % 4]     # second half: tetrad-biased growth
        basis = random_code(rng, p_tet); words = span(basis); check_code(words)
        inv = invariant(words)
        if inv not in reps:
            reps[inv] = words
            print(f"draw {t} (p_tetrad={p_tet}): new class {len(reps)}, A4={inv[0][4]}, A8={inv[0][8]}", flush=True)
    total_codes = 1
    for i in range(0, n // 2 - 1): total_codes *= 2 ** i + 1
    rows = []
    for inv, words in sorted(reps.items(), key=lambda kv: kv[0][0][4]):
        a = aut_order(words)
        rows.append((inv[0][4], a))
        print(f"class A4={inv[0][4]:3d} |Aut|={a} mass={Fraction(factorial(n), a)}", flush=True)
    mass = sum(Fraction(factorial(n), a) for _, a in rows)
    print("classes", len(rows), "mass", mass, "expected", total_codes, "MASS_OK" if mass == total_codes else "MASS_FAIL")
    for k in range(len(rows)):
        m2 = sum(Fraction(factorial(n), a) for i, (_, a) in enumerate(rows) if i != k)
        assert m2 != total_codes, "negative control failed"
    print("negative control: dropping any one class breaks the mass identity")
    mean = sum(Fraction(factorial(n), a) * A4 for A4, a in rows) / mass
    target = Fraction(comb(24, 4), 2 ** 10 + 1)
    print("weighted mean A4", mean, "target C(24,4)/1025 =", target, "MEAN_OK" if mean == target else "MEAN_FAIL")
    sys.exit(0 if mass == total_codes and mean == target else 1)


main()
