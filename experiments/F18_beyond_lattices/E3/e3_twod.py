"""F18 E3: 2D configurations P = mu*O + R, O = Z[i] or Z[omega], R subset of O/mu, 0 in R.

Elements are integer pairs (a, b) = a + b*tau, tau = i (tau^2 = -1) or omega (tau^2 = -1 - tau).
(i)   Pi2(R, mu): g(y) = (1/w) sum_u delta_R(u y mod mu) depends only on the ideal (y) + (mu)
      (gcd by the Euclidean algorithm, exact).
(ii)  Brute force: enumerate y in O, 0 < N(y) <= M = max(400, 20 N(mu)), group by residue mod mu (HNF reduction,
      exact integers); b(n) = (1/k) sum_{i,j} #{y : N(y) = n, y = v_j - v_i mod mu}.  Divide (Dirichlet) by
      s_O(n) = #{z in O : N(z) = n}.  Criterion (ii) ("Euler type" in 2D, PREREG E3 limit): quotient c(n) = 0 for
      every n <= M with n not dividing N(mu).
(iii) If Pi2 holds: compare w*c with D of lemma L4, expanded as a Dirichlet polynomial over integers.
Pi2'(mu): O^x -> (O/mu)^x onto.  Compared with the H4(b) lists.  H0 2D controls: honeycomb, kagome, Lieb.
Exact arithmetic throughout (int, Fraction).
"""
import sys, json, time, itertools
from fractions import Fraction
from math import isqrt

NMAX_MU = int(sys.argv[1]) if len(sys.argv) > 1 else 25
OUT = sys.argv[2] if len(sys.argv) > 2 else "e3_results.json"
T0 = time.time()


