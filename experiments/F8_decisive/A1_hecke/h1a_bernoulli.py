"""H1a check (exact rationals + Arb).  Run:
  taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I h1a_bernoulli.py

E_k = 1 + A_k * sum sigma_{k-1}(n) q^n with A_k = -2k/B_k.
theta_L = E_k is possible only if A_k (= N_2, number of norm-2 vectors) is an integer.

Checks
 (a) exact: A_k for k = 4, 8, ..., KMAX (k = 0 mod 4); integer exactly for k in {4, 8}.
 (b) Arb: the analytic bound used in the proof, 0 < A_k < (2 pi)^k / (k-1)!  (from
     |B_k| = 2 k! zeta(k)/(2 pi)^k and zeta(k) > 1), and (2 pi)^20/19! < 1.
Controls: positive (k = 4, 8 must give the integers 240, 480); negative (k = 12, 16 must be
flagged non-integer).  The script exits non-zero if any check fails.
"""
import sys
from flint import fmpq, fmpz, arb, ctx

ctx.prec = 1024  # A_k = bound/zeta(k) and zeta(k)-1 ~ 2^-k: need prec > KMAX
KMAX = 400
ok = True
rows = []
for k in range(4, KMAX + 1, 4):
    B = fmpq.bernoulli(k)
    A = fmpq(-2 * k) / B
    is_int = A.q == 1
    # Arb bound (b): A_k < (2pi)^k/(k-1)!
    bound = (2 * arb.pi()) ** k / arb.fac_ui(k - 1)
    Aarb = arb(A.p) / arb(A.q)
    b_ok = bool(Aarb < bound) and bool(Aarb > 0)
    if not b_ok:
        ok = False
    if k >= 20 and not bool(Aarb < 1):
        ok = False
    rows.append((k, A, is_int, Aarb, bound))
    if k <= 24:
        print(f"k={k:3d}  B_k={B}  A_k=-2k/B_k={A}  ~{Aarb.mid().str(8)}  integer={is_int}  "
              f"(2pi)^k/(k-1)!={bound.mid().str(5)}  bound_holds={b_ok}")

ints = [k for (k, A, i, _, _) in rows if i]
print("k (multiple of 4, <= %d) with A_k integer:" % KMAX, ints)
# positive control
pc = rows[0][1] == 240 and rows[1][1] == 480
# negative control
nc = (not rows[2][2]) and (not rows[3][2])
r20 = (2 * arb.pi()) ** 20 / arb.fac_ui(19)
print("(2pi)^20/19! =", r20.str(10), " < 1:", bool(r20 < 1))
print("ratio step (2pi)/k < 1 for k >= 7 (monotone decrease of (2pi)^k/(k-1)!): trivial since 2pi < 7")
# 691 and 3617 primality (for the explicit k = 12, 16 cases; only non-integrality is needed)
print("691 prime:", fmpz(691).is_prime(), " 3617 prime:", fmpz(3617).is_prime())
print("65520 mod 691 =", 65520 % 691, "; 16320 mod 3617 =", 16320 % 3617)
print("POSITIVE CONTROL (k=4,8 -> 240,480):", "PASS" if pc else "FAIL")
print("NEGATIVE CONTROL (k=12,16 non-integer):", "PASS" if nc else "FAIL")
print("ALL CHECKS:", "PASS" if (ok and pc and nc and ints == [4, 8] and bool(r20 < 1)) else "FAIL")
sys.exit(0 if (ok and pc and nc and ints == [4, 8]) else 1)
