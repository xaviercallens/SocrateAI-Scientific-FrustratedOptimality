"""F18 verifier, 2D. Independent of the producer's E3 code (nothing imported). Pure Python, exact integers/Fractions.

Different implementation choices from the producer, on purpose:
- residue key of z mod mu: (z * conj(mu)) mod N(mu), coordinatewise (z = z' mod mu  iff  (z - z') conj(mu) in N(mu) O);
- the ideal (y) + (mu) is identified by the O-submodule O*y of O/mu (a frozenset of residue keys), no Euclid gcd;
- units of O/mu found by searching an inverse, not by gcd = 1;
- ideals of norm <= 25 enumerated as frozensets of associates;
- quotient by S_O via the Dirichlet inverse of s_O (computed once), not by long division.
Criteria as in PREREG: Pi2 (g constant on each ideal class (y)+(mu)), criterion (ii) (quotient supported on divisors
of N(mu) for n <= M = max(400, 20 N(mu))), Pi2' (O^x -> (O/mu)^x onto).
Usage: python3 -I v2d.py <producer e3_results.json> [NMAX]
"""
import sys, json, itertools
from fractions import Fraction
from math import isqrt


class O:
    def __init__(self, name):
        self.name = name
        self.gi = name == "Z[i]"
        # element (a, b) = a + b*tau ; tau = i or omega
        self.U = [(1, 0), (0, 1), (-1, 0), (0, -1)] if self.gi else \
            [(1, 0), (0, 1), (-1, -1), (-1, 0), (0, -1), (1, 1)]  # 1, w, w^2=-1-w, and negatives

    def mul(self, x, y):
        a, b = x
        c, d = y
        if self.gi:
            return (a * c - b * d, a * d + b * c)
        # (a + b w)(c + d w) = ac + (ad + bc) w + bd w^2,  w^2 = -1 - w
        return (a * c - b * d, a * d + b * c - b * d)

    def N(self, x):
        a, b = x
        return a * a + b * b if self.gi else a * a - a * b + b * b

    def conj(self, x):
        a, b = x
        return (a, -b) if self.gi else (a - b, -b)  # conj(w) = w^2 = -1 - w


def check_ring(o):
    for u in o.U:
        assert o.N(u) == 1
    assert len(set(o.U)) == len(o.U)
    for u in o.U:
        for v in o.U:
            assert o.mul(u, v) in o.U


def ideals(o, nmax):
    B = isqrt(2 * nmax) + 2
    seen = {}
    for a in range(-B, B + 1):
        for b in range(-B, B + 1):
            n = o.N((a, b))
            if 2 <= n <= nmax:
                key = frozenset(o.mul(u, (a, b)) for u in o.U)
                seen[key] = n
    return sorted(((min(k), n) for k, n in seen.items()), key=lambda t: (t[1], t[0]))


class Mod:
    def __init__(self, o, mu):
        self.o, self.mu, self.n = o, mu, o.N(mu)
        self.cm = o.conj(mu)
        # residues: search a box, keep one per key
        reps = {}
        B = 2 * isqrt(self.n) + 3
        for a in range(-B, B + 1):
            for b in range(-B, B + 1):
                k = self.key((a, b))
                if k not in reps or o.N((a, b)) < o.N(reps[k]):
                    reps[k] = (a, b)
        assert len(reps) == self.n, (len(reps), self.n)
        self.reps = reps
        self.zero = self.key((0, 0))

    def key(self, z):
        p = self.o.mul(z, self.cm)
        return (p[0] % self.n, p[1] % self.n)

    def mulk(self, k1, k2):
        return self.key(self.o.mul(self.reps[k1], self.reps[k2]))

    def subk(self, k1, k2):
        a, b = self.reps[k1], self.reps[k2]
        return self.key((a[0] - b[0], a[1] - b[1]))


