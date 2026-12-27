"""Shared exact tools of round 10 (H110 to H143): lattice sums with periodic charges, depleted lattices, stackings.

Everything is exact (Python integers and fractions) or certified (the rational intervals RI of round6_lib). No floating point
enters a decision; floats appear only in the "display" entries of the JSON details.

Facts used (each elementary):
  (T1) tail of a power series with 0 <= c(n) <= C n, 0 < q < 1: sum_{n > N} c(n) q^n <= C (N+1) q^(N+1) / (1-q)^2.
  (T2) lattice points in a ball: for a coset K of (mZ)^3 and R >= c := m sqrt(3)/2, the cubes of side m centred at the points
       of K with |v| <= R cover the ball of radius R - c and lie in the ball of radius R + c, so
       (4 pi/3)(R - c)^3 / m^3 <= #{v in K: |v| <= R} <= (4 pi/3)(R + c)^3 / m^3.
  (T3) partial summation: if W(x) = sum_{n <= x} w(n) with w >= 0, then sum_{n > N} w(n) n^(-s) = int_N^oo s x^(-s-1) (W(x) - W(N)) dx.
       With (T2), W(x) between D (4 pi/3)(sqrt x -+ c)^3, and int_N^oo s x^(a-s-1) dx = s N^(a-s)/(s-a), this gives the two bounds
       of tail3().
  (T4) stackings: |rho_k - [m | k]| <= 1, so the terms with k > K of sum_k (rho_k - [m | k]) x^(k^2) are at most x^((K+1)^2)/(1-x).
"""
from __future__ import annotations

from fractions import Fraction as F
from math import isqrt

from round5_lib import kmul, spow
from round6_lib import RI, exp_iv, logn, pi_iv

# ---------------------------------------------------------------- power series


def theta3(n: int) -> list:
    """sum_{k in Z} q^(k^2) modulo q^n."""
    a = [0] * n
    a[0] = 1
    k = 1
    while k * k < n:
        a[k * k] = 2
        k += 1
    return a


def theta4(n: int) -> list:
    """sum_{k in Z} (-1)^k q^(k^2) modulo q^n."""
    a = theta3(n)
    k = 1
    while k * k < n:
        if k % 2:
            a[k * k] = -2
        k += 1
    return a


def dil(a: list, k: int, n: int) -> list:
    """a(q^k) modulo q^n."""
    b = [0] * n
    for i, v in enumerate(a):
        if i * k >= n:
            break
        b[i * k] = v
    return b


def mul(a: list, b: list, n: int) -> list:
    return kmul(a, b, n)


def r_list(d: int, n: int) -> list:
    """[r_d(0), ..., r_d(n-1)]: numbers of representations as a sum of d squares."""
    return spow(theta3(n), d, n)


def chi3(d: int) -> int:
    return (0, 1, -1)[d % 3]


def chi4(d: int) -> int:
    return (0, 1, 0, -1)[d % 4]


