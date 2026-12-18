"""F21 verifier, check 2: the formula theta_h = E12 + (24h - K) Delta and a_h(n), exact integer arithmetic.
Verifier's own code (no import from the repo). Writes tau(1..NT) to <out.json> for the other verifier scripts.
Usage: python3 -I v1_theta.py <tau_out.json>
"""
import sys, json
from fractions import Fraction as Fr

NT = 3000
# ---- tau(n): Delta = q * prod (1-q^n)^24.  If P = prod(1-q^n)^24 = sum c(m) q^m, then q P'/P = -24 sum sigma(k) q^k,
# so m c(m) = -24 sum_{k=1..m} sigma1(k) c(m-k).  tau(n) = c(n-1).
def sigma_pow(n: int, e: int) -> int:
    return sum(d ** e for d in range(1, n + 1) if n % d == 0)
S1 = [0] + [sigma_pow(k, 1) for k in range(1, NT + 1)]
c = [1] + [0] * NT
for m in range(1, NT):
    acc = 0
    for k in range(1, m + 1):
        acc += S1[k] * c[m - k]
    q, r = divmod(-24 * acc, m)
    assert r == 0
    c[m] = q
TAU = [0] + c[:NT]                      # TAU[n] = tau(n), n = 1..NT
assert TAU[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]
# independent sanity: multiplicativity and Deligne bound |tau(p)| <= 2 p^(11/2) on the whole table
assert all(TAU[a] * TAU[b] == TAU[a * b] for a, b in ((2, 3), (3, 5), (7, 11), (16, 27), (25, 49), (2, 1499)))
isprime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))
assert all(TAU[p] ** 2 <= 4 * p ** 11 for p in range(2, NT + 1) if isprime(p))
# bound used by the producer's tail: |tau(n)| <= 2 n^6
assert all(abs(TAU[n]) <= 2 * n ** 6 for n in range(1, NT + 1))
print("tau table ok (recursion; tau(2..7), multiplicativity samples, Deligne at all primes <=", NT, ", |tau(n)| <= 2n^6)")

K = Fr(65520, 691)
S11 = [0] + [sigma_pow(n, 11) for n in range(1, NT + 1)]
def a(h: int, n: int) -> Fr:
    """coefficient of q^n in E12 + (24h - K) Delta, E12 = 1 + K sum sigma11(n) q^n."""
    return K * S11[n] + (24 * h - K) * TAU[n]

# E12 normalisation: -2k/B_k with k = 12, B_12 = -691/2730  ->  24*2730/691 = 65520/691
assert Fr(-24, 1) / Fr(-691, 2730) == K
HS = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]
# the 23 root systems (rank 24, all components with the same Coxeter number) + Leech; h(A_n)=n+1, h(D_n)=2n-2, E6:12, E7:18, E8:30
ROOTS = ["D24", "D16 E8", "E8 E8 E8", "A24", "D12 D12", "A17 E7", "D10 E7 E7", "A15 D9", "D8 D8 D8", "A12 A12",
         "A11 D7 E6", "E6 E6 E6 E6", "A9 A9 D6", "D6 D6 D6 D6", "A8 A8 A8", "A7 A7 D5 D5", "A6 A6 A6 A6",
         "A5 A5 A5 A5 D4", "D4 D4 D4 D4 D4 D4", "A4 " * 6, "A3 " * 8, "A2 " * 12, "A1 " * 24]
def cox(c: str) -> int:
    t, n = c[0], int(c[1:]); return n + 1 if t == "A" else 2 * n - 2 if t == "D" else {6: 12, 7: 18, 8: 30}[n]
def nroots(c: str) -> int:
    t, n = c[0], int(c[1:]); return n * (n + 1) if t == "A" else 2 * n * (n - 1) if t == "D" else {6: 72, 7: 126, 8: 240}[n]
hs_found = [0]
for R in ROOTS:
    comps = R.split()
    assert sum(int(x[1:]) for x in comps) == 24
    hh = {cox(x) for x in comps}; assert len(hh) == 1
    h = hh.pop(); assert sum(nroots(x) for x in comps) == 24 * h      # number of roots = rank * h = 24 h
    hs_found.append(h)
assert len(hs_found) == 24 and sorted(set(hs_found)) == HS
print("24 Niemeier lattices, 19 distinct Coxeter numbers, #roots = 24h for each root system: ok")

# ---- series helpers (truncated integer power series in a variable u, list index = exponent)
def mul(A, B, T):
    C = [0] * T
    for i, x in enumerate(A):
        if x:
            for j, y in enumerate(B):
                if i + j >= T: break
                if y: C[i + j] += x * y
    return C
def power(A, e, T):
    R = [1] + [0] * (T - 1)
    while e:
        if e & 1: R = mul(R, A, T)
        A = mul(A, A, T); e >>= 1
    return R

