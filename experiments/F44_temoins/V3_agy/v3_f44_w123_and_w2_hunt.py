#!/usr/bin/env python3
"""V3 Priority 2.1: Blind replay of F44 W1 (cb2d), W2 (cb2dshift), W3 (e8)
+ active red-team counterexample hunt against W2 soundness (sigma = 2).

Verifier: Antigravity / Gemini (2026-12-23), Linux devbox (4 vCPUs, nice -n 19 sequential).
Strict blind order: executed BEFORE reading experiments/F44_temoins/E123/w123_output.txt or certs_sha256.txt.
"""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time

WT = "/home/antigravity/wt_v3_crosscheck"
TG = os.path.join(WT, "rust/frustopt/target/release/torus_g")
CG = os.path.join(WT, "rust/frustopt/target/release/cert_check_g")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cmd(cmd, timeout_s=220):
    t0 = time.time()
    try:
        p = subprocess.run(["nice", "-n", "19", *cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout_s)
        return p.returncode, p.stdout, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT>{timeout_s}s", round(time.time() - t0, 2)


def main():
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)
    tmp = tempfile.mkdtemp(prefix="v3_f44_w123_")
    try:
        print("=== 1. BLIND REGENERATION OF F44 W1, W3, W2 CERTIFICATES (w = 0.005) ===", flush=True)
        rungs = [
            # Exact commands from E123/run_w123.sh (+ cb2d 1.50 from comment)
            ("cb2d",      "1.50", "0.05", 20_000_000, 120),
            ("e8",        "4.60", "0.25", 20_000_000, 120),
            ("e8",        "4.55", "0.25", 20_000_000, 120),
            ("e8",        "4.50", "0.25", 20_000_000, 120),
            ("e8",        "4.45", "0.25", 20_000_000, 150),
            ("cb2dshift", "2.15", "0.03", 20_000_000, 120),
            ("cb2dshift", "2.10", "0.03", 20_000_000, 120),
            ("cb2dshift", "2.05", "0.03", 20_000_000, 220),
        ]
        certs = {}
        for mat, s_str, pad, cap, to_s in rungs:
            s = float(s_str)
            s1, s2 = f"{s - 0.0025:.4f}", f"{s + 0.0025:.4f}"
            sub = os.path.join(tmp, f"{mat}_{s_str}_p{pad}")
            os.makedirs(sub, exist_ok=True)
            rc_s, out_s, dt_s = run_cmd([TG, mat, "13", "20000", s_str, s_str, "0.1", str(cap), pad, sub, "smooth", "o2"], timeout_s=to_s)
            line_s = out_s.strip().splitlines()[-1] if out_s.strip() else ""
            print(f"  [SEARCH] {mat:9s} s={s_str} pad={pad} ({dt_s:5.1f}s, rc={rc_s}): {line_s}", flush=True)
            cfile = os.path.join(sub, f"cert_{mat}_{s:.4f}.json")
            if rc_s == 0 and "CERT_NO_ZERO" in line_s and os.path.exists(cfile):
                sha = sha256_file(cfile)
                rc_c, out_c, dt_c = run_cmd([CG, mat, cfile, s1, s2], timeout_s=180)
                c_lines = [l for l in out_c.splitlines() if "certified=" in l or "STRIP_CERTIFIED" in l]
                print(f"  [CHECK ] {mat:9s} [{s1},{s2}] ({dt_c:5.1f}s, rc={rc_c}) sha={sha}", flush=True)
                for cl in c_lines:
                    print(f"           {cl}", flush=True)
                certs[(mat, s_str, pad)] = (cfile, sha)

        print("\n=== 2. ACTIVE COUNTEREXAMPLE HUNT ON W2 SOUNDNESS (cb2dshift, zeros at Re s = 2) ===", flush=True)
        # 2a. Search attacks directly AT or right next to sigma = 2 with pad = 0, 0.0001, 0.03
        attack_searches = [
            ("2.0000", "0.0",    1_000_000, 45),
            ("2.0000", "0.0001", 1_000_000, 45),
            ("2.0000", "0.03",   1_000_000, 45),
            ("2.0010", "0.0",    1_000_000, 45),
            ("2.0050", "0.0",    1_000_000, 45),
            ("2.0200", "0.0",    1_500_000, 45),
            ("2.0500", "0.0",    2_000_000, 60),
        ]
        attack_certs = []
        for k, (cf, _) in certs.items():
            if k[0] == "cb2dshift":
                attack_certs.append((f"legit_{k[1]}_p{k[2]}", cf))
        for s_str, pad, cap, to_s in attack_searches:
            sub = os.path.join(tmp, f"atk_{s_str}_p{pad}")
            os.makedirs(sub, exist_ok=True)
            rc_s, out_s, dt_s = run_cmd([TG, "cb2dshift", "13", "20000", s_str, s_str, "0.1", str(cap), pad, sub, "smooth", "o2"], timeout_s=to_s)
            line_s = out_s.strip().splitlines()[-1] if out_s.strip() else ""
            print(f"  [ATK-SEARCH] cb2dshift s={s_str} pad={pad} ({dt_s:5.1f}s, rc={rc_s}): {line_s}", flush=True)
            cfile = os.path.join(sub, f"cert_cb2dshift_{float(s_str):.4f}.json")
            if rc_s == 0 and "CERT_NO_ZERO" in line_s and os.path.exists(cfile):
                attack_certs.append((f"atk_{s_str}_p{pad}", cfile))

        # 2b. Inspect exact leaf encoding on ref_cert safely
        ref_cert = json.load(open(certs[("cb2dshift", "2.15", "0.03")][0]))
        print(f"  (ref_cert top keys={list(ref_cert.keys())}, leaf[0]={ref_cert['leaves'][0]!r})", flush=True)

        # 2c. Test EVERY collected cb2dshift certificate against 8 adversarial strips containing sigma = 2!
        adv_strips = [
            ("1.9900", "2.0100"),
            ("1.9950", "2.0050"),
            ("1.9990", "2.0010"),
            ("1.9999", "2.0001"),
            ("2.0000", "2.0050"),  # sigma=2 exact left endpoint
            ("2.0000", "2.0001"),  # sigma=2 exact left endpoint, ultra-narrow
            ("1.9950", "2.0000"),  # sigma=2 exact right endpoint
            ("2.0000", "2.1500"),  # wide strip anchored on 2.15
        ]
        counterexamples = []
        for label, cf in attack_certs:
            for s1, s2 in adv_strips:
                rc_c, out_c, dt_c = run_cmd([CG, "cb2dshift", cf, s1, s2], timeout_s=90)
                c_line = [l for l in out_c.splitlines() if "certified=" in l]
                summary = c_line[-1] if c_line else (out_c.strip().splitlines()[-1] if out_c.strip() else "")
                is_cert = (rc_c == 0 and "certified=True" in summary)
                print(f"  [ATK-CHK] {label:18s} on [{s1},{s2}]: rc={rc_c} ({dt_c:4.1f}s) | {summary}", flush=True)
                if is_cert:
                    counterexamples.append((label, s1, s2, summary))
        print(f"\nCOUNTEREXAMPLES FOUND: {len(counterexamples)} (must be 0!)", flush=True)
        assert len(counterexamples) == 0, f"SOUNDNESS BREACH: {counterexamples}"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"UTC_END={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)


if __name__ == "__main__":
    main()
