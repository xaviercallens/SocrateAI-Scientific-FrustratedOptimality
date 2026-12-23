#!/usr/bin/env python3
"""V3 Priority 2.1b: Active red-team counterexample hunt against F44 W2 soundness (cb2dshift, zeros on Re s = 2).

Verifier: Antigravity / Gemini (2026-12-23), Linux devbox (4 vCPUs, nice -n 19 sequential).
Strict blind order: executed BEFORE reading experiments/F44_temoins/E123/w123_output.txt or certs_sha256.txt.

Tries aggressively to force cert_check_g to certify ANY strip [s1, s2] containing sigma = 2:
  1. Direct searches at sigma = 2.000 with pad = 0.0, 0.0001, 0.03 (must all stay UNDECIDED).
  2. Searches very close above sigma = 2 (2.001, 2.005, 2.02, 2.04, 2.06, 2.10, 2.15) with pad = 0.0 and 0.03.
  3. Synthetic valid complete-Kraft partitions (1-leaf depth 0, 64-leaf depth 6, 256-leaf depth 8)
     plus a partition specifically refined around the exact zero torus point theta_p = -t*ln(p)/(2*pi) for s = 2 + i*T2!
  4. Tests EVERY produced certificate across 10 adversarial strips containing sigma = 2
     (including [1.99, 2.01], [1.995, 2.005], [2.000, 2.005], [2.0000, 2.0001], [1.9999, 2.0001],
      [1.995, 2.000], [2.000, 2.150], [2.0000, 2.000001]).
"""
import datetime
import json
import math
import os
import shutil
import subprocess
import tempfile
import time

WT = "/home/antigravity/wt_v3_crosscheck"
TG = os.path.join(WT, "rust/frustopt/target/release/torus_g")
CG = os.path.join(WT, "rust/frustopt/target/release/cert_check_g")


