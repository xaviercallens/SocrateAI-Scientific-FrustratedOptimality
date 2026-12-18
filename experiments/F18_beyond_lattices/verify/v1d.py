"""F18 verifier, 1D. Independent of the producer's E1/E2 code (nothing imported from it). Pure Python, Fractions.

SW membership, independent route (no linear algebra over Q(zeta_e)).
E_{q,psi} = span{ psi(n/d)[d|n] : d | q/f }.  Equivalent basis (proof in VERIFY.md, section 3.1):
    E_{q,psi} = span{ [gcd(n,q) = d] * psi~_{q/d}(n/d) : d | q/f },  psi~_Q = psi induced to modulus Q.
These have disjoint supports, so a is in E_{q,psi} iff for every d | q the restriction m -> a(d m) on (Z/(q/d))^x
is c_d * psi~_{q/d} (c_d = 0 allowed; c_d must be 0 when f does not divide q/d).
For rational a: v = a(d .) on units is either 0, or v/v(1) is a homomorphism (Z/Q)^x -> {+-1} (a real character);
we compute its conductor and the primitive character it comes from (as the restriction table to (Z/f)^x).
a is Euler type iff all nonzero d-blocks come from one and the same primitive character.

Also: D (Moebius inversion on the divisor lattice), H3 difference sets, H2 class counts by Burnside (bracelets),
brute-force a(n) from an explicit list of points of P (sorted integers), division by zeta by the recursion
c(n) = a(n) - sum_{d | n, d < n} c(d).  Usage:  python3 -I v1d.py <producer e1_results.json> [seed]
"""
import sys, json, random
from math import gcd
from fractions import Fraction


