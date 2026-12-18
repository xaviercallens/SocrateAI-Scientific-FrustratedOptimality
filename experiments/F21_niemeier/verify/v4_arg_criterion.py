"""F21 verifier, note N1: an argument criterion for w_h < 0 (h >= 4) that the producer did not use (verifier's, NOT certified:
mpmath floats; a hand proof is in VERIFY.md).  For Re s = sigma > 12,
   G(s) = prod_p (1 - a_p p^-s)(1 - b_p p^-s) / ((1 - p^-s)(1 - p^(11-s))),  |a_p| = |b_p| = p^(11/2)  (Deligne),
so a continuous argument Theta(s) of G satisfies
   |Theta| <= A(sigma) := sum_p [ arcsin(p^(11-sigma)) + arcsin(p^-sigma) + 2 arcsin(p^(11/2-sigma)) ],
A is decreasing, and A(sigma0) < pi  =>  G(s) is not a negative real for Re s >= sigma0  =>  Z_h(s) != 0 there for every h
with w_h < 0 (h >= 4).  sum_p arcsin(p^-x) = sum_j c_j P((2j+1) x), P = prime zeta, c_j = binom(2j, j) / (4^j (2j+1)).
Usage: python3 -I v4_arg_criterion.py
"""
from mpmath import mp, mpf, primezeta, binomial, pi, asin, nstr
mp.dps = 30
def S(x, J=80):
    return sum(binomial(2 * j, j) / (mpf(4) ** j * (2 * j + 1)) * primezeta((2 * j + 1) * x) for j in range(J))
def A(sig): return S(sig - 11) + S(sig) + 2 * S(sig - mpf(11) / 2)
# self-test of S against a direct sum over primes (x = 2: tail of the direct sum < 1e-6 beyond 1e6)
from mpmath import mpf as _m
sv = bytearray([1]) * 1000001; sv[0] = sv[1] = 0
for i in range(2, 1001):
    if sv[i]: sv[i * i::i] = bytearray(len(sv[i * i::i]))
direct = sum(asin(mpf(p) ** -2) for p in range(2, 1000001) if sv[p])
print("self-test: S(2) =", nstr(S(mpf(2)), 12), " direct sum over p < 1e6 =", nstr(direct, 12))
assert abs(S(mpf(2)) - direct) < mpf("1e-6")
first = None
for k in range(1, 201):
    sig = 12 + mpf(k) / 1000
    if A(sig) < pi: first = k; break
print("A(12 + k/1000) < pi first at k =", first, "->  sigma_A =", 12 + first / 1000,
      "; A there =", nstr(A(12 + mpf(first) / 1000), 10), "; A at k-1 =", nstr(A(12 + mpf(first - 1) / 1000), 10), "; pi =", nstr(pi, 10))
for sg in ("12.0005", "12.01", "12.03", "12.05", "12.083", "12.1", "12.25", "12.45", "12.6", "13"):
    print(f"  A({sg}) = {nstr(A(mpf(sg)), 8)}")
