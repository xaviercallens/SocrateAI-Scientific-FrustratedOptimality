"""Verifier: audit the producer's per-chunk result files against the leaf dumps (coverage, duplicates, kind counts,
failed leaves and their retries)."""
import json, struct, os, glob
from collections import Counter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
rec = struct.Struct("<10dB")
tot = Counter()
for p in sorted(glob.glob("runs/check_*.jsonl")):
    iv = p[len("runs/check_"):-len(".jsonl")]
    data = open(f"scratch/leaves_{iv}.bin", "rb").read(); n = len(data) // rec.size
    kinds = [rec.unpack_from(data, i * rec.size)[10] for i in range(n)]
    L = [json.loads(l) for l in open(p)]
    ch = [x["chunk"] for x in L]
    cov = sorted(ch) == list(range(0, n, 2000)) and len(set(ch)) == len(ch)
    bad = []
    for x in L:
        c = Counter(kinds[x["chunk"]:x["chunk"] + 2000])
        if (x["n"], x["closed"], x["infeasible"], x["near"]) != (min(2000, n - x["chunk"]), c[1], c[2], c[3]): bad.append(x["chunk"])
        if x["closed_ok"] + x["infeasible_ok"] + x["near_ok"] + len(x["failed_idx"]) != x["n"]: bad.append(("sum", x["chunk"]))
    failed = [i for x in L for i in x["failed_idx"]]
    rp = f"runs/retry_{iv}.jsonl"
    rr = {json.loads(l)["idx"]: json.loads(l) for l in open(rp)} if os.path.exists(rp) else {}
    fail_ok = all(i in rr and rr[i]["ok"] and rr[i]["kind"] == kinds[i] for i in failed)
    cl = sum(x["closed_ok"] for x in L) + sum(1 for i in failed if kinds[i] == 1 and rr.get(i, {}).get("ok"))
    inf = sum(x["infeasible_ok"] for x in L) + sum(1 for i in failed if kinds[i] == 2 and rr.get(i, {}).get("ok"))
    nr = sum(x["near_ok"] for x in L) + sum(1 for i in failed if kinds[i] == 3 and rr.get(i, {}).get("ok"))
    K = Counter(kinds)
    print(f"{iv}: n={n} chunks cover 0..n exactly once: {cov}; chunk kind-count mismatches: {bad}; failed at depth 10: {failed} all retried ok: {fail_ok}; "
          f"closed {cl}/{K[1]} infeasible {inf}/{K[2]} near {nr}/{K[3]}; minmargin {min(x['minmargin'] for x in L):.3e}")
    tot.update({"closed": cl, "closedN": K[1], "inf": inf, "infN": K[2], "near": nr, "nearN": K[3]})
print("TOTAL", dict(tot))
# far zone
fr = struct.Struct("<11d"); data = open("scratch/far_a24_all.bin", "rb").read(); n = len(data) // fr.size
L = [json.loads(l) for l in open("runs/far_a24_audit.jsonl")]
ch = [x["chunk"] for x in L]
print("far: n =", n, "chunks cover exactly once:", sorted(ch) == list(range(0, n, 20000)) and len(set(ch)) == len(ch),
      "sum n:", sum(x["n"] for x in L), "bad listed:", sum(len(x["bad"]) for x in L),
      "bad count by res:", sum(x["res"][k][1] for x in L for k in x["res"]))
bad = [i for x in L for i in x["bad"]]
print("far bad codes:", Counter(int(fr.unpack_from(data, i * fr.size)[10]) for i in bad))
