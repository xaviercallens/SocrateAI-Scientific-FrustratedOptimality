"""Upper bound sigma_up (H3c family): certify Z(s) != 0 for sigma_up <= Re s <= 13.412 (Theorem dom covers >= 13.412).

Exclusion principle (Lemma E in CERTIFICATE.md): for sigma > 12, if min_theta |ell_2(sigma,theta)| > M(sigma)
then G(sigma+it) != 1 for every t, hence Z(sigma+it) != 0. M(sigma) = sum_{p>=3} -log g_p(p^-sigma) is
non-increasing in sigma (positive coefficients), so on [a,b] it suffices that (lower bound of min|ell_2| over
sigma in [a,b]) > M(a).

Methods (one per autoresearch iteration):
  tri   : min|ell_2| >= c_1 y - sum_{k>=2} c_k y^k = 2 c_1 y - m_2(y)          (no angle information)
  cover : min|ell_2| by covering theta in [0, pi] with Arb balls (symmetry ell_2(-theta) = conj ell_2(theta))
  lemma : min|ell_2| = A(sigma) = ell_2(sigma, pi) by Lemma P2 (valid for sigma >= 12.8, lemma_min_pi.py)
Usage: python -I upper_bound.py METHOD [sigma_test ...]
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, acb, ctx
import common as C
ctx.prec = 256
SIG_TOP = arb("13.412")
SIG_LEMMA = arb("12.8")
C1 = arb(C.ckp(2, -24, 1)[1])          # c_1 = 1 + 2^11 + 24 = 2073


def ball(a, b):
    return arb(a).union(arb(b))


def Mupper(a):
    return C.M_of(arb(a)).upper()


def min_l2_tri(S):
    y = arb(2) ** (-S)
    m2 = -C.g_p(2, -24, y).log()
    return 2 * C1 * y - m2


def min_l2_cover(S, target, maxdepth=40):
    """Return True if |ell_2(S, theta)| > target for all theta in [0, pi] (target: arb upper bound)."""
    pi = arb.pi()
    stack = [(arb(0), pi, 0)]
    n = 0
    while stack:
        lo, hi, d = stack.pop()
        n += 1
        T = lo.union(hi)
        v = abs(C.ell(2, -24, S, T))
        if v > target:
            continue
        if d >= maxdepth or n > 20000:
            return False
        mid = (lo + hi) / 2
        mid = arb(mid.mid())
        stack.append((lo, mid, d + 1)); stack.append((mid, hi, d + 1))
    return True


def pred(method, a, b):
    S = ball(a, b)
    Mt = arb(Mupper(a))
    if method == "tri":
        return bool(min_l2_tri(S) > Mt)
    if method == "cover":
        return min_l2_cover(S, Mt)
    if method == "lemma":
        assert arb(a) >= SIG_LEMMA
        return bool(C.A_of(S) > Mt)
    raise ValueError(method)


def cover_sigma(method, lo, maxboxes=3000):
    """Cover [lo, 13.412] by consecutive sigma-intervals [a, a+d] on which pred holds (marching, d adaptive).
    Returns (ok, nboxes)."""
    a = arb(lo)
    d = arb("1e-3")
    n = 0
    while a < SIG_TOP:
        b = a + d
        if b > SIG_TOP:
            b = SIG_TOP
        n += 1
        if n > maxboxes:
            return False, n
        if pred(method, a, b):
            a = b
            d = d * 2
        else:
            d = d / 4
            if d < arb("1e-40"):
                return False, n
    return True, n


def search(method, fail, okv, tol):
    """Bisection for the smallest certified sigma_up in (fail, okv]."""
    fail, okv = arb(fail), arb(okv)
    while (okv - fail) > arb(tol):
        m = arb(((fail + okv) / 2).mid())
        ok, n = cover_sigma(method, m, maxboxes=400)
        if ok:
            okv = m
        else:
            fail = m
    return okv


def root_bracket(lo, hi, tol):
    """Certified sign bisection of h = A - M: returns (s_neg, s_pos) with h(s_neg) < 0 < h(s_pos)."""
    lo, hi = arb(lo), arb(hi)
    assert C.h_of(lo) < 0 and C.h_of(hi) > 0
    while (hi - lo) > arb(tol):
        m = arb(((lo + hi) / 2).mid())
        v = C.h_of(m)
        if v < 0:
            lo = m
        elif v > 0:
            hi = m
        else:
            break   # sign not decided: enclosure width reached
    return lo, hi


if __name__ == "__main__":
    method = sys.argv[1]
    t0 = time.time()
    res = {"method": method}
    # controls: exclusion must succeed at 13.412 (positive) and fail at 12.7 (negative)
    for sc, expect in (("13.412", True), ("12.7", False)):
        a = arb(sc)
        got = pred(method, a, a + arb("1e-30")) if not (method == "lemma" and a < SIG_LEMMA) else False
        print(f"control sigma = {sc}: exclusion {'succeeds' if got else 'fails'} (expected {'success' if expect else 'failure'})", flush=True)
        res[f"control_{sc}"] = got
        assert got == expect, "CONTROL FAILED"
    if method == "lemma":
        sneg, spos = root_bracket("12.8", "13.412", "1e-30")
        print(f"h(sigma) < 0 at {sneg.str(35, radius=False)};  h > 0 at {spos.str(35, radius=False)}", flush=True)
        res["h_neg_at"] = sneg.str(40, radius=False); res["h_pos_at"] = spos.str(40, radius=False)
        sup = spos
    else:
        sup = search(method, "12.7", "13.412", "1e-6")
    ok, n = cover_sigma(method, sup)
    assert ok
    print(f"method {method}: certified no zero for {sup.str(30, radius=False)} <= Re s <= 13.412 ({n} sigma-boxes)  [{time.time()-t0:.1f}s]")
    res["sigma_up"] = sup.str(40, radius=False)
    res["sigma_up_upper"] = arb(sup.upper()).str(40, radius=False)
    res["nboxes"] = n
    json.dump(res, open(f"upper_{method}.json", "w"), indent=1)
