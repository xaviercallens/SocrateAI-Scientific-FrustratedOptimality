"""Iterations 4-5: closed form for -1 < c < 0 (h = 2, 3) and the per-prime lemma.
Usage: python -I it4_closed.py
Theorem B (see RESULT.md): if F(s_neg) > w > F(s_pos) [B], and Lemma PM holds at s_pos for every prime, then
  s_neg <= sigma*(L) <= s_pos.
Lemma PM(p, sigma): max_theta Re l_p(p^-sigma e^{i theta}) = l_p(-p^-sigma)  (attained at theta = pi).
 Proof device: Re l(pi+phi) - Re l(pi) = 2 sin^2(phi/2) Q(phi),
   Q(phi) = sum_k (-1)^k c_k y^k W_k(phi),  W_k = (sin(k phi/2)/sin(phi/2))^2 = k + 2 sum_{j<k} (k-j) cos(j phi), 0 <= W_k <= k^2.
 (i) small primes: Arb cover of phi in [0, pi] showing Q < 0 (series cut at K, tail <= (K+1) rho^(K+1)/(1-rho)^2, rho = (1+p^5.5)^2 y).
 (ii) p >= p0: Q <= -c_1 y + sum_{k even} k^2 c_k y^k < 0 if a * 2q/(1-q^2)^2 < b, q = p0^(11-sigma),
      a = (1+p0^-5.5)^2, b = (1-p0^-5.5)^2   (k c_k <= a p^{11k}, c_1 >= b p^11).
"""
import json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1lib import *
from fractions import Fraction as Fr

def Q_encl(p, sig, phi, K):
    y = arb(p) ** (-arb(sig))
    ck = C.ckp(p, TAU[p], K)
    cosj = [arb(1)] + [(j * phi).cos() for j in range(1, K)]
    tot = arb(0)
    pre = arb(0)      # running sum_{j=1}^{k-1} (k-j) cos(j phi), via partial sums
    ps = arb(0)       # sum_{j=1}^{k-1} cos(j phi)
    yk = arb(1)
    for k in range(1, K + 1):
        yk *= y
        W = k + 2 * pre
        term = arb(ck[k]) / k * yk * W
        tot += -term if k % 2 else term
        ps += cosj[k] if k < K else 0
        pre += ps
    rho = (1 + arb(p) ** arb("5.5")) ** 2 * y
    assert rho < 1
    tail = (K + 1) * rho ** (K + 1) / (1 - rho) ** 2
    return tot + arb(0, tail.upper())

def lemma_cover(p, sig, K=None, maxn=200000):
    """True iff Q(phi) < 0 certified on [0, pi]. Returns (ok, nboxes, max upper bound of Q seen)."""
    if K is None:
        K = 90 if p == 2 else (50 if p < 10 else 24)
    pi = arb.pi(); stack = [(arb(0), arb(pi.upper()))]; n = 0; worst = None
    while stack:
        lo, hi = stack.pop(); n += 1
        q = Q_encl(p, sig, lo.union(hi), K)
        if q < 0:
            u = float(q.upper()); worst = u if worst is None or u > worst else worst
            continue
        if n > maxn or float((hi - lo).mid()) < 1e-12:
            return False, n, None
        mid = arb(((lo + hi) / 2).mid())
        stack.append((lo, mid)); stack.append((mid, hi))
    return True, n, worst

def analytic_ok(p0, sig):
    q = arb(p0) ** (11 - arb(sig)); u = arb(p0) ** arb("-5.5")
    return bool((1 + u) ** 2 * 2 * q / (1 - q * q) ** 2 < (1 - u) ** 2)

def lemma_all(sig):
    """Lemma PM for all primes at sigma (arb). Returns dict."""
    p0 = next(p for p in PRIMES if analytic_ok(p, sig))
    out = {"sigma": arb(sig).str(40, radius=False), "p0_analytic": p0, "cover": {}}
    ok = True
    for p in PRIMES:
        if p >= p0: break
        r, n, worst = lemma_cover(p, sig)
        out["cover"][p] = dict(ok=r, boxes=n, max_Q_upper=worst)
        ok = ok and r
    out["ok"] = ok
    return out