def analyse(o, mu, M, pts_by_norm_res, sinv, sizes):
    md = Mod(o, mu)
    K = list(md.reps)
    one = md.key((1, 0))
    ideal_of = {y: frozenset(md.mulk(x, y) for x in K) for y in K}
    unit_res = {y for y in K if any(md.mulk(y, x) == one for x in K)}
    unit_img = {md.key(u) for u in o.U}
    pi2p = unit_img == unit_res
    N = md.n
    # histogram: residue key -> {norm: count}
    H = {}
    for (z, n) in pts_by_norm_res:
        H.setdefault(md.key(z), {}).setdefault(n, 0)
        H[md.key(z)][n] += 1
    out = {}
    others = [y for y in K if y != md.zero]
    for kk in sizes:
        for comb in itertools.combinations(others, kk - 1):
            R = [md.zero] + list(comb)
            dl = {}
            for x in R:
                for y in R:
                    d = md.subk(y, x)
                    dl[d] = dl.get(d, 0) + 1
            g = {y: Fraction(sum(dl.get(md.mulk(md.key(u), y), 0) for u in o.U), len(o.U)) for y in K}
            cls = {}
            pi2 = True
            for y in K:
                if cls.setdefault(ideal_of[y], g[y]) != g[y]:
                    pi2 = False
            b = [Fraction(0)] * (M + 1)
            for d, m in dl.items():
                for n, cnt in H.get(d, {}).items():
                    b[n] += m * cnt
            b = [x / kk for x in b]
            # c = b * sinv (Dirichlet convolution)
            c = [Fraction(0)] * (M + 1)
            for i in range(1, M + 1):
                if b[i]:
                    for j in range(1, M // i + 1):
                        if sinv[j]:
                            c[i * j] += b[i] * sinv[j]
            crit = all(c[n] == 0 for n in range(1, M + 1) if N % n)
            quot = {n: c[n] for n in range(1, M + 1) if N % n == 0 and c[n] != 0}
            # map R back to producer-independent description: set of representatives' keys
            out[tuple(sorted(R))] = (pi2, crit, quot, [md.reps[x] for x in R])
    return md, pi2p, out


def main():
    P = json.load(open(sys.argv[1]))
    NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    total = {"sets": 0, "pi2_vs_crit": 0, "vs_producer": 0, "quot_vs_producer": 0, "unmatched": 0}
    for name in ("Z[i]", "Z[omega]"):
        o = O(name)
        check_ring(o)
        ids = ideals(o, NMAX)
        prodrecs = P["rings"][name]
        assert sorted(r["N"] for r in prodrecs) == sorted(n for _, n in ids), \
            (sorted(r["N"] for r in prodrecs), sorted(n for _, n in ids))
        pi2p_norms = set()
        allnorms = set()
        for (mu, N) in ids:
            M = max(400, 20 * N)
            B = isqrt(2 * M) + 2
            pts = [((a, b), o.N((a, b))) for a in range(-B, B + 1) for b in range(-B, B + 1)
                   if 0 < o.N((a, b)) <= M]
            s = [0] * (M + 1)
            for _, n in pts:
                s[n] += 1
            sinv = [Fraction(0)] * (M + 1)
            sinv[1] = Fraction(1, s[1])
            for n in range(2, M + 1):
                acc = sum(s[d] * sinv[n // d] for d in range(2, n + 1) if n % d == 0)
                sinv[n] = -acc / s[1]
            sizes = [2, 3] + ([4] if N <= 13 else [])
            md, pi2p, res = analyse(o, mu, M, pts, sinv, sizes)
            allnorms.add(N)
            if pi2p:
                pi2p_norms.add(N)
            # match the producer's record for this ideal: same ideal iff mu_prod / mu is a unit
            pr = None
            for r in prodrecs:
                if r["N"] == N and md.key(tuple(r["mu"])) == md.zero:
                    pr = r
            assert pr is not None
            # producer sets: R as integer pairs; map to my keys
            pmap = {}
            for srec in pr["sets"]:
                key = tuple(sorted(md.key(tuple(v)) for v in srec["R"]))
                pmap[key] = srec
            npi2 = sum(1 for v in res.values() if v[0])
            ncrit = sum(1 for v in res.values() if v[1])
            mism = 0
            for key, (pi2, crit, quot, reps) in res.items():
                total["sets"] += 1
                if pi2 != crit:
                    total["pi2_vs_crit"] += 1
                srec = pmap.get(key)
                if srec is None:
                    total["unmatched"] += 1
                    continue
                if srec["pi2"] != pi2 or srec["criterion_ii"] != crit:
                    total["vs_producer"] += 1
                    mism += 1
                pq = {int(n): Fraction(v) for n, v in srec["quotient_on_divisors"].items()}
                if pq != quot:
                    total["quot_vs_producer"] += 1
            two = res[tuple(sorted([md.zero, md.key((1, 0))]))]
            print(f"{name} mu={mu} N={N}: sets {len(res)} (producer {len(pr['sets'])}), Pi2 {npi2}, crit(ii) {ncrit}, "
                  f"Pi2' {pi2p} (producer {pr['pi2prime']}), two-point crit {two[1]}, mismatches {mism}", flush=True)
        print(name, "Pi2' norms:", sorted(pi2p_norms), "all norms:", sorted(allnorms), flush=True)
    print("TOTAL", total)


if __name__ == "__main__":
    main()
