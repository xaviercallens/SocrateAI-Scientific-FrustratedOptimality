#!/usr/bin/env python3
"""Independent V2 multi-core Arb/Acb (python-flint) verifier for F42 dyadic Bohr-torus certificates.

Independent algorithmic design from check_cert42.py:
  - Uses factored prime-character evaluation in complex ball arithmetic (`flint.acb`):
      exp(-i <K_n, c>) = prod_{j : K_{n,j} > 0} (exp(-i * pi * cn_j / 2^D))^{K_{n,j}}
    reducing 527 transcendental evaluations per leaf to 6 `acb.exp_pi_i` calls + 41 prime-power balls,
    while remaining 100% in rigorous Arb/Acb ball arithmetic (no uncontrolled floats in the certifying bound).
  - Verifies exact dyadic partition of [0, 2*pi]^d (Kraft sum == 1, prefix-free, and exact subcube cover).
  - Recomputes CsCl and ZnS lattice shells on Z^3, geometric unit-cube tail beyond N, non-smooth remainder NS(s1),
    and MVT strip variation E(s1, s2).
  - Evaluates all leaves in parallel across CPU cores via multiprocessing.Pool.
"""
import datetime
from fractions import Fraction
import hashlib
import json
import math
import multiprocessing as mp_proc
import os
import sys
import time
from flint import acb, arb, ctx

REPO = "/home/antigravity/v2_verify/repo"
sys.path.insert(0, os.path.join(REPO, "repro"))
from torus_partition_check import is_partition


def sieve_primes(m: int) -> list[int]:
    return [p for p in range(2, m + 1) if all(p % q != 0 for q in range(2, int(math.isqrt(p)) + 1))]


def compute_shells_cscl_zns(mat: str, N: int) -> list[int]:
    """Independent shell summation on Z^3 up to norm N."""
    coefs = [0] * (N + 1)
    lim = int(math.isqrt(N))
    if mat == "cscl":
        lim_ev = lim // 2
        for u in range(-lim_ev, lim_ev + 1):
            u2 = 4 * u * u
            for v in range(-lim_ev, lim_ev + 1):
                uv2 = u2 + 4 * v * v
                if uv2 > N:
                    continue
                for w in range(-lim_ev, lim_ev + 1):
                    n = uv2 + 4 * w * w
                    if 0 < n <= N:
                        coefs[n] += 1
        for x in range(-lim - 1, lim + 2):
            if x % 2 == 0:
                continue
            x2 = x * x
            if x2 > N:
                continue
            for y in range(-lim - 1, lim + 2):
                if y % 2 == 0:
                    continue
                xy2 = x2 + y * y
                if xy2 > N:
                    continue
                for z in range(-lim - 1, lim + 2):
                    if z % 2 == 0:
                        continue
                    n = xy2 + z * z
                    if 0 < n <= N:
                        coefs[n] -= 1
    elif mat == "zns":
        lim_ev = lim // 2
        for u in range(-lim_ev, lim_ev + 1):
            u2 = 4 * u * u
            for v in range(-lim_ev, lim_ev + 1):
                uv2 = u2 + 4 * v * v
                if uv2 > N:
                    continue
                for w in range(-lim_ev, lim_ev + 1):
                    if (u + v + w) & 1:
                        continue
                    n = uv2 + 4 * w * w
                    if 0 < n <= N:
                        coefs[n] += 1
        for u in range(-lim, lim + 1):
            x = 2 * u + 1
            x2 = x * x
            if x2 > N:
                continue
            for v in range(-lim, lim + 1):
                y = 2 * v + 1
                xy2 = x2 + y * y
                if xy2 > N:
                    continue
                for w in range(-lim, lim + 1):
                    if (u + v + w) & 1:
                        continue
                    z = 2 * w + 1
                    n = xy2 + z * z
                    if 0 < n <= N:
                        coefs[n] -= 1
    else:
        raise ValueError(f"Unknown material: {mat}")
    return coefs


_G_DIM = 0
_G_MAX_EXP = None
_G_NZ = None
_G_W = None
_G_WABS = None
_G_SLACK = None


def _init_worker(dim: int, max_exp: list[int], nz_list, w_strs, slack_str: str):
    global _G_DIM, _G_MAX_EXP, _G_NZ, _G_W, _G_WABS, _G_SLACK
    ctx.prec = 96
    _G_DIM = dim
    _G_MAX_EXP = max_exp
    _G_NZ = nz_list
    _G_W = [arb(s) for s in w_strs]
    _G_WABS = [wi.abs_upper() for wi in _G_W]
    _G_SLACK = arb(slack_str)