class Ring:
    def __init__(self, name):
        self.name = name
        self.gauss = (name == "Z[i]")
        if self.gauss:
            self.units = [(1, 0), (0, 1), (-1, 0), (0, -1)]
        else:
            self.units = [(1, 0), (-1, 0), (0, 1), (0, -1), (-1, -1), (1, 1)]  # +-1, +-w, +-w^2 (w^2 = -1 - w)
        self.w = len(self.units)
        for u in self.units:
            assert self.norm(u) == 1

    def mul(self, x, y):
        a, b = x
        c, d = y
        if self.gauss:
            return (a * c - b * d, a * d + b * c)
        return (a * c - b * d, a * d + b * c - b * d)

    def norm(self, x):
        a, b = x
        return a * a + b * b if self.gauss else a * a - a * b + b * b

    def conj(self, x):
        a, b = x
        return (a, -b) if self.gauss else (a - b, -b)

    def sub(self, x, y):
        return (x[0] - y[0], x[1] - y[1])

    def canon(self, x):
        if x == (0, 0):
            return x
        return min(self.mul(u, x) for u in self.units)

    def divmod(self, x, y):
        n = self.norm(y)
        p = self.mul(x, self.conj(y))
        q = ((2 * p[0] + n) // (2 * n), (2 * p[1] + n) // (2 * n))
        r = self.sub(x, self.mul(q, y))
        assert self.norm(r) < n
        return q, r

    def divides(self, y, x):  # y | x
        if y == (0, 0):
            return x == (0, 0)
        return self.divmod(x, y)[1] == (0, 0)

    def gcd(self, x, y):
        while y != (0, 0):
            x, y = y, self.divmod(x, y)[1]
        return self.canon(x)

    def points(self, M):
        B = isqrt(4 * M // 3 + 4) + 2
        pts = []
        for a in range(-B, B + 1):
            for b in range(-B, B + 1):
                n = self.norm((a, b))
                if 0 < n <= M:
                    pts.append(((a, b), n))
        return pts


class Quot:
    """O / mu with canonical residues from the HNF of the lattice mu*O in Z^2."""

    def __init__(self, ring, mu):
        self.R = ring
        self.mu = mu
        v1 = mu
        v2 = ring.mul(mu, (0, 1))
        # HNF by hand: rows (x, y); make lattice basis [[h11, h12], [0, h22]]
        a, b = v1
        c, d = v2
        # integer row reduction on first column
        while c != 0:
            k = a // c
            a, b, c, d = c, d, a - k * c, b - k * d
        if a < 0:
            a, b = -a, -b
        d = abs(d)
        self.h11, self.h12, self.h22 = a, b % d if d else b, d
        assert self.h11 * self.h22 == ring.norm(mu)
        self.N = ring.norm(mu)

    def red(self, z):
        x, y = z
        k = x // self.h11
        x -= k * self.h11
        y = (y - k * self.h12) % self.h22
        return (x, y)

    def residues(self):
        return [(x, y) for x in range(self.h11) for y in range(self.h22)]


def mus(ring, nmax):
    seen = {}
    B = isqrt(4 * nmax // 3 + 4) + 2
    for a in range(-B, B + 1):
        for b in range(-B, B + 1):
            n = ring.norm((a, b))
            if 2 <= n <= nmax:
                c = ring.canon((a, b))
                seen[c] = n
    return sorted(seen.items(), key=lambda t: (t[1], t[0]))


def prime_ideals_dividing(ring, x):
    n = ring.norm(x)
    ps = []
    m = n
    p = 2
    while p <= m:
        if m % p == 0:
            ps.append(p)
            while m % p == 0:
                m //= p
        p += 1
    out = {}
    for p in ps:
        B = isqrt(4 * p * p // 3 + 4) + 2
        for a in range(-B, B + 1):
            for b in range(-B, B + 1):
                pi = (a, b)
                npi = ring.norm(pi)
                if npi == p or (npi == p * p and ring.canon(pi) == ring.canon((p, 0))):
                    # primes: norm p (split/ramified), or the inert rational prime p
                    if npi == p * p:
                        # inert only if no element of norm p exists
                        if any(ring.norm((s, t)) == p for s in range(-B, B + 1) for t in range(-B, B + 1)):
                            continue
                    if ring.divides(pi, x):
                        out[ring.canon(pi)] = npi
    return out


def dirichlet_divide(b, s, M):
    """c with b = c * s (Dirichlet convolution), s[1] != 0."""
    c = [Fraction(0)] * (M + 1)
    acc = list(b)
    for n in range(1, M + 1):
        c[n] = acc[n] / s[1]
        if c[n] != 0:
            for m in range(2, M // n + 1):
                if s[m]:
                    acc[n * m] -= c[n] * s[m]
    return c


def analyse_mu(ring, mu, Rsets, M, pts, sO, extra=None):
    Q = Quot(ring, mu)
    res_list = Q.residues()
    N = Q.N
    # residue histograms of points by norm
    H = {}
    for (y, n) in pts:
        r = Q.red(y)
        H.setdefault(r, {})
        H[r][n] = H[r].get(n, 0) + 1
    # gcd ideal of each residue
    gid = {r: ring.gcd(r, mu) if r != (0, 0) else ring.canon(mu) for r in res_list}
    unit_img = {Q.red(u) for u in ring.units}
    units_mod = [r for r in res_list if gid[r] == ring.canon((1, 0))]
    pi2p = (len(unit_img) == len(units_mod))
    # divisors of mu (ideals), via canonical gcds (every divisor d of mu is gcd(d, mu))
    divs = {}
    for r in res_list:
        divs[gid[r]] = ring.norm(gid[r])
    out = []
    for R in Rsets:
        k = len(R)
        Rr = [Q.red(v) for v in R]
        assert len(set(Rr)) == k
        dl = {}
        for vi in Rr:
            for vj in Rr:
                dd = Q.red(ring.sub(vj, vi))
                dl[dd] = dl.get(dd, 0) + 1
        g = {}
        for y in res_list:
            g[y] = Fraction(sum(dl.get(Q.red(ring.mul(u, y)), 0) for u in ring.units), ring.w)
        # Pi2
        gam = {}
        pi2 = True
        for y in res_list:
            I = gid[y]
            if I in gam and gam[I] != g[y]:
                pi2 = False
            gam.setdefault(I, g[y])
        # brute force
        b = [Fraction(0)] * (M + 1)
        for vi in Rr:
            for vj in Rr:
                dd = Q.red(ring.sub(vj, vi))
                for n, cnt in H.get(dd, {}).items():
                    b[n] += cnt
        b = [x / k for x in b]
        c = dirichlet_divide(b, sO, M)
        off = [n for n in range(1, M + 1) if N % n and c[n] != 0]
        crit = not off
        quot = {n: c[n] for n in range(1, M + 1) if c[n] != 0 and N % n == 0}
        Rs = set(Rr)
        lattice = all(Q.red((x[0] + y[0], x[1] + y[1])) in Rs for x in Rr for y in Rr)
        rec = {"R": [list(v) for v in R], "k": k, "pi2": pi2, "criterion_ii": crit, "first_off": off[:3],
               "lattice": lattice, "quotient_on_divisors": {str(n): str(v) for n, v in quot.items()}}
        if pi2:
            # L4: D(s) = (w/k) sum_{d | mu} gamma(d) Nd^-s prod_{p | mu/d} (1 - Np^-s)
            Dp = {}
            for dI, nd in divs.items():
                cof = ring.divmod(mu, dI)[0]
                assert ring.mul(cof, dI) == mu
                pr = prime_ideals_dividing(ring, cof) if ring.norm(cof) > 1 else {}
                terms = {nd: Fraction(ring.w, k) * gam[dI]}
                for P, nP in pr.items():
                    new = {}
                    for t, v in terms.items():
                        new[t] = new.get(t, 0) + v
                        new[t * nP] = new.get(t * nP, 0) - v
                    terms = new
                for t, v in terms.items():
                    Dp[t] = Dp.get(t, 0) + v
            Dp = {t: v for t, v in Dp.items() if v != 0}
            wc = {n: ring.w * v for n, v in quot.items()}
            rec["L4_D"] = {str(t): str(v) for t, v in sorted(Dp.items())}
            rec["L4_matches"] = crit and (Dp == wc)
        out.append(rec)
    return {"mu": list(mu), "N": N, "pi2prime": pi2p, "unit_images": len(unit_img), "phi_K": len(units_mod),
            "M": M, "sets": out}


result = {"H0": [], "rings": {}, "disagreements": [], "coverage": {}}
dis = result["disagreements"]
LISTS = {"Z[i]": {2, 4, 5, 8, 10}, "Z[omega]": {3, 4, 7, 9, 12}}
for name in ("Z[i]", "Z[omega]"):
    ring = Ring(name)
    # H0 controls
    M0 = 400
    pts0 = ring.points(M0)
    sO0 = [0] * (M0 + 1)
    for (_, n) in pts0:
        sO0[n] += 1
    sO0[1] = ring.w
    if name == "Z[omega]":
        ctrls = [("honeycomb", (1, -1), [(0, 0), (1, 0)], {1: Fraction(1, 2), 3: Fraction(1, 2)}),
                 ("kagome", (2, 0), [(0, 0), (1, 0), (1, 1)], {1: Fraction(2, 3), 4: Fraction(1, 3)})]
    else:
        ctrls = [("Lieb", (2, 0), [(0, 0), (1, 0), (0, 1)], {1: Fraction(2, 3), 4: Fraction(1, 3)})]
    for (cn, mu, R, pred) in ctrls:
        r = analyse_mu(ring, mu, [R], M0, pts0, sO0)["sets"][0]
        quot = {int(n): Fraction(v) for n, v in r["quotient_on_divisors"].items()}
        ok = r["criterion_ii"] and quot == pred
        result["H0"].append({"name": cn, "ring": name, "mu": list(mu), "R": R, "quotient": r["quotient_on_divisors"],
                             "predicted": {str(n): str(v) for n, v in pred.items()}, "ok": ok})
    print(name, "H0:", [(x["name"], x["ok"]) for x in result["H0"] if x["ring"] == name], flush=True)

for name in ("Z[i]", "Z[omega]"):
    if not all(x["ok"] for x in result["H0"]):
        print("H0 2D control failed: stop", flush=True)
        json.dump(result, open(OUT, "w"), indent=0)
        sys.exit(2)
    ring = Ring(name)
    recs = []
    done_N = 0
    musl = mus(ring, NMAX_MU)
    for (mu, N) in musl:
        tm = time.time()
        M = max(400, 20 * N)
        pts = ring.points(M)
        sO = [0] * (M + 1)
        for (_, n) in pts:
            sO[n] += 1
        sO[1] = ring.w
        Q = Quot(ring, mu)
        others = [r for r in Q.residues() if r != (0, 0)]
        Rsets = []
        sizes = [2, 3] + ([4] if N <= 13 else [])
        for kk in sizes:
            for comb in itertools.combinations(others, kk - 1):
                Rsets.append([(0, 0)] + list(comb))
        rec = analyse_mu(ring, mu, Rsets, M, pts, sO)
        two = [s for s in rec["sets"] if s["R"] == [[0, 0], list(Q.red((1, 0)))]]
        rec["two_point_criterion"] = two[0]["criterion_ii"] if two else None
        rec["in_H4b_list"] = N in LISTS[name]
        for s in rec["sets"]:
            if s["pi2"] != s["criterion_ii"]:
                dis.append({"kind": "pi2_vs_criterion", "ring": name, "mu": list(mu), "R": s["R"]})
            if s["pi2"] and not s.get("L4_matches"):
                dis.append({"kind": "L4_D_mismatch", "ring": name, "mu": list(mu), "R": s["R"]})
        if rec["pi2prime"] != rec["in_H4b_list"]:
            dis.append({"kind": "pi2prime_vs_list", "ring": name, "mu": list(mu), "N": N})
        if rec["two_point_criterion"] != rec["pi2prime"]:
            dis.append({"kind": "twopoint_criterion_vs_pi2prime", "ring": name, "mu": list(mu), "N": N})
        recs.append(rec)
        done_N = N
        ne = sum(1 for s in rec["sets"] if s["criterion_ii"])
        print(f"{name} mu={mu} N={N}: {len(Rsets)} sets, {ne} criterion(ii) true, "
              f"{sum(1 for s in rec['sets'] if s['pi2'])} Pi2 true, Pi2'={rec['pi2prime']}, "
              f"{time.time() - tm:.1f}s, total {time.time() - T0:.1f}s", flush=True)
    result["rings"][name] = recs
    result["coverage"][name + "_Nmax_completed"] = done_N

for name in ("Z[i]", "Z[omega]"):
    norms = sorted({r["N"] for r in result["rings"][name] if r["pi2prime"]})
    partial = sorted({r["N"] for r in result["rings"][name]
                      if r["pi2prime"] and not all(x["pi2prime"] for x in result["rings"][name] if x["N"] == r["N"])})
    result["coverage"][name + "_pi2prime_norms"] = norms
    print(name, "Pi2' holds for norms", norms, "(norms with mixed ideals:", partial, ") predicted",
          sorted(LISTS[name]), flush=True)
result["elapsed_s"] = time.time() - T0
json.dump(result, open(OUT, "w"), indent=0)
print("disagreements:", len(dis), dis[:30], flush=True)
print(f"total elapsed {time.time() - T0:.1f}s", flush=True)
