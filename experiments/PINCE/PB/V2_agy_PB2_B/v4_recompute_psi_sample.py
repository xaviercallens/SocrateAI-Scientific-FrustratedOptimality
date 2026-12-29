"""Step 4: Independently recompute 500 random Psi_a entries (fixed seed = 2026122901) plus a = 0 and
a = (q - 1) / 2 = 1667572 at 160-bit Arb precision, and verify ball overlap against the table at
D:\\xdev\\optfrust-pb2b-run\\table (READ-ONLY).
Uses at most 4 worker processes at BELOW_NORMAL_PRIORITY_CLASS. Does NOT import pb2_stageB.py."""
import ctypes
import json
import math
import multiprocessing as mp
import os
import random
import sys
import time
from flint import arb, acb, ctx

TABLE_DIR = r"D:\xdev\optfrust-pb2b-run\table"
OUT_JSON = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\V2_agy_PB2_B\v4_psi_sample_results.json"
Q = 3 * 5 * 11 * 17 * 29 * 41  # 3335145
HALF = (Q - 1) // 2            # 1667572
CHUNK = 20000
SEED = 2026122901
PREC = 160
GLN = 20
T0 = 2.0 ** -16
SIGMA_STR = "1.855"
JOBS = 4

BELOW_NORMAL_PRIORITY_CLASS = 0x00004000


def set_below_normal():
    if os.name == "nt":
        try:
            handle = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.kernel32.SetPriorityClass(handle, BELOW_NORMAL_PRIORITY_CLASS)
        except Exception:
            pass


def build_nodes():
    ctx.prec = PREC
    s = acb(arb(SIGMA_STR))
    U = arb(repr(float(160 * 4 * Q * Q / math.pi)))
    gl = [arb.legendre_p_root(GLN, k, weight=True) for k in range(GLN)]
    u1 = 1 / arb(T0)
    nodes = []
    nseg = 0
    while u1 < U:
        u2 = u1 * 2 if (u1 * 2) < U else U
        h = (u2 - u1) / 2
        m = (u2 + u1) / 2
        for xk, wk in gl:
            u = m + h * xk
            nodes.append((1 / acb(u), h * wk * acb(u) ** (-(s + 1))))
        u1 = u2
        nseg += 1
    assert nseg == 36 and len(nodes) == 720
    return nodes