def ra_list(n: int) -> list:
    """[r_A(0), ..., r_A(n-1)], r_A(k) = #{(a, b): a^2 + ab + b^2 = k}, by enumeration (not by the divisor formula)."""
    r = [0] * n
    m = isqrt(4 * n // 3) + 2
    for a in range(-m, m + 1):
        for b in range(-m, m + 1):
            k = a * a + a * b + b * b
            if k < n:
                r[k] += 1
    return r


def divisor_twist(chi, n: int) -> list:
    """[0, s(1), ..., s(n-1)] with s(k) = sum_{d | k} chi(d)."""
    s = [0] * n
    for d in range(1, n):
        c = chi(d)
        if c:
            for k in range(d, n, d):
                s[k] += c
    return s


def sigma_k(k: int, n: int) -> list:
    s = [0] * n
    for d in range(1, n):
        dk = d ** k
        for m in range(d, n, d):
            s[m] += dk
    return s


def at(a: list, num: int, den: int = 1):
    """a(num/den), 0 when num/den is not an integer or is out of range (the caller keeps num/den in range)."""
    if num % den:
        return 0
    return a[num // den]


def odd_part(n: int) -> tuple:
    k = 0
    while n % 2 == 0:
        n //= 2
        k += 1
    return k, n


# ---------------------------------------------------------------- enumeration


def ball3(nmax: int):
    """All (x, y, z, n) in Z^3 with n = x^2 + y^2 + z^2 <= nmax."""
    m = isqrt(nmax)
    for x in range(-m, m + 1):
        rx = nmax - x * x
        my = isqrt(rx)
        for y in range(-my, my + 1):
            ry = rx - y * y
            mz = isqrt(ry)
            for z in range(-mz, mz + 1):
                yield x, y, z, x * x + y * y + z * z


def ball2(nmax: int):
    m = isqrt(nmax)
    for x in range(-m, m + 1):
        my = isqrt(nmax - x * x)
        for y in range(-my, my + 1):
            yield x, y, x * x + y * y


def ballA(nmax: int):
    """All (a, b, n) with n = a^2 + ab + b^2 <= nmax."""
    m = isqrt(4 * nmax // 3) + 2
    for a in range(-m, m + 1):
        for b in range(-m, m + 1):
            n = a * a + a * b + b * b
            if n <= nmax:
                yield a, b, n


# ---------------------------------------------------------------- certified Dirichlet sums


def npow(n: int, s: F) -> RI:
    """n^(-s)."""
    return exp_iv(-(RI.of(s) * logn(n)))


def npow_table(nmax: int, s: F) -> list:
    """[None, 1^(-s), ..., nmax^(-s)] as intervals; primes by exp/log, the others by multiplication."""
    spf = list(range(nmax + 1))
    for i in range(2, isqrt(nmax) + 1):
        if spf[i] == i:
            for j in range(i * i, nmax + 1, i):
                if spf[j] == j:
                    spf[j] = i
    t = [None, RI.of(1)] + [None] * (nmax - 1)
    for n in range(2, nmax + 1):
        p = spf[n]
        t[n] = npow(n, s) if p == n else t[p] * t[n // p]
    return t


SQRT3_UP = F(17321, 10000)
assert SQRT3_UP * SQRT3_UP > 3


def tail3(s: F, root: int, m: int, dens_lo: F, dens_hi: F, w_lo_at: F, w_hi_at: F) -> RI:
    """Enclosure of sum_{n > N} w(n) n^(-s), N = root^2, for a weight w(n) = sum over v in Z^3, |v|^2 = n, of a class weight that
    depends on v modulo m and lies between two class weights of mean dens_lo and dens_hi (means over the m^3 classes);
    w_lo_at, w_hi_at are the exact sums of the two class weights over |v|^2 <= N. See (T2), (T3)."""
    n = root * root
    c = SQRT3_UP * m / 2
    assert root > c and s > F(3, 2)
    ns = npow(n, s)                                    # N^(-s)
    k = pi_iv() * F(4, 3)
    main = ns * (F(root ** 3) * s / (s - F(3, 2)))
    t1 = ns * (3 * c * n * s / (s - 1))
    t2 = ns * (3 * c * c * root * s / (s - F(1, 2)))
    t3 = ns * (c ** 3)
    up = k * (main + t1 + t2 + t3) * dens_hi - ns * w_hi_at
    lo = k * (main - t1 + t2 - t3) * dens_lo - ns * w_lo_at
    lo_v = max(lo.lo, 0)
    return RI(lo_v, max(up.hi, lo_v))


def atan_iv(t: RI, terms: int = 2) -> RI:
    """arctan on an interval inside (0, 1): alternating series, consecutive partial sums bracket the value."""
    def part(x: RI, k: int) -> RI:
        s = RI.of(0)
        p = x
        x2 = x * x
        for j in range(k):
            s = s + p * F((-1) ** j, 2 * j + 1)
            p = p * x2
        return s
    lo_pt, hi_pt = RI(t.lo, t.lo), RI(t.hi, t.hi)
    return RI(part(lo_pt, 2 * terms).lo, part(hi_pt, 2 * terms - 1).hi)


# ---------------------------------------------------------------- exact values of power series at a rational point


def series_at(c: list, q: F, cbound: int) -> tuple:
    """(lo, hi) fractions enclosing sum_n c(n) q^n, given the coefficients c(0..N) and 0 <= c(n) <= cbound * n beyond N. (T1)"""
    n = len(c) - 1
    a, b = q.numerator, q.denominator
    acc = c[n]
    bp = 1
    for i in range(n - 1, -1, -1):                     # acc = sum_{j >= i} c(j) a^(j-i) b^(n-j)
        bp *= b
        acc = acc * a + c[i] * bp
    lo = F(acc, b ** n)
    tail = cbound * (n + 1) * q ** (n + 1) / (1 - q) ** 2
    return lo, lo + tail


def terms_needed(q: F, digits: int, cbound: int = 6) -> int:
    """Least N (multiple of 50) with cbound (N+1) q^(N+1)/(1-q)^2 < 10^-digits."""
    n = 50
    while cbound * (n + 1) * q ** (n + 1) / (1 - q) ** 2 >= F(1, 10 ** digits):
        n += 50
    return n


def theta_at(p: F, e: int, digits: int = 60) -> tuple:
    """(lo, hi) enclosing sum_{k in Z} p^(e k^2)."""
    s = F(1)
    k = 1
    q = p ** e
    while True:
        t = q ** (k * k)
        s += 2 * t
        k += 1
        nxt = q ** (k * k)
        if 2 * nxt / (1 - q) < F(1, 10 ** digits):
            return s, s + 2 * nxt / (1 - q)


# ---------------------------------------------------------------- stackings


def autocorr(s: tuple) -> tuple:
    """(c_0, ..., c_(L-1)), c_k = #{i: s_(i+k) = s_i} (indices modulo L)."""
    n = len(s)
    return tuple(sum(1 for i in range(n) if s[i] == s[(i + k) % n]) for k in range(n))


def rgs_words(letters: int, length: int):
    """Words of the given length up to renaming of the letters (restricted growth strings), at most `letters` letters."""
    w = [0] * length

    def rec(i: int, top: int):
        if i == length:
            yield tuple(w)
            return
        for a in range(min(top + 1, letters - 1) + 1):
            w[i] = a
            yield from rec(i + 1, max(top, a))
    if length:
        yield from rec(1, 0)


class Gauss:
    """x^(k^2), 1 <= k <= K, as integers over the common denominator den = b^(K^2) (x = a/b); tail = x^((K+1)^2)/(1-x)."""

    def __init__(self, x: F, digits: int = 40):
        self.x = x
        k = 2
        while x ** ((k + 1) ** 2) / (1 - x) >= F(1, 10 ** digits):
            k += 1
        self.K = k
        a, b = x.numerator, x.denominator
        self.den = b ** (k * k)
        self.pw = [0] + [a ** (j * j) * b ** (k * k - j * j) for j in range(1, k + 1)]
        self.tail = x ** ((k + 1) ** 2) / (1 - x)
        self._res = {}

    def residues(self, period: int) -> list:
        """G_r = sum of x^(k^2) over 1 <= k <= K, k = r mod period (numerators over den)."""
        if period not in self._res:
            g = [0] * period
            for j in range(1, self.K + 1):
                g[j % period] += self.pw[j]
            self._res[period] = g
        return self._res[period]

    def dsum(self, ac: tuple, m: int) -> tuple:
        """(lo, hi) fractions enclosing D = sum_{k >= 1} (rho_k - [m | k]) x^(k^2), rho_k = ac[k mod L]/L. (T4)"""
        length = len(ac)
        g = self.residues(length)
        h = self.residues(m)[0]
        num = sum(ac[r] * g[r] for r in range(length)) - length * h
        mid = F(num, length * self.den)
        return mid - self.tail, mid + self.tail

    def rsum(self, ac: tuple) -> tuple:
        """(lo, hi) enclosing sum_{k >= 1} rho_k x^(k^2)."""
        length = len(ac)
        g = self.residues(length)
        mid = F(sum(ac[r] * g[r] for r in range(length)), length * self.den)
        return mid, mid + self.tail


def is_rep(s: tuple, base: tuple) -> bool:
    """s is a repetition of a word with the same autocorrelation as base repeated (same length condition)."""
    n, b = len(s), len(base)
    return n % b == 0 and autocorr(s) == autocorr(base * (n // b))


def steps_word(signs: str) -> tuple:
    """Word over {0, 1, 2} from a string of steps: '+' is A -> B -> C -> A, '-' the reverse. The word must close."""
    s = [0]
    for ch in signs:
        s.append((s[-1] + (1 if ch == "+" else -1)) % 3)
    assert s[-1] == s[0], "the step string does not close"
    return tuple(s[:-1])


def hexagonality(s: tuple) -> F:
    n = len(s)
    return F(sum(1 for i in range(n) if s[i - 1] == s[(i + 1) % n]), n)


# ---------------------------------------------------------------- E8 by enumeration


def e8_shell_sums(mmax: int) -> dict:
    """Shell sums over E8 = D8 u (D8 + (1/2)^8), by enumeration in doubled coordinates d = 2x (all even or all odd, sum = 0 mod 4).
    Index m = |x|^2 / 2 = sum d_i^2 / 8, 1 <= m <= mmax. Returns lists (index m) of: the number of vectors; the sum of the character
    +1 on D8, -1 on the other coset; of (-1)^(x_1 + x_2); of (-1)^(2 x_1).
    The last six coordinates are tabulated by (sum of squares, sum mod 4); the first two are enumerated one by one."""
    top = 8 * mmax
    out = {k: [0] * (mmax + 1) for k in ("count", "d8", "root", "first")}
    lim = isqrt(top)
    for par in (0, 1):
        vals = [d for d in range(-lim, lim + 1) if d % 2 == par]
        tab = {(0, 0): 1}
        for _ in range(6):
            new = {}
            for (q, s), c in tab.items():
                for d in vals:
                    q2 = q + d * d
                    if q2 <= top:
                        key = (q2, (s + d) % 4)
                        new[key] = new.get(key, 0) + c
            tab = new
        for d1 in vals:
            for d2 in vals:
                q0 = d1 * d1 + d2 * d2
                if q0 > top:
                    continue
                root = -1 if ((d1 + d2) // 2) % 2 else 1
                first = -1 if d1 % 2 else 1
                need = (-(d1 + d2)) % 4
                for (q, s), c in tab.items():
                    if s == need and (q0 + q) % 8 == 0 and 0 < q0 + q <= top:
                        m = (q0 + q) // 8
                        out["count"][m] += c
                        out["d8"][m] += c if par == 0 else -c
                        out["root"][m] += c * root
                        out["first"][m] += c * first
    return out


# ---------------------------------------------------------------- zeta and L(., chi_-4) on the real axis (as in h101.py)

_PAIRS = [(8, 12)]
_KL = 3000


def zeta_iv(s: F) -> RI:
    from round6_lib import zeta_and_deriv
    return zeta_and_deriv(RI.of(s), _PAIRS)[0]


def lchi4_iv(s: F) -> RI:
    """L(s, chi_-4) = sum_k ((4k+1)^-s - (4k+3)^-s): partial sum to K plus the tail T = a_0 - a_1 + ..., a_j = (4K+1+2j)^-s positive,
    decreasing and convex, so a_0/2 <= T <= a_0/2 + (a_0 - a_1)/2."""
    lo = RI.of(0)
    for k in range(_KL):
        lo = lo + (npow(4 * k + 1, s) - npow(4 * k + 3, s))
    a, a1 = npow(4 * _KL + 1, s), npow(4 * _KL + 3, s)
    half = RI.of(F(1, 2))
    low = lo + a * half
    upp = low + (a - a1) * half
    return RI(low.lo, upp.hi)


def ratio_coeffs(num: list, den: list, n: int) -> list:
    """First n Taylor coefficients of num(y)/den(y) (lists of integer coefficients, den[0] != 0)."""
    c = []
    for i in range(n):
        v = F(num[i] if i < len(num) else 0) - sum(den[j] * c[i - j] for j in range(1, min(i, len(den) - 1) + 1))
        c.append(v / den[0])
    return c


# ---------------------------------------------------------------- stackings with m equivalent registries


def autocorr_classes(letters: int, lmax: int, lmin: int = 1) -> dict:
    """{autocorrelation tuple: one word}, over all words of length lmin..lmax with at most `letters` letters (up to renaming)."""
    out = {}
    for length in range(lmin, lmax + 1):
        for w in rgs_words(letters, length):
            out.setdefault(autocorr(w), w)
    return out


def cycle_ac(m: int, length: int):
    """Autocorrelation of the repetition of the m-cycle, or None when m does not divide the length."""
    if length % m:
        return None
    return tuple(length if k % m == 0 else 0 for k in range(length))


def stack_scan(m: int, classes: dict, xs: list, mod: int = None, digits: int = 40) -> dict:
    """For every autocorrelation class and every x: bounds of D = sum_k (rho_k - [mod | k]) x^(k^2) (mod defaults to m).
    Returns {"neg": classes with D < 0 certified somewhere, "undecided": classes other than the m-cycle whose lower bound is not > 0
    somewhere, "equal": number of classes of the m-cycle (D = 0 identically when mod = m), "minratio": for each x the least lower bound
    of D among the other classes}."""
    mod = mod or m
    neg, undecided, minlo = [], [], {}
    equal = [ac for ac in classes if ac == cycle_ac(mod, len(ac))]
    others = [ac for ac in classes if ac != cycle_ac(mod, len(ac))]
    for x in xs:
        g = Gauss(x, digits)
        best = None
        for ac in others:
            lo, hi = g.dsum(ac, mod)
            if hi < 0:
                neg.append((classes[ac], str(x)))
            elif lo <= 0:
                undecided.append((classes[ac], str(x)))
            if best is None or lo < best[0]:
                best = (lo, classes[ac])
        minlo[x] = best
    return {"neg": neg, "undecided": undecided, "equal": len(equal), "others": len(others), "minlo": minlo}


# ---------------------------------------------------------------- depleted lattices


def hnf_sublattices(m: int) -> list:
    """Bases ((a, 0), (b, d)), a d = m, 0 <= b < a: the sigma(m) sublattices of index m of a rank-2 lattice (Hermite normal form)."""
    return [((a, 0), (b, m // a)) for a in range(1, m + 1) if m % a == 0 for b in range(a)]


def sublattice_series(basis: tuple, form, nmax: int) -> list:
    """c(n) = number of points i u + j v of norm n <= nmax, for the norm form(X, Y) (positive definite, form(X, Y) >= (X^2 + Y^2)/2)."""
    (a, _), (b, d) = basis
    c = [0] * (nmax + 1)
    jm = isqrt(2 * nmax) // d + 2
    for j in range(-jm, jm + 1):
        y = j * d
        im = (isqrt(2 * nmax) + abs(j * b)) // a + 2
        for i in range(-im, im + 1):
            n = form(i * a + j * b, y)
            if n <= nmax:
                c[n] += 1
    return c


def depleted_pair_counts(basis: tuple, form, nmax: int) -> list:
    """Per-point pair counts of (lattice minus the sublattice): for each remaining class, the number of remaining points at norm n,
    averaged over the m - 1 classes. By brute force on coordinates (membership test in the sublattice)."""
    (a, _), (b, d) = basis
    m = a * d

    def in_sub(x: int, y: int) -> bool:
        if y % d:
            return False
        return (x - (y // d) * b) % a == 0
    reps = []
    r = isqrt(2 * nmax) + 2
    seen = set()
    for x in range(0, m + 1):
        for y in range(0, m + 1):
            key = (y % d, (x - (y // d) * b) % a) if True else None
            # class of (x, y) modulo the sublattice: reduce y by multiples of d (using v), then x by multiples of a
            if key not in seen:
                seen.add(key)
                reps.append((x, y))
    assert len(reps) == m
    out = [0] * (nmax + 1)
    for (x0, y0) in reps:
        if in_sub(x0, y0):
            continue
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                n = form(dx, dy)
                if n <= nmax and not in_sub(x0 + dx, y0 + dy):
                    out[n] += 1
    return [F(v, m - 1) for v in out]
