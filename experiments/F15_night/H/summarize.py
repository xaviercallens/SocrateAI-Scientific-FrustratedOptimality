"""summary of runs/check_*.jsonl (T1 leaf re-certification) and runs/far_a24_audit.jsonl"""
import json, glob, os, struct
os.chdir(os.path.dirname(os.path.abspath(__file__)))
tot = {}
for p in sorted(glob.glob("runs/check_*.jsonl"), key=lambda s: float(s.split("_")[1])):
    L = [json.loads(l) for l in open(p)]
    s = lambda k: sum(x.get(k, 0) for x in L)
    iv = p[len("runs/check_"):-len(".jsonl")]
    exp = json.loads(open(f"runs/rerun_{iv}.line").read().replace("NaN", "null"))
    nf = sum(len(x["failed_idx"]) for x in L)
    rp = f"runs/retry_{iv}.jsonl"
    rr = [json.loads(l) for l in open(rp)] if os.path.exists(rp) else []
    rok = sum(1 for x in rr if x["ok"])
    rclosed = sum(1 for x in rr if x["ok"] and x["kind"] == 1)
    mm = min((x["minmargin"] for x in L), default=float("nan"))
    print(f"[{iv.replace('_', ', ')}] closed {s('closed_ok') + rclosed}/{exp['closed']} re-certified ({100 * (s('closed_ok') + rclosed) / exp['closed']:.2f}%; "
          f"{s('closed_direct')} directly, {s('closed_ok') - s('closed_direct')} after refinement; tests T2 {s('T2')} T3 {s('T3')} T4 {s('T4')} nodes) | "
          f"infeasible {s('infeasible_ok')}/{exp['infeasible']} | near {s('near_ok')}/{exp['local']} ({s('near_direct')} directly) | "
          f"leaves seen {s('n')} not re-certified at depth 10: {nf}, of which re-certified at a deeper cap: {rok} | smallest closing margin {mm:.3e} | {s('seconds'):.0f} s")
if os.path.exists("runs/far_a24_audit.jsonl"):
    L = [json.loads(l) for l in open("runs/far_a24_audit.jsonl")]
    r = {k: [sum(x["res"][k][0] for x in L), sum(x["res"][k][1] for x in L)] for k in ("1", "2", "3")}
    print(f"far a0 = 24: leaves audited {sum(x['n'] for x in L)} / 2402956; code 1 {r['1']}, code 2 {r['2']}, code 3 {r['3']} ([checked, not confirmed]); {sum(x['seconds'] for x in L):.0f} s")
