"""Lemma P2 (Tier C + B): for sigma >= SIG_L and all theta, |ell_2(sigma,theta)| >= ell_2(sigma,pi) = A(sigma).

Proof sketch (full proof in CERTIFICATE.md). With y = 2^-sigma, -ell_2 = sum_k c_k (y e^{i theta})^k, c_k > 0.
Put theta = pi + phi, f(phi) = |ell_2|^2. Then
  f(phi) - f(0) = 4 sum_{j<k} (-1)^{j+k+1} c_j c_k y^{j+k} sin^2((k-j)phi/2)
               >= 4 sin^2(phi/2) * y^3 * B(y),
  B(y) = c_1 c_2 - sum_{j<k, k-j even} (k-j)^2 c_j c_k y^{j+k-3}
(odd k-j terms are >= 0, keep only (1,2); even k-j terms bounded with sin^2(d x) <= d^2 sin^2 x).
B(y) is non-increasing in y (every subtracted term has non-negative powers of y and positive coefficients),
so B(y_max) > 0 proves the lemma for all y <= y_max, i.e. all sigma >= SIG_L.
Tail k > K: c_k y^k <= rho^k / k with rho = (1 + 2^11 + 2*2^5.5) y; the pairs with k > K contribute at most
  m_2 * sum_{k>K} k rho^k <= m_2 (K+1) rho^{K+1} / (1-rho)^2,  m_2 = sum_j c_j y^j = -log g_2(y).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import common as C
ctx.prec = 256
K = 60
CK = C.ckp(2, -24, K)              # k*c_k, exact integers
assert all(CK[k] > 0 for k in range(1, K + 1))


def B_lower(sig):
    y = arb(2) ** (-arb(sig))
    c = [None] + [arb(CK[k]) / k for k in range(1, K + 1)]
    S = arb(0)
    for j in range(1, K + 1):
        for k in range(j + 2, K + 1, 2):
            S += (k - j) ** 2 * c[j] * c[k] * y ** (j + k - 3)
    rho = (1 + arb(2) ** 11 + 2 * arb(2) ** arb("5.5")) * y
    assert rho < 1
    m2 = -C.g_p(2, -24, y).log()
    tail = m2 * (K + 1) * rho ** (K + 1) / ((1 - rho) ** 2 * y ** 3)
    return c[1] * c[2] - S - tail


def sampled_min(sig, n=20000):
    """Tier X control: min over a theta grid of |ell_2| vs A(sigma), plain floats."""
    import cmath, math
    y = 2.0 ** (-float(sig))
    def l2(th):
        x = y * cmath.exp(1j * th)
        return cmath.log((1 - x) * (1 - 2048 * x) / (1 + 24 * x + 2048 * x * x))
    vals = [(abs(l2(2 * math.pi * i / n)), 2 * math.pi * i / n) for i in range(n)]
    m = min(vals)
    return m[0], m[1], abs(l2(math.pi))


if __name__ == "__main__":
    out = []
    print(f"K = {K}; B(y)/1 lower bound at y = 2^-sigma (must be > 0)")
    for sig in ["11.5", "12", "12.5", "12.6", "12.8", "12.9"]:
        b = B_lower(sig)
        ok = bool(b > 0)
        mn, th, a = sampled_min(sig)
        print(f"sigma = {sig:6s}  B >= {b.str(10)}  certified>0: {ok}   [Tier X: min_grid|ell2| = {mn:.10f} at theta = {th:.4f}; |ell2(pi)| = {a:.10f}]", flush=True)
        out.append({"sigma": sig, "B_lower": b.str(15), "certified": ok, "tierX_grid_min": mn, "tierX_argmin": th, "tierX_A": a})
    json.dump({"lemma": "|ell_2(sigma,theta)| >= ell_2(sigma,pi) for all theta, all sigma >= sigma_listed if certified",
               "K": K, "prec": 256, "rows": out}, open("lemma_min_pi.json", "w"), indent=1)
