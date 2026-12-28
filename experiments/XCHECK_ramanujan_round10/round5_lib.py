#!/usr/bin/env python3
"""Shared exact helpers for the round-5 experiments (H61-H73). Python integers and Fractions only.

Nothing here is evidence by itself. Each experiment script h61.py .. h73.py imports this module,
runs in one process and prints exactly one JSON line.
"""
from __future__ import annotations

import json
import time
from fractions import Fraction
from math import isqrt


def emit(hid: str, ok: bool, rng: str, cases: int, controls_failed: int, controls_total: int,
         t0: float, detail: dict) -> None:
    """Print the single JSON line required by program.md.

    "controls_failed" counts the perturbed statements that are FALSE, as required
    (wanted: controls_failed == controls_total)."""
    print(json.dumps({"id": hid, "ok": bool(ok), "range": rng, "cases": int(cases),
                      "controls_failed": int(controls_failed), "controls_total": int(controls_total),
                      "seconds": round(time.time() - t0, 1), "detail": detail}, sort_keys=True))


def kmul(a: list[int], b: list[int], n: int) -> list[int]:
    """Product of two integer power series modulo x^n, by Kronecker substitution (exact)."""
    a = a[:n]
    b = b[:n]
    ma = max((abs(x) for x in a), default=0)
    mb = max((abs(x) for x in b), default=0)
    if ma == 0 or mb == 0:
        return [0] * n
    bits = (ma * mb * min(len(a), len(b))).bit_length() + 2
    w = (bits + 7) // 8
    base = 1 << (8 * w)
    half = base >> 1

    def pack(c: list[int]) -> int:
        raw = b"".join((x + half).to_bytes(w, "little") for x in c)
        return int.from_bytes(raw, "little") - half * (((1 << (8 * w * len(c))) - 1) // (base - 1))

    m = len(a) + len(b) - 1
    prod = pack(a) * pack(b) + half * (((1 << (8 * w * m)) - 1) // (base - 1))
    raw = prod.to_bytes(w * m, "little")
    res = [int.from_bytes(raw[i * w:(i + 1) * w], "little") - half for i in range(min(m, n))]
    res += [0] * (n - len(res))
    return res


def smul(a: list[int], b: list[int], n: int) -> list[int]:
    """Schoolbook product modulo x^n (used as an independent check of kmul on small sizes)."""
    c = [0] * n
    for i, x in enumerate(a[:n]):
        if x:
            for j, y in enumerate(b[:n - i]):
                if y:
                    c[i + j] += x * y
    return c


def sinv(a: list[int], n: int) -> list[int]:
    """Inverse of an integer power series with constant term 1, modulo x^n."""
    assert a[0] == 1
    r = [0] * n
    r[0] = 1
    la = len(a)
    for k in range(1, n):
        s = 0
        for j in range(1, min(k, la - 1) + 1):
            aj = a[j]
            if aj:
                s += aj * r[k - j]
        r[k] = -s
    return r


def sinv_newton(a: list[int], n: int) -> list[int]:
    """Inverse by Newton iteration with kmul (constant term 1)."""
    assert a[0] == 1
    r = [1]
    m = 1
    while m < n:
        m = min(2 * m, n)
        t = kmul(a, r, m)
        t = [-x for x in t]
        t[0] += 2
        r = kmul(r, t, m)
    return r


def spow(a: list[int], e: int, n: int) -> list[int]:
    """a^e modulo x^n for e >= 0."""
    r = [1] + [0] * (n - 1)
    base = (a + [0] * n)[:n]
    while e:
        if e & 1:
            r = kmul(r, base, n)
        e >>= 1
        if e:
            base = kmul(base, base, n)
    return r


def euler_series(n: int) -> list[int]:
    """prod_{k>=1} (1 - x^k) modulo x^n (pentagonal numbers)."""
    r = [0] * n
    k = 0
    while True:
        e1 = k * (3 * k - 1) // 2
        e2 = k * (3 * k + 1) // 2
        if e1 >= n:
            break
        sgn = -1 if k & 1 else 1
        r[e1] += sgn
        if k and e2 < n:
            r[e2] += sgn
        k += 1
    return r


def jacobi_series(n: int) -> list[int]:
    """prod (1 - x^k)^3 = sum_{k>=0} (-1)^k (2k+1) x^(k(k+1)/2) modulo x^n."""
    r = [0] * n
    k = 0
    while k * (k + 1) // 2 < n:
        r[k * (k + 1) // 2] += (-1) ** k * (2 * k + 1)
        k += 1
    return r


def eta_power(e: int, n: int) -> list[int]:
    """prod (1 - x^k)^e modulo x^n, e >= 0, from Euler's and Jacobi's series."""
    q, r = divmod(e, 3)
    out = spow(jacobi_series(n), q, n)
    if r:
        out = kmul(out, spow(euler_series(n), r, n), n)
    return out


def tau_list(n: int) -> list[int]:
    """[0, tau(1), ..., tau(n)]."""
    return [0] + eta_power(24, n)


def sigma_list(k: int, n: int) -> list[int]:
    """[0, sigma_k(1), ..., sigma_k(n)]."""
    s = [0] * (n + 1)
    for d in range(1, n + 1):
        dk = d ** k
        for m in range(d, n + 1, d):
            s[m] += dk
    return s


def primes_upto(n: int) -> list[int]:
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(n + 1) if sieve[i]]


def bernoulli(n: int) -> list[Fraction]:
    """[B_0, ..., B_n] with B_1 = -1/2."""
    b = [Fraction(0)] * (n + 1)
    b[0] = Fraction(1)
    comb = [1]
    for m in range(1, n + 1):
        comb = [1] + [comb[i] + comb[i + 1] for i in range(len(comb) - 1)] + [1]  # row m
        nxt = [1] + [comb[i] + comb[i + 1] for i in range(len(comb) - 1)] + [1]   # row m+1
        b[m] = -sum(Fraction(nxt[j]) * b[j] for j in range(m)) / (m + 1)
    return b


def golay_code() -> list[int]:
    """The 4096 words of the extended binary Golay code as 24-bit integers.

    Cyclic [23,12] code with generator polynomial x^11 + x^10 + x^6 + x^5 + x^4 + x^2 + 1,
    extended by an overall parity bit (bit 23)."""
    g = (1 << 11) | (1 << 10) | (1 << 6) | (1 << 5) | (1 << 4) | (1 << 2) | 1
    rows = [g << i for i in range(12)]
    words = [0]
    for r in rows:
        words += [w ^ r for w in words]
    out = []
    for w in words:
        if bin(w).count("1") & 1:
            w |= 1 << 23
        out.append(w)
    return out


def rank_int(mat: list[list[int]]) -> int:
    """Rank over Q of an integer matrix (fraction-free elimination)."""
    m = [row[:] for row in mat]
    rows = len(m)
    cols = len(m[0]) if rows else 0
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if m[i][c]:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        for i in range(r + 1, rows):
            if m[i][c]:
                f, p = m[i][c], m[r][c]
                m[i] = [p * x - f * y for x, y in zip(m[i], m[r])]
        r += 1
        if r == rows:
            break
    return r


def rank_mod(mat: list[list[int]], p: int) -> int:
    """Rank modulo a prime p."""
    m = [[x % p for x in row] for row in mat]
    rows = len(m)
    cols = len(m[0]) if rows else 0
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if m[i][c]:
                piv = i
                break
        if piv is None:
            continue
        m[r], m[piv] = m[piv], m[r]
        inv = pow(m[r][c], -1, p)
        m[r] = [x * inv % p for x in m[r]]
        for i in range(rows):
            if i != r and m[i][c]:
                f = m[i][c]
                m[i] = [(x - f * y) % p for x, y in zip(m[i], m[r])]
        r += 1
        if r == rows:
            break
    return r


if __name__ == "__main__":
    # self-test of the helpers (not an experiment)
    t = tau_list(30)
    assert t[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744], t[1:8]
    a = [1, 2, -3, 4, 5]
    b = [7, -1, 0, 2]
    assert kmul(a, b, 8) == smul(a, b, 8)
    assert kmul(sinv(a, 12), a, 12) == [1] + [0] * 11
    assert sinv_newton(a, 12) == sinv(a, 12)
    bb = bernoulli(12)
    assert bb[12] == Fraction(-691, 2730) and bb[2] == Fraction(1, 6)
    ws = golay_code()
    dist = {}
    for w in ws:
        dist[bin(w).count("1")] = dist.get(bin(w).count("1"), 0) + 1
    assert dist == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}, dist
    assert rank_int([[1, 2], [2, 4]]) == 1 and rank_mod([[1, 2], [2, 5]], 7) == 2
    print("round5_lib self-test ok")
