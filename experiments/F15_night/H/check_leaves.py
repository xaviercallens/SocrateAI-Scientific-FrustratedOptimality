"""F15-H (H2) driver: re-certify every leaf of one F13-T1 a-interval run in Arb / exact rationals (arbleaf.py).

usage: python -I check_leaves.py LEAVES.bin ALO AHI OUT.jsonl [START END] [maxdepth=D] [planted=X]
Resumable: OUT.jsonl gets one line per chunk of 2000 leaves; chunks already present are skipped.
Per leaf kind (1 closed, 2 infeasible, 3 near zone):
  closed: T3 / T4 / T2 in Arb on (box, A); if none closes, refine by bisection (box or A) up to maxdepth levels;
  infeasible: exact rational interval test of the reduction conditions; if it fails, refine (all pieces infeasible);
  near: Arb chart test (H4 Lemmas 1, 8); if it fails, refine (all pieces in the zone).
planted=X: the claim is shifted to Phi > Phi* + X (control: must fail for X large enough).
"""
import sys
import json
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arbleaf import *  # noqa

CHUNK = 2000


def split_box(lo, hi, j):
    m = 0.5 * (lo[j] + hi[j])
    assert lo[j] < m < hi[j]
    h1 = list(hi)
    h1[j] = m
    l2 = list(lo)
    l2[j] = m
    return (tuple(lo), tuple(h1)), (tuple(l2), tuple(hi))


def widest(lo, hi, scale):
    return max(range(5), key=lambda j: (hi[j] - lo[j]) / scale[j])


def closed_rec(alo, ahi, lo, hi, depth, maxdepth, ctxs, stats, shift):
    key = (alo, ahi)
    if key not in ctxs:
        c = Ctx(alo, ahi)
        if shift:
            c.ps_lo = c.ps_lo + shift
            c.ps_hi = c.ps_hi + shift
        ctxs[key] = c
    ctx = ctxs[key]
    ok, name, mg, sc = test_closed(ctx, lo, hi)
    stats["nodes"] += 1
    if ok:
        stats[name] = stats.get(name, 0) + 1
        stats["minmargin"] = min(stats["minmargin"], mg)
        return True
    if depth >= maxdepth:
        return False
    # chord gap at am: if the A-interval convexity gap dominates, split A, else the box
    am = 0.5 * (alo + ahi)
    gap = float((ctx.ps_lo + ctx.ps_hi).mid()) / 2 - float(phistar(arb(fq(am))).mid())
    if sc is None or (gap > 0.5 * abs(mg) and ahi - alo > 2.0 ** -20):
        return (closed_rec(alo, am, lo, hi, depth + 1, maxdepth, ctxs, stats, shift)
                and closed_rec(am, ahi, lo, hi, depth + 1, maxdepth, ctxs, stats, shift))
    j = max(range(5), key=lambda k: sc[k])
    b1, b2 = split_box(lo, hi, j)
    return (closed_rec(alo, ahi, b1[0], b1[1], depth + 1, maxdepth, ctxs, stats, shift)
            and closed_rec(alo, ahi, b2[0], b2[1], depth + 1, maxdepth, ctxs, stats, shift))


def pred_rec(pred, lo, hi, depth, maxdepth, scale):
    if pred(lo, hi):
        return True
    if depth >= maxdepth:
        return False
    j = widest(lo, hi, scale)
    b1, b2 = split_box(lo, hi, j)
    return pred_rec(pred, b1[0], b1[1], depth + 1, maxdepth, scale) and pred_rec(pred, b2[0], b2[1], depth + 1, maxdepth, scale)


def main():
    path, alo, ahi, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    rest = [a for a in sys.argv[5:] if "=" not in a]
    opts = dict(a.split("=") for a in sys.argv[5:] if "=" in a)
    maxdepth = int(opts.get("maxdepth", 10))
    shift = arb(opts["planted"]) if "planted" in opts else None
    leaves = list(read_leaves(path))
    start = int(rest[0]) if rest else 0
    end = int(rest[1]) if len(rest) > 1 else len(leaves)
    done = set()
    if os.path.exists(out):
        for l in open(out):
            done.add(json.loads(l)["chunk"])
    scale = [1.0] * 5
    ctxs = {}
    for c0 in range(start, end, CHUNK):
        if c0 in done:
            continue
        t = time.time()
        st = {"chunk": c0, "n": 0, "closed": 0, "closed_ok": 0, "closed_direct": 0, "infeasible": 0, "infeasible_ok": 0,
              "infeasible_direct": 0, "near": 0, "near_ok": 0, "near_direct": 0, "failed_idx": []}
        cst = {"nodes": 0, "minmargin": float("inf")}
        for i, lo, hi, kind in leaves[c0:min(c0 + CHUNK, end)]:
            st["n"] += 1
            if kind == 1:
                st["closed"] += 1
                n0 = cst["nodes"]
                ok = closed_rec(alo, ahi, lo, hi, 0, maxdepth, ctxs, cst, shift)
                if ok:
                    st["closed_ok"] += 1
                    if cst["nodes"] == n0 + 1:
                        st["closed_direct"] += 1
                else:
                    st["failed_idx"].append(i)
            elif kind == 2:
                st["infeasible"] += 1
                if infeasible_exact(lo, hi):
                    st["infeasible_ok"] += 1
                    st["infeasible_direct"] += 1
                elif pred_rec(lambda l, h: infeasible_exact(l, h) is not None, lo, hi, 0, maxdepth, scale):
                    st["infeasible_ok"] += 1
                else:
                    st["failed_idx"].append(i)
            elif kind == 3:
                st["near"] += 1
                if near_ok(lo, hi):
                    st["near_ok"] += 1
                    st["near_direct"] += 1
                elif pred_rec(near_ok, lo, hi, 0, maxdepth, scale):
                    st["near_ok"] += 1
                else:
                    st["failed_idx"].append(i)
            else:
                raise ValueError(kind)
        st.update({k: cst[k] for k in cst})
        st["seconds"] = round(time.time() - t, 1)
        with open(out, "a") as f:
            f.write(json.dumps(st) + "\n")
        print(json.dumps({k: v for k, v in st.items() if k != "failed_idx"}), flush=True)


if __name__ == "__main__":
    main()
