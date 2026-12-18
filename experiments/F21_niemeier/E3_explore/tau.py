# tau(n) for n < M via Delta = q * prod (1 - q^n)^24 (python-flint, exact); writes tau_primes.json {p: tau(p)}
import json, sys, flint
M = int(sys.argv[1]); out = sys.argv[2]
c = [0] * M; k = 0
while True:                                   # Euler pentagonal: prod(1-q^n) = sum (-1)^k q^{k(3k-1)/2}, k in Z
    a = k * (3 * k - 1) // 2; b = k * (3 * k + 1) // 2
    if a >= M: break
    c[a] += (-1) ** k
    if k and b < M: c[b] += (-1) ** k
    k += 1
eta = flint.fmpz_poly(c); d = eta.pow_trunc(24, M - 1)
tau = [0] + [int(d[n - 1]) for n in range(1, M)]
assert tau[1:7] == [1, -24, 252, -1472, 4830, -6048] and tau[11] == 534612 and tau[23] == 18643272
sieve = bytearray([1]) * M; sieve[0] = sieve[1] = 0
for i in range(2, int(M ** .5) + 1):
    if sieve[i]: sieve[i*i::i] = bytearray(len(sieve[i*i::i]))
P = [p for p in range(2, M) if sieve[p]]
assert all(tau[p] ** 2 <= 4 * p ** 11 for p in P)      # Deligne
assert all(tau[m * n] == tau[m] * tau[n] for m, n in [(2, 3), (3, 5), (5, 7), (4, 9)])
json.dump({p: tau[p] for p in P}, open(out, "w")); print(len(P), "primes; tau(1999) =", tau[1999])