def read_table_entries(a_list):
    """Read only the requested a indices from D:\\xdev\\optfrust-pb2b-run\\table (READ-ONLY)."""
    by_chunk = {}
    for a in a_list:
        c0 = (a // CHUNK) * CHUNK
        by_chunk.setdefault(c0, set()).add(a)
    found = {}
    for c0, targets in sorted(by_chunk.items()):
        path = os.path.join(TABLE_DIR, f"psi_{c0:08d}.txt")
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                sp = line.find(" ")
                a = int(line[:sp])
                if a in targets:
                    rest = line[sp + 1:].strip()
                    k = rest.index("]") + 1
                    found[a] = (rest[:k].strip(), rest[k:].strip())
                    if len(found) == len(a_list):
                        break
    assert len(found) == len(a_list), f"Missing entries: {len(a_list) - len(found)}"
    return found


def worker_eval(a_subset):
    set_below_normal()
    ctx.prec = PREC
    I = acb(0, 1)
    nodes = build_nodes()
    out = []
    for a in a_subset:
        acc = acb(0)
        for t, w in nodes:
            th = acb(0).modular_theta(1 + acb(2 * a) / Q + I * t)
            acc += w * th[2] ** 3
        out.append((a, acc.real.str(40, radius=True), acc.imag.str(40, radius=True)))
    return out


def main():
    set_below_normal()
    t0_wall = time.time()
    rng = random.Random(SEED)
    rand_as = sorted(rng.sample(range(1, HALF), 500))
    all_as = [0] + rand_as + [HALF]
    assert len(all_as) == 502 and len(set(all_as)) == 502

    print(f"Recomputing {len(all_as)} Psi_a entries (seed={SEED}, prec={PREC}, jobs={JOBS})...", flush=True)
    table_raw = read_table_entries(all_as)

    # Split into JOBS slices
    slices = [all_as[i::JOBS] for i in range(JOBS)]
    with mp.get_context("spawn").Pool(JOBS) as pool:
        parts = pool.map(worker_eval, slices)

    recomputed = {}
    for part in parts:
        for a, re_s, im_s in part:
            recomputed[a] = (re_s, im_s)

    ctx.prec = PREC
    overlaps_ok = 0
    failures = []
    max_mid_diff = arb(0)
    max_ball_dist = arb(0)
    max_tab_rad = arb(0)
    max_my_rad = arb(0)
    worst_a = None
    special = {}

    for a in all_as:
        t_re_s, t_im_s = table_raw[a]
        m_re_s, m_im_s = recomputed[a]
        t_val = acb(arb(t_re_s), arb(t_im_s))
        m_val = acb(arb(m_re_s), arb(m_im_s))
        assert t_val.real.is_finite() and t_val.imag.is_finite()
        assert m_val.real.is_finite() and m_val.imag.is_finite()

        ov_re = bool(m_val.real.overlaps(t_val.real))
        ov_im = bool(m_val.imag.overlaps(t_val.imag))
        mid_diff = abs((m_val - t_val).mid()).upper()
        ball_dist = abs(m_val - t_val).upper()
        t_rad = max(t_val.real.rad(), t_val.imag.rad())
        m_rad = max(m_val.real.rad(), m_val.imag.rad())

        if mid_diff > max_mid_diff:
            max_mid_diff = mid_diff
            worst_a = a
        if ball_dist > max_ball_dist:
            max_ball_dist = ball_dist
        if t_rad > max_tab_rad:
            max_tab_rad = t_rad
        if m_rad > max_my_rad:
            max_my_rad = m_rad

        if ov_re and ov_im:
            overlaps_ok += 1
        else:
            failures.append({"a": a, "table": [t_re_s, t_im_s], "mine": [m_re_s, m_im_s],
                             "mid_diff": mid_diff.str(8)})

        if a in (0, HALF):
            special[str(a)] = {
                "table_re": t_re_s, "table_im": t_im_s,
                "mine_re": m_re_s, "mine_im": m_im_s,
                "overlaps_re": ov_re, "overlaps_im": ov_im,
                "mid_diff": mid_diff.str(8),
                "ball_upper_diff": ball_dist.str(8),
            }

    elapsed = round(time.time() - t0_wall, 2)
    summary = {
        "seed": SEED,
        "count_total": len(all_as),
        "count_random": 500,
        "endpoints_included": [0, HALF],
        "prec_verifier": PREC,
        "jobs": JOBS,
        "elapsed_seconds": elapsed,
        "overlaps_ok": overlaps_ok,
        "failures_count": len(failures),
        "failures": failures[:10],
        "max_mid_diff": max_mid_diff.str(8),
        "worst_a_by_mid_diff": worst_a,
        "max_ball_upper_diff": max_ball_dist.str(8),
        "max_table_rad": max_tab_rad.str(8),
        "max_verifier_rad": max_my_rad.str(8),
        "special_endpoints": special,
        "first_10_random_a": rand_as[:10],
        "last_10_random_a": rand_as[-10:],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(f"Done in {elapsed}s: overlaps_ok = {overlaps_ok}/{len(all_as)}, failures = {len(failures)}")
    print(f"max_mid_diff = {summary['max_mid_diff']} (at a={worst_a})")
    print(f"max_ball_upper_diff = {summary['max_ball_upper_diff']}")
    print(f"max_table_rad = {summary['max_table_rad']}, max_verifier_rad = {summary['max_verifier_rad']}")
    for k, v in special.items():
        print(f"Endpoint a={k}: overlaps=({v['overlaps_re']}, {v['overlaps_im']}), mid_diff={v['mid_diff']}")
    sys.exit(0 if len(failures) == 0 else 1)


if __name__ == "__main__":
    main()
