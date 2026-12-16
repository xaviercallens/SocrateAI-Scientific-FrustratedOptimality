"""F15-H: second pass on leaves not re-certified by check_leaves.py (failed_idx), with a deeper refinement cap.
usage: retry_failed.py LEAVES.bin ALO AHI CHECK.jsonl OUT.jsonl MAXDEPTH  (one line per retried leaf)"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arbleaf import *
import check_leaves as CL
path, alo, ahi, chk, out, md = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], int(sys.argv[6])
failed = [i for l in open(chk) for i in json.loads(l)["failed_idx"]]
done = set()
if os.path.exists(out):
    done = {json.loads(l)["idx"] for l in open(out)}
L = list(read_leaves(path))
for idx in failed:
    if idx in done: continue
    i, lo, hi, kind = L[idx]
    t = time.time()
    st = {"nodes": 0, "minmargin": float("inf")}
    if kind == 1:
        ok = CL.closed_rec(alo, ahi, lo, hi, 0, md, {}, st, None)
    elif kind == 2:
        ok = CL.pred_rec(lambda l, h: infeasible_exact(l, h) is not None, lo, hi, 0, md, [1.0] * 5)
    else:
        ok = CL.pred_rec(near_ok, lo, hi, 0, md, [1.0] * 5)
    rec = {"idx": idx, "kind": kind, "ok": ok, "maxdepth": md, "seconds": round(time.time() - t, 1), **st}
    with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)