def refine_root(w, s0):
    """Newton with Arb midpoints for F(sigma) = w; returns (s_neg, s_pos) with F(s_neg) > w > F(s_pos) certified, or None."""
    s = arb(s0)
    d = 1e-6
    Fp = (F_float(float(s.mid()) + d) - F_float(float(s.mid()) - d)) / (2 * d)
    for i in range(5):
        v = F_of(s) - w
        s = arb((s - v / Fp).mid())
        print(f"   newton {i}: |F-w| ~ {float(abs(v).upper()):.2e}", flush=True)
        if float(abs(v).upper()) < 1e-26: break
    for e in range(31, 5, -1):
        dl = arb(10) ** (-e)
        a, b = s - dl, s + dl
        if bool(F_of(a) > w) and bool(F_of(b) < w):
            return a, b, e
    return None

if __name__ == "__main__":
    t0 = time.time(); res = {}
    # --- positive control of the closed form F: Euler partial product at sigma = 20 ---
    sg = arb(20); part = arb(0); mp = arb(0)
    for p in PRIMES:
        if p > 3000: break
        part += lminus_p(p, sg); mp += m_p(p, sg)
    tail = S_of(sg) - mp                       # sum_{p>3000} m_p >= |sum_{p>3000} l_p(-y)|
    Fv = F_of(sg)
    print("control F(20): closed form", Fv.str(25), " Euler partial sum p<=3000", part.str(25), " tail bound", tail.str(5))
    assert (Fv - part).overlaps(arb(0, tail.upper())) or abs(Fv - part) <= tail.upper()
    # negative control: without the Liouville twist the 'closed form' must disagree
    bad = (sg.zeta() * (sg - 11).zeta() * Lsum(sg, NT, False) / ((2 * sg).zeta() * (2 * sg - 22).zeta())).log()
    print("negative control (no Liouville twist):", bad.str(15), " differs from Euler sum:", bool(abs(bad - part) > tail.upper() + 1e-9))
    assert abs(bad - part) > tail.upper()
    res["control_F20"] = dict(closed=Fv.str(30), euler=part.str(30))
    cases = [("h=2", c_of(2)), ("h=3", c_of(3)), ("control c=-0.99 (fictitious)", Fr(-99, 100))]
    for name, c in cases:
        w = -(arb(abs(c.numerator)) / arb(c.denominator)).log()
        wf = float(w.mid())
        sx = bisect(lambda s: F_float(s) - wf, 12.01, 40.0)
        print(f"{name}: c = {c}, w = log(1/|c|) = {w.str(20)}, float root {sx:.12f}", flush=True)
        r = refine_root(w, sx)
        if r is None:
            print("   bracket FAILED"); res[name] = None; continue
        a, b, e = r
        print(f"   F(s_neg) > w > F(s_pos) certified: s_neg = {a.str(40, radius=False)}  s_pos = {b.str(40, radius=False)}  (half-width 1e-{e})", flush=True)
        L = lemma_all(b)
        print(f"   Lemma PM at s_pos: analytic for p >= {L['p0_analytic']}; covers: " +
              ", ".join(f"p={p}: {'ok' if v['ok'] else 'FAIL'} ({v['boxes']} boxes, max Q <= {v['max_Q_upper']})" for p, v in L["cover"].items()) +
              f"  => lemma {'holds' if L['ok'] else 'FAILS'}", flush=True)
        res[name] = dict(c=str(c), s_neg=a.str(45, radius=False), s_pos=b.str(45, radius=False), halfwidth_exp=e, lemma=L)
    # negative control for the lemma: at sigma = 12.02 and p = 2 it should fail (Q(0) > 0 expected) -- reported, not assumed
    r, n, wst = lemma_cover(2, arb("12.02"), maxn=3000)
    print("negative control Lemma PM p=2 at sigma=12.02:", "holds" if r else "fails (as expected)")
    res["lemma_neg_control_12p02"] = r
    json.dump(res, open("it4_closed.json", "w"), indent=1)
    print(f"[{time.time()-t0:.0f}s]")
