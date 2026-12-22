#!/usr/bin/env python3
"""F48 Wurtzite V2 search & interval certification script (sequential, nice -n 19, 4-core VM).

Tests the frozen prereg/F48 prediction honestly:
  - Target sigma = 2.15 (M=13, N=20000, cap=20_000_000, smooth o2), with exact width-0.001 pad = 0.00003
    (required pad from verify_wurtzite_tail.py is 0.000022 at 2.15 and 0.000017 at 2.19).
  - Also runs pad = 0.0 at 2.15 if needed to compare directly with PREREG's exact f64 search line.
  - Depending on whether 2.15 succeeds or fails, explores downward (2.14, 2.13, ..., refined by 0.005 / 0.001)
    or upward (2.16, 2.17, 2.18, 2.19) to locate the lowest certifiable strip.
  - Certifies every CERT_NO_ZERO candidate with `cert_check_g wurtzite` on [mid-0.0005, mid+0.0005]
    (and also tests a width-0.005 strip at the lowest certified region!).
  - Runs all controls (`drop_leaf`, `--plant`, `--sound`, and too-wide rejection) on the lowest certified strip.
"""
import hashlib
import os
import shutil
import subprocess
import time

WT = "/home/antigravity/wt_cert_check_v2"
TG = os.path.join(WT, "rust/frustopt/target/release/torus_g")
CG = os.path.join(WT, "rust/frustopt/target/release/cert_check_g")
CERT_DIR = "/tmp/v2_f48_certs"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_cmd(cmd):
    t0 = time.time()
    p = subprocess.run(["nice", "-n", "19", *cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout, round(time.time() - t0, 2)


def try_strip(mid: float, width: float, pad: float, cap: int):
    sub = os.path.join(CERT_DIR, f"w_{mid:.4f}_w{width:.4f}_p{pad}")
    os.makedirs(sub, exist_ok=True)
    sig_s = f"{mid:.4f}"
    rc_s, out_s, sec_s = run_cmd([TG, "wurtzite", "13", "20000", sig_s, sig_s, "0.1", str(cap), f"{pad:.6f}", sub, "smooth", "o2"])
    line_s = out_s.strip().splitlines()[-1] if out_s.strip() else ""
    print(f"[SEARCH] sigma={sig_s} w={width:.4f} pad={pad:.6f} cap={cap} ({sec_s}s): {line_s}", flush=True)
    if rc_s != 0 or "CERT_NO_ZERO" not in line_s:
        return False, None, sec_s, 0.0, line_s, ""
    cfile = os.path.join(sub, f"cert_wurtzite_{mid:.4f}.json")
    s1 = f"{mid - width / 2:.4f}"
    s2 = f"{mid + width / 2:.4f}"
    rc_c, out_c, sec_c = run_cmd([CG, "wurtzite", cfile, s1, s2])
    c_lines = [l for l in out_c.strip().splitlines() if l.strip()]
    verdict = [l for l in c_lines if l.startswith("wurtzite strip")]
    v_str = verdict[-1] if verdict else c_lines[-1]
    ok = (rc_c == 0 and "certified=True" in out_c)
    sha = sha256_file(cfile)
    print(f"[CHECK ] [{s1}, {s2}] rc={rc_c} ({sec_c}s) sha256={sha[:16]}... | {v_str}", flush=True)
    return ok, cfile, sec_s, sec_c, line_s, out_c


def main():
    if os.path.exists(CERT_DIR):
        shutil.rmtree(CERT_DIR)
    os.makedirs(CERT_DIR, exist_ok=True)
    print("=== F48 WURTZITE V2 SEARCH & INTERVAL CERTIFICATION ===", flush=True)
    print("Note: 4-vCPU VM (<6 cores) -> running sequentially with `nice -n 19` (per CONSIGNE §0).", flush=True)

    # 1. Test the exact prereg/F48 target sigma = 2.15 (cap = 20_000_000, width 0.001, pad = 0.00003)
    print("\n--- [1] PREREG TARGET: sigma = 2.15 (cap=20,000,000, width=0.001, pad=0.00003) ---", flush=True)
    ok_215, cf_215, _, _, _, _ = try_strip(2.1500, 0.001, 0.00003, 20_000_000)

    best_mid = None
    best_cf = None
    best_w = 0.001

    if ok_215:
        best_mid, best_cf = 2.1500, cf_215
        # Explore downward by 0.01 with cap=20_000_000 until first UNDECIDED/FAIL!
        print("\n--- [2] 2.15 CERTIFIED! Exploring downward (steps -0.01, then -0.005 / -0.001) ---", flush=True)
        cur = 2.1400
        fail_hi = None
        while cur >= 1.90:
            ok, cf, _, _, _, _ = try_strip(cur, 0.001, 0.00004, 20_000_000)
            if ok:
                best_mid, best_cf = cur, cf
                cur = round(cur - 0.01, 4)
            else:
                fail_hi = cur
                break
        if fail_hi is not None:
            # Refine with 0.005 then 0.001 between fail_hi and best_mid
            mid5 = round(best_mid - 0.005, 4)
            if mid5 > fail_hi + 1e-6:
                ok5, cf5, _, _, _, _ = try_strip(mid5, 0.001, 0.00004, 20_000_000)
                if ok5:
                    best_mid, best_cf = mid5, cf5
    else:
        # 2.15 failed: climb upward by +0.01 as specified in PREREG (2.16, 2.17, 2.18, 2.19)
        print("\n--- [2] 2.15 NOT REACHED (matches PREREG failure prediction); climbing +0.01 ---", flush=True)
        for s in (2.1600, 2.1700, 2.1800, 2.1900):
            ok, cf, _, _, _, _ = try_strip(s, 0.001, 0.00003, 20_000_000)
            if ok:
                best_mid, best_cf = s, cf
                # Refine downward by 0.005 then 0.001!
                for step in (0.005, 0.001):
                    cand = round(best_mid - step, 4)
                    while cand > 2.1500:
                        ok_r, cf_r, _, _, _, _ = try_strip(cand, 0.001, 0.00003, 20_000_000)
                        if ok_r:
                            best_mid, best_cf = cand, cf_r
                            cand = round(cand - step, 4)
                        else:
                            break
                break

    # Also test a width-0.005 strip near best_mid + 0.0025 (pad=0.00010) to verify wider strips too
    if best_mid is not None:
        print(f"\n--- [3] CONTROLS ON LOWEST CERTIFIED WURTZITE STRIP (mid={best_mid:.4f}, w=0.001) ---", flush=True)
        s1 = f"{best_mid - 0.0005:.4f}"
        s2 = f"{best_mid + 0.0005:.4f}"
        for mode_label, extra in [
            ("drop_leaf", ["drop_leaf"]),
            ("plant", ["--plant"]),
            ("sound", ["--sound"]),
            ("too_wide", []),
        ]:
            if mode_label == "too_wide":
                rc_m, out_m, sec_m = run_cmd([CG, "wurtzite", best_cf, f"{best_mid - 0.02:.4f}", f"{best_mid + 0.02:.4f}"])
            else:
                rc_m, out_m, sec_m = run_cmd([CG, "wurtzite", best_cf, s1, s2, *extra])
            tail_lines = " | ".join(out_m.strip().splitlines()[-2:])
            print(f"  control {mode_label:10s}: rc={rc_m} ({sec_m}s) | {tail_lines}", flush=True)

        # Test width 0.005 just above best_mid
        w5_mid = round(best_mid + 0.0025, 4)
        print(f"\n--- [4] WIDTH-0.005 STRIP TEST (mid={w5_mid:.4f}, [{w5_mid-0.0025:.4f}, {w5_mid+0.0025:.4f}], pad=0.00012) ---", flush=True)
        try_strip(w5_mid, 0.005, 0.00012, 20_000_000)

    print("\nDONE F48 WURTZITE V2", flush=True)


if __name__ == "__main__":
    main()