def divs(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def delta(R, q):
    d = [0] * q
    for x in R:
        for y in R:
            d[(y - x) % q] += 1
    return d


def units(Q):
    return [m for m in range(Q) if gcd(m, Q) == 1] if Q > 1 else [0]


def block_char(v, Q):
    """v: dict unit m -> value. Return None (v = 0), ('bad',) (not prop. to a character), or (f, table)."""
    us = units(Q)
    if all(v[m] == 0 for m in us):
        return None
    one = 1 % Q
    if v[one] == 0:
        return ('bad',)
    chi = {m: Fraction(v[m]) / v[one] for m in us}
    for m1 in us:
        if chi[m1] not in (1, -1):
            return ('bad',)
        for m2 in us:
            if chi[(m1 * m2) % Q] != chi[m1] * chi[m2]:
                return ('bad',)
    # conductor: smallest f | Q with chi(m) = 1 for all units m = 1 mod f
    for f in divs(Q):
        if all(chi[m] == 1 for m in us if (m - 1) % f == 0):
            # primitive character mod f: table on (Z/f)^x, read off from any lift
            tab = {}
            for m in us:
                tab.setdefault(m % f, chi[m])
            if f > 1:
                assert len(tab) == len(units(f))
            return (f, tuple(sorted(tab.items())))
    raise AssertionError


def sw_verdict(R, q):
    k = len(R)
    dl = delta(R, q)
    a = [Fraction(2 * dl[n % q], k) for n in range(q)]
    psis = set()
    for d in divs(q):
        Q = q // d
        v = {m: a[(d * m) % q] for m in units(Q)}
        bc = block_char(v, Q)
        if bc is None:
            continue
        if bc == ('bad',):
            return False, None, a
        psis.add(bc)
    if len(psis) == 1:
        (f, tab), = psis
        return True, f, a
    return False, None, a


def D_of(a, q):
    """alpha_d with a(n) = sum_{d|q} alpha_d [d | n] (Moebius on the divisor lattice of q). None if a is not
    a function of gcd(n, q)."""
    h = {}
    for n in range(1, q + 1):
        g = gcd(n, q)
        if g in h and h[g] != a[n % q]:
            return None
        h[g] = a[n % q]
    al = {}
    for d in divs(q):
        al[d] = h[d] - sum(al[e] for e in divs(d) if e != d)
    return {d: v for d, v in al.items() if v != 0}


def pi1(R, q):
    dl = delta(R, q)
    return all(dl[n] == dl[gcd(n, q) % q] for n in range(q))


def bracelets(n):
    # Burnside for binary bracelets of length n (dihedral group of order 2n)
    rot = sum(2 ** gcd(i, n) for i in range(n))
    if n % 2:
        ref = n * 2 ** ((n + 1) // 2)
    else:
        ref = (n // 2) * 2 ** (n // 2 + 1) + (n // 2) * 2 ** (n // 2)
    return (rot + ref) // (2 * n)


def brute_c(R, q, NM):
    """a(n) from explicit points of P in a window, then c = a / zeta."""
    pts = sorted(x + q * m for x in R for m in range(-(NM // q) - 2, (NM // q) + 3))
    Ps = set(pts)
    k = len(R)
    a = [Fraction(0)] * (NM + 1)
    for x in R:  # one representative of each coset; (1/k) sum over the k cosets
        for n in range(1, NM + 1):
            a[n] += (x + n in Ps) + (x - n in Ps)
    a = [v / k for v in a]
    c = [Fraction(0)] * (NM + 1)
    for n in range(1, NM + 1):
        c[n] = a[n] - sum(c[d] for d in PDIV(n))
    return c


_PD = {}


def PDIV(n):
    if n not in _PD:
        _PD[n] = [d for d in range(1, n) if n % d == 0]
    return _PD[n]


if __name__ == "__main__":
    E1 = json.load(open(sys.argv[1]))
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261218
    rep = {}
    # --- H3
    h3 = []
    for q, R in [(7, (0, 1, 3)), (13, (0, 1, 3, 9)), (21, (0, 1, 4, 14, 16))]:
        k = len(R)
        dl = delta(R, q)
        lam = Fraction(k * (k - 1), q - 1)
        isds = dl[0] == k and all(dl[n] == lam for n in range(1, q))
        eu, f, a = sw_verdict(R, q)
        D = D_of(a, q)
        pred = {1: Fraction(2) * lam / k, q: Fraction(2) * (k - lam) / k}
        prod = next(x for x in E1["H3"] if x["q"] == q)
        pD = {int(kk): Fraction(v) for kk, v in prod["D"].items()}
        h3.append((q, R, isds, eu, f, D == pred, pD == D))
        print("H3", q, R, "diffset", isds, "lambda", lam, "euler", eu, "psi_cond", f, "D", {d: str(v) for d, v in D.items()},
              "D==PREREG", D == pred, "D==producer", pD == D)
    # --- H1: all q <= 200, all r prime to q
    h1_mis = 0
    h1_eu = []
    prod_h1 = {(x["q"], x["r"]): x for x in E1["H1"]}
    n_h1 = 0
    for q in range(2, 201):
        for r in range(1, q):
            if gcd(r, q) != 1:
                continue
            n_h1 += 1
            eu, f, a = sw_verdict((0, r), q)
            if eu:
                h1_eu.append((q, r, f))
            p = prod_h1[(q, r)]
            if p["euler"] != eu:
                h1_mis += 1
            if eu and p.get("D") is not None:
                if {int(kk): Fraction(v) for kk, v in p["D"].items()} != D_of(a, q):
                    h1_mis += 1
    print("H1: sets", n_h1, "producer sets", len(E1["H1"]), "Euler (q,r,cond):", h1_eu, "mismatches vs producer:", h1_mis)
    # --- H2: own enumeration (orbit-min under dihedral group), all classes
    prod_h2 = {(x["q"], tuple(x["R"])): x for x in E1["H2"]}
    h2_mis = 0
    h2_pi1_vs_sw = 0
    h2_psi_not1 = 0
    counts = {}
    mine = set()
    for q in range(2, 17):
        cls = set()
        for mask in range(1, 1 << q):
            S = [i for i in range(q) if mask >> i & 1]
            if len(S) < 2:
                continue
            orb = []
            for s in (1, -1):
                for t in range(q):
                    orb.append(tuple(sorted((s * x + t) % q for x in S)))
            cls.add(min(o for o in orb if 0 in o))
        counts[q] = (len(cls), bracelets(q) - 2, sum(1 for x in E1["H2"] if x["q"] == q))
        for R in cls:
            mine.add((q, R))
            eu, f, a = sw_verdict(R, q)
            if eu != pi1(R, q):
                h2_pi1_vs_sw += 1
            if eu and f != 1:
                h2_psi_not1 += 1
            p = prod_h2.get((q, R))
            if p is None or p["euler"] != eu:
                h2_mis += 1
            elif eu and {int(kk): Fraction(v) for kk, v in p["D"].items()} != D_of(a, q):
                h2_mis += 1
    print("H2 class counts (mine, bracelets-2, producer):", counts)
    print("H2 same class set as producer:", mine == set(prod_h2.keys()),
          "| SW(mine) vs Pi1 disagreements:", h2_pi1_vs_sw, "| Euler with psi != 1:", h2_psi_not1,
          "| verdict/D mismatches vs producer:", h2_mis)
    # --- brute force on a random sample (own seed), n <= 600
    rng = random.Random(seed)
    allR = sorted(mine)
    samp = rng.sample(allR, 120)
    bad = 0
    for (q, R) in samp:
        c = brute_c(R, q, 600)
        off = any(c[n] != 0 for n in range(1, 601) if q % n)
        eu, f, a = sw_verdict(R, q)
        if eu == off:
            bad += 1
        if eu and any(c[d] != D_of(a, q).get(d, 0) for d in divs(q)):
            bad += 1
    print("brute force sample (seed", seed, "): 120 sets, n <= 600, disagreements with SW verdict / D:", bad)
    # --- q = 5 formula 1/2(1+3*5^-s)zeta + 1/2 L(s,(./5)), n <= 600, from explicit points
    c5 = brute_c((0, 1), 5, 600)
    leg = {0: 0, 1: 1, 2: -1, 3: -1, 4: 1}
    # a = c * 1 ; rebuild a from c and compare with the formula coefficients
    a5 = [sum(c5[d] for d in PDIV(n)) + c5[n] if n else 0 for n in range(601)]
    ok5 = all(a5[n] == Fraction(1, 2) * (1 + 3 * (n % 5 == 0)) + Fraction(leg[n % 5], 2) for n in range(1, 601))
    print("q=5 corrected H0 formula holds n<=600:", ok5)