def _check_leaf_chunk(leaves_chunk):
    ctx.prec = 96
    d = _G_DIM
    max_exp = _G_MAX_EXP
    nz_list = _G_NZ
    w = _G_W
    wabs = _G_WABS
    slack = _G_SLACK
    pi = arb.pi()
    m_terms = len(w)
    neg_i = acb(0, -1)

    n1 = 0
    n2 = 0
    worst = None
    for path in leaves_chunk:
        D = len(path)
        one = 1 << D
        cn = [one] * d
        hn = [one] * d
        for e in path:
            j, side = e >> 1, e & 1
            hn[j] >>= 1
            cn[j] = cn[j] + hn[j] if side else cn[j] - hn[j]
        inv = arb(2) ** (-D)
        ipi = inv * pi

        # Precompute prime-power complex balls p_pow[j][k] = exp(-i * pi * cn[j] * 2^{-D} * k)
        p_pow = []
        for j in range(d):
            me = max_exp[j]
            cs1, sn1 = (arb(cn[j]) * inv).cos_pi(), (arb(cn[j]) * inv).sin_pi()
            u1 = acb(cs1, -sn1)
            arr = [acb(1), u1]
            cur = u1
            for _ in range(2, me + 1):
                cur = cur * u1
                arr.append(cur)
            p_pow.append(arr)

        zc = acb(0)
        var = arb(0)
        quad = arb(0)
        wz_arr = [None] * m_terms
        for i in range(m_terms):
            nz = nz_list[i]
            zi = acb(1)
            kh_int = 0
            for j, k in nz:
                zi = zi * p_pow[j][k]
                kh_int += k * hn[j]
            wzi = zi * w[i]
            wz_arr[i] = wzi
            zc += wzi
            khp = arb(kh_int) * ipi
            wabi = wabs[i]
            var += wabi * khp
            quad += wabi * khp * khp

        lb1 = abs(zc) - var
        diff1 = lb1 - slack
        if diff1.lower() > 0:
            n1 += 1
            if worst is None or diff1.lower() < worst.lower():
                worst = diff1
            continue

        re = zc.real
        im = zc.imag
        phi = Fraction(math.atan2(float(im.mid()), float(re.mid()))).limit_denominator(10**12)
        P = arb(phi.numerator) / arb(phi.denominator)
        emip = acb(P.cos(), -P.sin())

        # S_j = sum_{i} K_{i,j} * w_i * z_i => dZ/dtheta_j = -i * S_j
        S = [acb(0) for _ in range(d)]
        for i in range(m_terms):
            wzi = wz_arr[i]
            for j, k in nz_list[i]:
                S[j] += wzi * k
        lin = arb(0)
        for j in range(d):
            proj_grad_j = (emip * (neg_i * S[j])).real
            lin += proj_grad_j.abs_upper() * arb(hn[j]) * ipi

        lb2 = (emip * zc).real - lin - quad / 2
        diff2 = lb2 - slack
        if diff2.lower() > 0:
            n2 += 1
            if worst is None or diff2.lower() < worst.lower():
                worst = diff2
        else:
            return (False, n1, n2, diff2.str(10))
    return (True, n1, n2, worst.str(10) if worst is not None else "None")


