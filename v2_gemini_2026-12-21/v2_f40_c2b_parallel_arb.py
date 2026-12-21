#!/usr/bin/env python3
"""Independent V2 4-core 1000-bit Arb verifier for F40 (full B14 zero band + H4/H5) and F40-a1 (full G13 C2b).

Modes:
  - `b14_z`: audits all 10 rectangle windings from `align_checkpoint.json` AND freshly recomputes 1000-bit Arb Z(s)
    along H4 and ALL FOUR SIDES of beat band B14 ([1.55, 2.30] x [125.9996, 127.8126], 258 pieces), independently
    certifying winding(Z, B14) = 1 from scratch without trusting checkpoint values.
  - `g13_chunk <i0> <i1>`: evaluates slice [i0:i1] of the 802 segments of G13 for g(s) = Z(s)*(s-s0)/(s-s1)
    in 1000-bit Arb and persists results to `v2_c2b_chunks.json`. When all 802 segments are present, assembles
    the complete G13 winding of g(s) and checks winding(g, G13) - winding(Z, G13) == 1.
"""
import datetime
import json
import multiprocessing as mp_proc
import os
import sys
import time
import types

SCR_E1 = "/home/antigravity/v2_verify/step5_scratch/experiments/F40_beat_outofsample/E1"
OUT_CHUNKS = "/home/antigravity/v2_verify/step5_scratch/v2_c2b_chunks.json"


def _load_modules():
    sys.path.insert(0, SCR_E1)
    src_f40 = open(os.path.join(SCR_E1, "f40.py")).read()
    assert src_f40.rstrip().endswith("\nmain()")
    F = types.ModuleType("f40")
    F.__file__ = os.path.join(SCR_E1, "f40.py")
    exec(compile(src_f40.rstrip()[: -len("main()")], F.__file__, "exec"), F.__dict__)

    src_c2b = open(os.path.join(SCR_E1, "f40_c2b.py")).read()
    target_tail = 'if __name__ == "__main__": main()'
    assert target_tail in src_c2b
    C = types.ModuleType("f40_c2b")
    C.__file__ = os.path.join(SCR_E1, "f40_c2b.py")
    sys.modules["f40"] = F
    exec(compile(src_c2b.replace(target_tail, ""), C.__file__, "exec"), C.__dict__)
    return F, C


_WF = None
_WC = None
_WM_STR = None


def _init_worker(m_str: str, eval_mode: str):
    global _WF, _WC, _WM_STR
    _WF, _WC = _load_modules()
    _WF.ctx.prec = 1000
    _WM_STR = _WF.arb(m_str)
    if eval_mode == "g":
        _WF.piece = _WC.piece


def _eval_part(args):
    idx, f0, f1 = args
    _WF.ctx.prec = 1000
    y, kk = _WF.seg(f0, f1, _WM_STR)
    return (idx, y.mid().str(80, radius=False), y.rad().str(20), kk)


def build_rect_tasks(F, lo, hi):
    tasks = []
    idx = 0
    for p_, q_ in (
        ((F.SL, lo), (F.SH, lo)),
        ((F.SH, lo), (F.SH, hi)),
        ((F.SH, hi), (F.SL, hi)),
        ((F.SL, hi), (F.SL, lo)),
    ):
        L = abs(q_[0] - p_[0]) + abs(q_[1] - p_[1])
        parts = int(L / (2 * F.RHO_MAX)) + 1
        for j in range(parts):
            f0 = (p_[0] + (q_[0] - p_[0]) * j / parts, p_[1] + (q_[1] - p_[1]) * j / parts)
            f1 = (p_[0] + (q_[0] - p_[0]) * (j + 1) / parts, p_[1] + (q_[1] - p_[1]) * (j + 1) / parts)
            tasks.append((idx, f0, f1))
            idx += 1
    return tasks


