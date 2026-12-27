#!/usr/bin/env python3
"""Independent exact check of lowPairs / highPairs encoding, r3(1..6), NaCl shell charges, and pair completeness."""
import itertools
import math
import sys

def nacl_coef(n: int) -> int:
    total = 0
    for x in range(-n, n + 1):
        for y in range(-n, n + 1):
            for z in range(-n, n + 1):
                if x * x + y * y + z * z == n:
                    total += 1 if (x + y + z) % 2 == 0 else -1
    return total

def r3(n: int) -> int:
    return sum(
        1
        for x, y, z in itertools.product(range(-n, n + 1), repeat=3)
        if x * x + y * y + z * z == n
    )

lowPairs = [
    (1, 6, 2, 12), (1, 6, 3, 8), (1, 6, 4, 6), (1, 6, 5, 24), (1, 6, 6, 24),
    (2, 12, 3, 8), (2, 12, 4, 6), (2, 12, 5, 24), (2, 12, 6, 24),
    (3, 8, 4, 6), (5, 24, 6, 24),
]
highPairs = [
    (3, 8, 5, 24), (3, 8, 6, 24), (4, 6, 5, 24), (4, 6, 6, 24),
]

expected_abs = {n: abs(nacl_coef(n)) for n in range(1, 7)}
expected_r3 = {n: r3(n) for n in range(1, 7)}
print("nacl_coef(1..6):", [nacl_coef(n) for n in range(1, 7)])
print("|nacl_coef(1..6)|:", [expected_abs[n] for n in range(1, 7)])
print("r3(1..6):", [expected_r3[n] for n in range(1, 7)])
assert [expected_abs[n] for n in range(1, 7)] == [6, 12, 8, 6, 24, 24]
assert expected_abs == expected_r3

all_tuples = lowPairs + highPairs
assert len(lowPairs) == 11 and len(highPairs) == 4 and len(all_tuples) == 15
assert len(set(all_tuples)) == 15, "Duplicate 4-tuples!"

seen_shell_pairs = [(n1, n2) for (n1, a1, n2, a2) in all_tuples]
expected_shell_pairs = list(itertools.combinations(range(1, 7), 2))
assert sorted(seen_shell_pairs) == expected_shell_pairs, "Shell pairs != C(6,2)!"

for (n1, a1, n2, a2) in all_tuples:
    assert 1 <= n1 < n2 <= 6
    assert a1 == expected_abs[n1] and a2 == expected_abs[n2]

for (n1, a1, n2, a2) in lowPairs:
    assert a2 * n1 <= a1 * n2
    sigma0 = math.log(a2 / a1) / math.log(n2 / n1)
    print(f"LOW  ({n1},{a1},{n2},{a2}): a2*n1={a2*n1} <= a1*n2={a1*n2}, sigma0={sigma0:.6f}")

for (n1, a1, n2, a2) in highPairs:
    assert a1**2 * n2**3 < a2**2 * n1**3
    sigma0 = math.log(a2 / a1) / math.log(n2 / n1)
    print(f"HIGH ({n1},{a1},{n2},{a2}): a1^2*n2^3={a1**2 * n2**3} < a2^2*n1^3={a2**2 * n1**3}, sigma0={sigma0:.6f}")

print("ALL_ENCODING_CHECKS_PASS")