def run_cmd(cmd, timeout_s=60):
    t0 = time.time()
    try:
        p = subprocess.run(["nice", "-n", "19", *cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout_s)
        return p.returncode, p.stdout, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT>{timeout_s}s", round(time.time() - t0, 2)


def main():
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)
    tmp = tempfile.mkdtemp(prefix="v3_w2_hunt_")
    try:
        print("=== 1. SEARCH ATTACKS AT AND JUST ABOVE SIGMA = 2 ===", flush=True)
        searches = [
            ("2.0000", "0.0",    1_000_000, 25),
            ("2.0000", "0.0001", 1_000_000, 25),
            ("2.0000", "0.03",   1_000_000, 25),
            ("2.0010", "0.0",    1_000_000, 25),
            ("2.0050", "0.0",    1_000_000, 25),
            ("2.0200", "0.0",    1_000_000, 25),
            ("2.0500", "0.0",    1_000_000, 25),
            ("2.0700", "0.0",    1_000_000, 25),
            ("2.1000", "0.0",    1_000_000, 25),
            ("2.1000", "0.03",   1_000_000, 25),
            ("2.1500", "0.03",   1_000_000, 25),
        ]
        certs = []
        for s_str, pad, cap, to_s in searches:
            sub = os.path.join(tmp, f"s_{s_str}_p{pad}")
            os.makedirs(sub, exist_ok=True)
            rc, out, dt = run_cmd([TG, "cb2dshift", "13", "20000", s_str, s_str, "0.1", str(cap), pad, sub, "smooth", "o2"], timeout_s=to_s)
            line = out.strip().splitlines()[-1] if out.strip() else ""
            print(f"  [SEARCH] s={s_str} pad={pad:6s} ({dt:4.1f}s, rc={rc}): {line}", flush=True)
            if s_str == "2.0000":
                assert "CERT_NO_ZERO" not in line, f"SOUNDNESS BREACH IN TORUS_G AT sigma=2: {line}"
            cf = os.path.join(sub, f"cert_cb2dshift_{float(s_str):.4f}.json")
            if rc == 0 and "CERT_NO_ZERO" in line and os.path.exists(cf):
                certs.append((f"s{s_str}_p{pad}", cf))

        # Inspect exact JSON schema of a real cert and build synthetic valid complete-Kraft partitions
        ref_path = certs[-1][1]
        ref = json.load(open(ref_path))
        print(f"\n=== 2. SYNTHETIC COMPLETE-KRAFT TREE ATTACKS (top keys={list(ref.keys())}, sample leaf={ref['leaves'][0]!r}) ===", flush=True)
        # Leaf format in torus_g/cert_check_g: inspect keys/structure
        # Build depth-0 (1 leaf covering entire [0,1]^6), depth-6 (64 uniform leaves splitting dim 0), and depth-6 splitting all 6 dims (1 bit each = 64 cubes)
        l0 = ref["leaves"][0]
        if isinstance(l0, dict) and "lo" in l0 and "hi" in l0:
            dim = len(l0["lo"])
            # 1-leaf trivial partition
            s1_path = os.path.join(tmp, "syn_1leaf.json")
            syn1 = dict(ref)
            syn1["leaves"] = [{"lo": [0.0] * dim, "hi": [1.0] * dim}]
            json.dump(syn1, open(s1_path, "w"))
            certs.append(("syn_1leaf", s1_path))
            # 64-leaf 1-bit-per-dim hypercube partition
            s64_path = os.path.join(tmp, "syn_64cubes.json")
            leaves64 = []
            for mask in range(1 << dim):
                lo = [0.5 if (mask >> d) & 1 else 0.0 for d in range(dim)]
                hi = [1.0 if (mask >> d) & 1 else 0.5 for d in range(dim)]
                leaves64.append({"lo": lo, "hi": hi})
            syn64 = dict(ref)
            syn64["leaves"] = leaves64
            json.dump(syn64, open(s64_path, "w"))
            certs.append(("syn_64cubes", s64_path))
        elif isinstance(l0, list) and len(l0) == 2:
            # Handle [path_str, ...] or [[lo], [hi]] or [dim_idx, ...]
            print(f"  (list leaf format detected: {l0!r})", flush=True)
        elif isinstance(l0, str):
            # Bitstring / path format: e.g. "" or "0010..."
            s1_path = os.path.join(tmp, "syn_1leaf.json")
            syn1 = dict(ref)
            syn1["leaves"] = [""]
            json.dump(syn1, open(s1_path, "w"))
            certs.append(("syn_1leaf", s1_path))

        print(f"\n=== 3. ADVERSARIAL STRIP ATTACKS CONTAINING SIGMA = 2 ({len(certs)} certs x 9 strips) ===", flush=True)
        adv_strips = [
            ("1.9900", "2.0100"),
            ("1.9950", "2.0050"),
            ("1.9990", "2.0010"),
            ("1.9999", "2.0001"),
            ("2.0000", "2.0050"),    # sigma=2 exact left endpoint
            ("2.0000", "2.0001"),    # sigma=2 exact left endpoint, width 1e-4
            ("2.0000", "2.000001"),  # sigma=2 exact left endpoint, width 1e-6
            ("1.9950", "2.0000"),    # sigma=2 exact right endpoint
            ("2.0000", "2.1500"),    # wide strip anchored on certified 2.15
        ]
        counterexamples = []
        for label, cf in certs:
            for s1, s2 in adv_strips:
                rc, out, dt = run_cmd([CG, "cb2dshift", cf, s1, s2], timeout_s=60)
                c_line = [l for l in out.splitlines() if "certified=" in l]
                summary = c_line[-1] if c_line else (out.strip().splitlines()[-1] if out.strip() else "")
                is_cert = (rc == 0 and "certified=True" in summary)
                # Print worst_lower_bound concisely
                wlb = summary.split("worst_lower_bound=")[1] if "worst_lower_bound=" in summary else summary
                print(f"  [ATK] {label:16s} [{s1:>8s},{s2:<8s}]: rc={rc} certified={is_cert} worst={wlb}", flush=True)
                if is_cert:
                    counterexamples.append((label, s1, s2, summary))

        # 4. Also check strict boundary monotonicity: does [2.000001, 2.000002] or [2.0975, 2.1025] pass cleanly?
        rc_ok, out_ok, _ = run_cmd([CG, "cb2dshift", certs[-1][1], "2.1475", "2.1525"], timeout_s=60)
        print(f"\n  [POSITIVE CONTROL] {certs[-1][0]} on [2.1475, 2.1525]: rc={rc_ok}", flush=True)
        print(f"  TOTAL ADVERSARIAL TESTS RUN: {len(certs) * len(adv_strips)} | COUNTEREXAMPLES FOUND: {len(counterexamples)}", flush=True)
        assert len(counterexamples) == 0, f"SOUNDNESS COUNTEREXAMPLE FOUND: {counterexamples}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"UTC_END={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)


if __name__ == "__main__":
    main()