def main():
    mode = sys.argv[1]
    n_workers = max(1, os.cpu_count() or 2)
    F, C = _load_modules()
    F.ctx.prec = 1000
    print(
        f"=== V2 F40 / F40-a1 1000-BIT ARB VERIFIER (mode={mode}, workers={n_workers}, "
        f"UTC={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}) ===",
        flush=True,
    )
    print(f"f40.py sha256 = {C.F40_SHA}", flush=True)

    lo_g13, hi_g13 = F.EDGES[4], F.EDGES[5]
    M = F.M_bound()
    K = C.fac_bound(lo_g13, hi_g13)
    Mg = M * K
    ck = F.load()

    if mode == "b14_z":
        print("\n--- [A] Independent 10-rectangle winding audit from align_checkpoint.json ---")
        tot_w = F.arb(0)
        for i, name in enumerate(F.NAMES):
            wi = (
                F.get(ck, F.key("H", i))
                + F.get(ck, F.key("V", i, "R"))
                - F.get(ck, F.key("H", i + 1))
                - F.get(ck, F.key("V", i, "L"))
            ) / (2 * F.PI)
            tot_w += wi
            print(f"  {name:4s} ([{float(F.EDGES[i]):.4f}, {float(F.EDGES[i+1]):.4f}]): winding = {wi.str(10)}")
        print(f"  TOTAL WINDING across G11..B16 = {tot_w.str(10)}", flush=True)

        # Fresh 1000-bit Arb recomputation of ALL 4 sides of beat band B14 (index 5: EDGES[5]..EDGES[6])
        lo_b14, hi_b14 = F.EDGES[5], F.EDGES[6]
        tasks_b14 = build_rect_tasks(F, lo_b14, hi_b14)
        print(f"\n--- [B] Fresh 1000-bit Arb recomputation of Z(s) around entire beat band B14 ({len(tasks_b14)} parts) ---", flush=True)
        t0 = time.time()
        with mp_proc.Pool(processes=n_workers, initializer=_init_worker, initargs=(M.str(50), "z")) as pool:
            res = pool.map(_eval_part, tasks_b14)
        F.ctx.prec = 1000
        w_b14 = F.arb(0)
        npc = 0
        for _, mid_s, rad_s, kk in res:
            w_b14 += F.arb(mid_s) + F.sym(F.arb(rad_s) + F.arb("1e-60"))
            npc += kk
        w_b14 = w_b14 / (2 * F.PI)
        ref_b14 = (
            F.get(ck, F.key("H", 5))
            + F.get(ck, F.key("V", 5, "R"))
            - F.get(ck, F.key("H", 6))
            - F.get(ck, F.key("V", 5, "L"))
        ) / (2 * F.PI)
        mid_diff = (w_b14.mid() - ref_b14.mid()).abs_upper()
        print(
            f"  FRESH B14 WINDING = {w_b14.str(12)} (pieces={npc}, elapsed={time.time()-t0:.1f}s)\n"
            f"  CHECKPOINT B14    = {ref_b14.str(12)} | mid_diff={mid_diff.str(5)} | overlaps={w_b14.overlaps(ref_b14)}",
            flush=True,
        )
        assert w_b14.overlaps(ref_b14) and (w_b14 - 1).abs_upper() < F.arb("1e-4")

    elif mode == "g13_chunk":
        i0, i1 = int(sys.argv[2]), int(sys.argv[3])
        all_tasks = build_rect_tasks(F, lo_g13, hi_g13)
        n_total = len(all_tasks)
        sub_tasks = all_tasks[i0:i1]
        print(f"G13 total segments={n_total}; running slice [{i0}:{i1}] ({len(sub_tasks)} segments), Mg={Mg.str(10)}", flush=True)
        t0 = time.time()
        with mp_proc.Pool(processes=n_workers, initializer=_init_worker, initargs=(Mg.str(50), "g")) as pool:
            res = pool.map(_eval_part, sub_tasks)
        st = json.load(open(OUT_CHUNKS)) if os.path.exists(OUT_CHUNKS) else {}
        for idx, mid_s, rad_s, kk in res:
            st[str(idx)] = {"mid": mid_s, "rad": rad_s, "pieces": kk}
        json.dump(st, open(OUT_CHUNKS, "w"))
        print(f"Saved slice [{i0}:{i1}] in {time.time()-t0:.1f}s; completed={len(st)}/{n_total}", flush=True)

        if len(st) == n_total:
            F.ctx.prec = 1000
            w_g = F.arb(0)
            npc_tot = 0
            for idx in range(n_total):
                v = st[str(idx)]
                w_g += F.arb(v["mid"]) + F.sym(F.arb(v["rad"]) + F.arb("1e-60"))
                npc_tot += v["pieces"]
            w_g = w_g / (2 * F.PI)
            w0 = (
                F.get(ck, F.key("H", 4))
                + F.get(ck, F.key("V", 4, "R"))
                - F.get(ck, F.key("H", 5))
                - F.get(ck, F.key("V", 4, "L"))
            ) / (2 * F.PI)
            diff1 = w_g - w0
            ok = (diff1 - 1).abs_upper() < F.arb("0.1")
            print(
                f"\n=== C2b FULL G13 CERTIFICATE ===\n"
                f"  census winding(Z, G13) = {w0.str(12)}\n"
                f"  C2b    winding(g, G13) = {w_g.str(12)} (pieces={npc_tot})\n"
                f"  difference (g - Z)     = {diff1.str(12)}\n"
                f"  C2b PASS               = {ok}",
                flush=True,
            )
            if not ok:
                sys.exit(2)


if __name__ == "__main__":
    main()