def verify_strip(mat: str, cert_path: str, s1_str: str, s2_str: str, n_workers: int):
    t0 = time.time()
    ctx.prec = 200
    with open(cert_path, "rb") as fbin:
        raw_bytes = fbin.read()
    sha = hashlib.sha256(raw_bytes).hexdigest()
    cert = json.loads(raw_bytes)
    M, N = cert["M"], cert["N"]
    pr = sieve_primes(M)
    d = len(pr)
    assert cert["material"] == mat and cert["dim"] == d and cert["primes"] == pr
    assert cert.get("smooth") is True and cert.get("o2") is True

    leaves = [tuple(l) for l in cert["leaves"]]
    kraft = sum(Fraction(1, 1 << len(l)) for l in leaves)
    srt = sorted(leaves)
    prefix_free = all(srt[i + 1][: len(srt[i])] != srt[i] for i in range(len(srt) - 1))
    part_ok = is_partition(leaves, d)
    if not (kraft == 1 and prefix_free and part_ok):
        raise RuntimeError(f"Partition check failed on {cert_path}")

    s1 = Fraction(s1_str)
    s2 = Fraction(s2_str)
    assert Fraction(3, 2) < s1 < s2
    ctx.prec = 96
    S1 = arb(s1.numerator) / arb(s1.denominator)
    SM = arb((s1 + s2).numerator) / arb((2 * (s1 + s2).denominator))
    HW = arb((s2 - s1).numerator) / arb((2 * (s2 - s1).denominator))

    R = arb(N).sqrt()
    H = arb(3).sqrt() / 2
    tail_val = (R / (R - H)) ** (2 * S1) * 4 * arb.pi() * (R - H) ** (3 - 2 * S1) / (2 * S1 - 3)

    a = compute_shells_cscl_zns(mat, N)
    nz_list = []
    w_list = []
    max_exp = [0] * d
    slack = tail_val
    for n in range(1, N + 1):
        an = a[n]
        if an == 0:
            continue
        m = n
        exps = []
        for j, p in enumerate(pr):
            c = 0
            while m % p == 0:
                c += 1
                m //= p
            if c:
                exps.append((j, c))
        if m == 1:
            for j, c in exps:
                if c > max_exp[j]:
                    max_exp[j] = c
            nz_list.append(exps)
            w_list.append(an * (arb(n) ** (-SM)))
            slack += abs(an) * (arb(n) ** (-S1)) * arb(n).log() * HW
        else:
            slack += abs(an) * (arb(n) ** (-S1))

    w_strs = [wi.str(40) for wi in w_list]
    slack_str = slack.str(40)

    chunk_size = max(500, (len(leaves) + n_workers * 8 - 1) // (n_workers * 8))
    chunks = [leaves[i : i + chunk_size] for i in range(0, len(leaves), chunk_size)]

    with mp_proc.Pool(
        processes=n_workers,
        initializer=_init_worker,
        initargs=(d, max_exp, nz_list, w_strs, slack_str),
    ) as pool:
        results = pool.map(_check_leaf_chunk, chunks)

    ok_all = all(r[0] for r in results)
    n1_tot = sum(r[1] for r in results)
    n2_tot = sum(r[2] for r in results)
    worst_ball = None
    for r in results:
        if not r[0]:
            b = arb(r[3])
            if worst_ball is None or b.lower() < worst_ball.lower():
                worst_ball = b
        elif ok_all and r[3] != "None":
            b = arb(r[3])
            if worst_ball is None or b.lower() < worst_ball.lower():
                worst_ball = b
    dt = time.time() - t0
    print(
        f"V2_ACB {mat} [{s1_str},{s2_str}] sha256={sha} M={M} N={N} terms={len(w_list)} "
        f"slack={slack.str(7)} leaves={len(leaves)} first_order={n1_tot} second_order={n2_tot} "
        f"certified={ok_all} worst_lower_bound={worst_ball.str(8) if worst_ball is not None else None} elapsed={dt:.1f}s",
        flush=True,
    )
    return ok_all


def main():
    certs_dir = sys.argv[1]
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    n_workers = max(1, os.cpu_count() or 2)
    print(
        f"=== V2 INDEPENDENT FACTORED-CHARACTER ACB/ARB VERIFIER "
        f"(workers={n_workers}, UTC={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}) ===",
        flush=True,
    )

    strips = []
    if mode in ("all", "cscl_hi"):
        for k in [10, 9, 8, 7, 6, 5, 4]:
            strips.append(("cscl", f"{2.310+0.005*k:.3f}", f"{2.315+0.005*k:.3f}", f"{2.3125+0.005*k:.4f}"))
    if mode in ("all", "cscl_lo"):
        for k in [3, 2, 1, 0]:
            strips.append(("cscl", f"{2.310+0.005*k:.3f}", f"{2.315+0.005*k:.3f}", f"{2.3125+0.005*k:.4f}"))
    if mode in ("cscl_lo1", "cscl_lo1_zns"):
        for k in [3, 2]:
            strips.append(("cscl", f"{2.310+0.005*k:.3f}", f"{2.315+0.005*k:.3f}", f"{2.3125+0.005*k:.4f}"))
    if mode == "cscl_lo2":
        for k in [1, 0]:
            strips.append(("cscl", f"{2.310+0.005*k:.3f}", f"{2.315+0.005*k:.3f}", f"{2.3125+0.005*k:.4f}"))
    if mode in ("all", "zns", "cscl_lo1_zns"):
        for k in [7, 6, 5, 4, 3, 2, 1, 0]:
            strips.append(("zns", f"{2.170+0.005*k:.3f}", f"{2.175+0.005*k:.3f}", f"{2.1725+0.005*k:.4f}"))

    for mat, s1s, s2s, mid in strips:
        p = os.path.join(certs_dir, f"cert_{mat}_{mid}.json")
        if not os.path.exists(p):
            print(f"V2_ACB {mat} [{s1s},{s2s}] mid={mid}: NO_CERTIFICATE_EMITTED", flush=True)
            continue
        verify_strip(mat, p, s1s, s2s, n_workers)


if __name__ == "__main__":
    main()