NQ = 12                                                    # compare coefficients of q^0..q^NQ
# (a) E8^3: theta = E4^3
E4 = [1] + [240 * sigma_pow(n, 3) for n in range(1, NQ + 1)]
E4c = power(E4, 3, NQ + 1)
assert E4c[:3] == [1, 720, 179280]
assert all(a(30, n) == E4c[n] for n in range(1, NQ + 1)); print("h=30 (E8^3 = E4^3: 1 + 720q + 179280q^2 + ...): a_30(n) matches for n <=", NQ)
# (b) Leech: E4^3 - 720 Delta; literature values 196560, 16773120, 398034000
assert all(a(0, n) == E4c[n] - 720 * TAU[n] for n in range(1, NQ + 1))
assert [a(0, n) for n in (1, 2, 3, 4)] == [0, 196560, 16773120, 398034000]; print("h=0 (Leech: 0, 196560, 16773120, 398034000): ok")
# (c) D24+ (h = 46): theta = (th3^24 + th4^24 + th2^24)/2 in u^{|x|^2}, q = u^2
T = 2 * NQ + 2
th3 = [0] * T; th4 = [0] * T; psi = [0] * T               # th2 = u^{1/4} * psi, psi = sum_n u^{n(n+1)}
n = 0
while n * n < T:
    th3[n * n] += 1 if n == 0 else 2; th4[n * n] += (1 if n == 0 else 2) * (-1) ** n; n += 1
n = 0
while n * (n + 1) < T:
    psi[n * (n + 1)] += 2; n += 1
t3, t4, ps = power(th3, 24, T), power(th4, 24, T), power(psi, 24, T)
d24 = [(t3[e] + t4[e] + (ps[e - 6] if e >= 6 else 0)) for e in range(T)]      # th2^24 = u^6 psi^24
assert all(x % 2 == 0 for x in d24) and all(d24[e] == 0 for e in range(1, T, 2))
assert d24[2] // 2 == 1104 == 24 * 46
assert all(a(46, n) == d24[2 * n] // 2 for n in range(1, NQ + 1)); print("h=46 (D24+ from theta constants, 1104 roots): a_46(n) matches for n <=", NQ)
# (d) Niemeier D12^2 (h = 22), glue code {(0,0), (s,v), (v,s), (c,c)} of D12*/D12 x D12*/D12:
#     theta = th_0^2 + 2 th_s th_v + th_c^2, th_0 = (th3^12 + th4^12)/2, th_v = (th3^12 - th4^12)/2, th_s = th_c = th2^12/2,
#     th2^12 = u^3 psi^12.  (D12+ x D12+ itself is an odd lattice, not a Niemeier lattice.)
u3, u4, up = power(th3, 12, T), power(th4, 12, T), power(psi, 12, T)
t0 = [(x + y) // 2 for x, y in zip(u3, u4)]; tv = [(x - y) // 2 for x, y in zip(u3, u4)]
ts = [(up[e - 3] // 2 if e >= 3 else 0) for e in range(T)]
assert all((x + y) % 2 == 0 for x, y in zip(u3, u4)) and all(x % 2 == 0 for x in up)
d12sq = [x + 2 * y + z for x, y, z in zip(mul(t0, t0, T), mul(ts, tv, T), mul(ts, ts, T))]
assert all(d12sq[e] == 0 for e in range(1, T, 2)) and d12sq[2] == 24 * 22
assert all(a(22, n) == d12sq[2 * n] for n in range(1, NQ + 1)); print("h=22 (Niemeier D12^2 from its glue code, 528 roots): a_22(n) matches for n <=", NQ)
# (e) A1^24 glued by the binary Golay code (h = 2): sum_w A_w * th_{A1+glue}^w * th_{A1}^{24-w},
#     A1 = sqrt2 Z: th0 = sum u^{2n^2}; coset: sum u^{2(n+1/2)^2} = u^{1/2} * phi, phi = sum u^{2n^2+2n}
th0 = [0] * T; phi = [0] * T
n = 0
while 2 * n * n < T:
    th0[2 * n * n] += 1 if n == 0 else 2; n += 1
n = 0
while 2 * n * n + 2 * n < T:
    phi[2 * n * n + 2 * n] += 2; n += 1
gol = [0] * T
for wt, A in ((0, 1), (8, 759), (12, 2576), (16, 759), (24, 1)):
    term = mul(power(phi, wt, T), power(th0, 24 - wt, T), T)
    sh = wt // 2
    for e in range(T - sh): gol[e + sh] += A * term[e]
assert gol[2] == 48 and all(gol[e] == 0 for e in range(1, T, 2))
assert all(a(2, n) == gol[2 * n] for n in range(1, NQ + 1)); print("h=2 (A1^24 + Golay glue, 48 roots): a_2(n) matches for n <=", NQ)

# ---- non-negativity and integrality for all 19 h, n <= NT (numerical; the proof is 'vector counts')
bad = [(h, n) for h in HS for n in range(1, NT + 1) if a(h, n).denominator != 1 or a(h, n) < 0 or (n == 1 and a(h, 1) != 24 * h)]
print("a_h(n) integer >= 0 for all 19 h and n <=", NT, ":", not bad)
# analytic backup, independent of lattices: a_h(n) >= K sigma11(n) - |24h-K| d(n) n^5.5 > 0 for all n >= 2 when ...
worst = min((float(K * S11[n]) / (abs(24 * 46 - float(K)) * sigma_pow(n, 0) * n ** 5.5), n) for n in range(2, 200))
print("min over 2<=n<200 of K sigma11(n) / (|24*46-K| d(n) n^5.5) =", worst, "(>1 means the Eisenstein part dominates for h=46 already at that n)")
assert not bad
json.dump(TAU, open(sys.argv[1], "w"))
print("ALL THETA CHECKS PASS")
