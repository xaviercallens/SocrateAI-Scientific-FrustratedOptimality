#!/usr/bin/env python3
"""F46 & F47 sequential search-with-pad and cert_check_g interval certification runner.

Verifier: Antigravity / Gemini (2026-12-22).
4-vCPU VM (<6 cores) -> strictly sequential execution with `nice -n 19` (CONSIGNE §0).

For each of the 7 materials:
  - F46: cs (dom 2.2895, target 2.24), fcc (2.0422, 1.99), bcc (2.3615, 2.31)
  - F47: cuprite (2.1536, 2.10), perovA (2.5009, 2.45), perovB (2.0208, 1.97), perovO (2.0638, 2.01)

Dynamically computes the exact strip-width slack delta:
  delta = E(s1, hw) + (NS(s1) - NS(sm)) + (tail(s1) - tail(sm))
and sets pad = 1.15 * delta + 0.0005 (retrying with 1.35 * delta + 0.001 if f64/interval gap causes rejection).
Finds the lowest certifiable strip (width 0.001, plus also tests a width-0.005 strip near each frontier),
verifies every strip with `cert_check_g`, and runs `drop_leaf`, `--plant`, and `--sound` controls on the
lowest certified strip of each material.
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time

WT = "/home/antigravity/wt_cert_check_v2"
TG = os.path.join(WT, "rust/frustopt/target/release/torus_g")
CG = os.path.join(WT, "rust/frustopt/target/release/cert_check_g")
CERT_DIR = "/tmp/v2_f46_f47_certs"
N_RUN = 20000
PRIMES = [2, 3, 5, 7, 11, 13]

SPECS = [
    # (group, mat, q_max, dom, target)
    ("F46", "cs",      1, 2.2895, 2.24),
    ("F46", "fcc",     1, 2.0422, 1.99),
    ("F46", "bcc",     1, 2.3615, 2.31),
    ("F47", "cuprite", 2, 2.1536, 2.10),
    ("F47", "perovA",  4, 2.5009, 2.45),
    ("F47", "perovB",  4, 2.0208, 1.97),
    ("F47", "perovO",  4, 2.0638, 2.01),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_smooth(n):
    m = n
    for p in PRIMES:
        while m % p == 0:
            m //= p
    return m == 1


def precompute_coefs(mat: str, n_max: int = N_RUN):
    """Fast exact coefficients up to n_max using octant symmetry where valid."""
    a = [0] * (n_max + 1)
    r = math.isqrt(n_max) + 1
    if mat == "cuprite":
        for x in range(-r, r + 1):
            x2 = x * x
            if x2 > n_max:
                continue
            rx = x & 3
            for y in range(-r, r + 1):
                xy = x2 + y * y
                if xy > n_max:
                    continue
                ry = y & 3
                for z in range(-r, r + 1):
                    n = xy + z * z
                    if n <= 0 or n > n_max:
                        continue
                    m = (rx, ry, z & 3)
                    if m in ((0, 0, 0), (2, 2, 2)):
                        a[n] += 2
                    elif m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
                        a[n] -= 1
    else:
        qmap = {0: 2, 3: 4, 2: -2, 1: 0}
        for x in range(0, r + 1):
            x2 = x * x
            if x2 > n_max:
                continue
            wx = 1 if x == 0 else 2
            px = x & 1
            for y in range(0, math.isqrt(n_max - x2) + 1):
                xy = x2 + y * y
                wxy = wx * (1 if y == 0 else 2)
                py = y & 1
                for z in range(0, math.isqrt(n_max - xy) + 1):
                    n = xy + z * z
                    if n <= 0 or n > n_max:
                        continue
                    w = wxy * (1 if z == 0 else 2)
                    pz = z & 1
                    if mat == "cs":
                        a[n] += w
                    elif mat == "fcc":
                        if (px + py + pz) & 1 == 0:
                            a[n] += w
                    elif mat == "bcc":
                        if px == py == pz:
                            a[n] += w
                    elif mat == "perovA":
                        a[n] += w * qmap[px + py + pz]
                    elif mat == "perovB":
                        a[n] += w * qmap[3 - (px + py + pz)]
                    elif mat == "perovO":
                        a[n] += w * qmap[(1 - px) + (1 - py) + pz]
    smooth_t = [(n, abs(a[n]), math.log(n)) for n in range(2, n_max + 1) if a[n] and is_smooth(n)]
    ns_t = [(n, abs(a[n])) for n in range(1, n_max + 1) if a[n] and not is_smooth(n)]
    return smooth_t, ns_t


def tail_z3(sig: float, n0: int = N_RUN) -> float:
    r = math.sqrt(n0)
    h = math.sqrt(3.0) / 2.0
    return (r / (r - h)) ** (2.0 * sig) * 4.0 * math.pi * (r - h) ** (3.0 - 2.0 * sig) / (2.0 * sig - 3.0)


def exact_delta(smooth_t, ns_t, q_max: int, sm: float, width: float) -> float:
    hw = width / 2.0
    s1 = sm - hw
    e_term = sum(c * ln * (n ** -s1) * hw for n, c, ln in smooth_t)
    ns_s1 = sum(c * (n ** -s1) for n, c in ns_t)
    ns_sm = sum(c * (n ** -sm) for n, c in ns_t)
    dtail = q_max * (tail_z3(s1) - tail_z3(sm))
    return e_term + (ns_s1 - ns_sm) + dtail


def run_cmd(cmd, timeout_s=240):
    t0 = time.time()
    try:
        p = subprocess.run(["nice", "-n", "19", *cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=timeout_s)
        return p.returncode, p.stdout, round(time.time() - t0, 2)
    except subprocess.TimeoutExpired:
        return -9, f"TIMEOUT>{timeout_s}s", round(time.time() - t0, 2)


def parse_check_line(out_c: str):
    for line in out_c.splitlines():
        if "certified=" in line and "leaves=" in line:
            rec = {"raw": line}
            for tok in line.split():
                if tok.startswith("leaves="):
                    rec["leaves"] = int(tok.split("=")[1])
                elif tok.startswith("first_order="):
                    rec["first_order"] = int(tok.split("=")[1])
                elif tok.startswith("second_order="):
                    rec["second_order"] = int(tok.split("=")[1])
                elif tok.startswith("certified="):
                    rec["certified"] = tok.split("=")[1] == "True"
            if "worst_lower_bound=" in line:
                rec["worst_lower_bound"] = line.split("worst_lower_bound=")[1].strip()
            if "slack=" in line:
                rec["slack"] = line.split("slack=")[1].split(" leaves=")[0].strip()
            return rec
    return {"raw": out_c.strip().splitlines()[-1] if out_c.strip() else "", "certified": False}


def try_band(mat: str, smooth_t, ns_t, q_max: int, mid: float, width: float, cap: int, pad_override=None, timeout_s=210):
    delta = exact_delta(smooth_t, ns_t, q_max, mid, width)
    pads = [pad_override] if pad_override is not None else [round(1.15 * delta + 0.0005, 5), round(1.40 * delta + 0.0015, 5)]
    last_info = None
    for idx, pad in enumerate(pads):
        sub = os.path.join(CERT_DIR, f"{mat}_{mid:.4f}_w{width:.4f}_p{pad:.5f}")
        os.makedirs(sub, exist_ok=True)
        sig_s = f"{mid:.4f}"
        rc_s, out_s, sec_s = run_cmd([TG, mat, "13", "20000", sig_s, sig_s, "0.1", str(cap), f"{pad:.6f}", sub, "smooth", "o2"], timeout_s=timeout_s)
        line_s = out_s.strip().splitlines()[-1] if out_s.strip() else ""
        print(f"  [SEARCH] {mat:7s} mid={sig_s} w={width:.3f} pad={pad:.5f} (delta={delta:.5f}) cap={cap} ({sec_s}s): {line_s}", flush=True)
        if rc_s != 0 or "CERT_NO_ZERO" not in line_s:
            return {"ok": False, "mid": mid, "width": width, "pad": pad, "search_sec": sec_s, "search_line": line_s}
        cfile = os.path.join(sub, f"cert_{mat}_{mid:.4f}.json")
        s1 = f"{mid - width / 2:.4f}"
        s2 = f"{mid + width / 2:.4f}"
        rc_c, out_c, sec_c = run_cmd([CG, mat, cfile, s1, s2], timeout_s=300)
        parsed = parse_check_line(out_c)
        sha = sha256_file(cfile)
        ok = (rc_c == 0 and parsed.get("certified", False))
        print(f"  [CHECK ] {mat:7s} [{s1},{s2}] rc={rc_c} ({sec_c}s) sha={sha[:14]}... | {parsed.get('raw','')}", flush=True)
        last_info = {
            "ok": ok,
            "mid": mid,
            "s1": s1,
            "s2": s2,
            "width": width,
            "pad": pad,
            "delta": round(delta, 6),
            "search_sec": sec_s,
            "check_sec": sec_c,
            "search_line": line_s,
            "check": parsed,
            "cert_file": cfile,
            "cert_sha256": sha,
        }
        if ok:
            return last_info
        # Remove failed cert file to save disk
        try:
            os.remove(cfile)
        except OSError:
            pass
    return last_info


def run_controls(mat: str, best_info: dict):
    cfile = best_info["cert_file"]
    s1, s2 = best_info["s1"], best_info["s2"]
    res = {}
    for label, extra in [("drop_leaf", ["drop_leaf"]), ("plant", ["--plant"]), ("sound", ["--sound"])]:
        rc, out, sec = run_cmd([CG, mat, cfile, s1, s2, *extra], timeout_s=300)
        tail = " | ".join(out.strip().splitlines()[-2:])
        res[label] = {"rc": rc, "sec": sec, "summary": tail}
        print(f"  [CTRL  ] {mat:7s} {label:9s}: rc={rc} ({sec}s) | {tail}", flush=True)
    return res


def main():
    only = set(sys.argv[1:]) if len(sys.argv) > 1 else None
    os.makedirs(CERT_DIR, exist_ok=True)
    summary = {}
    t_all = time.time()
    print("=== F46 & F47 V2 CERTIFICATION RUNNER (SEQUENTIAL, nice -n 19) ===", flush=True)

    for group, mat, q_max, dom, target in SPECS:
        if only and mat not in only and group not in only:
            continue
        print(f"\n====================================================================", flush=True)
        print(f"MATERIAL {mat} ({group}) | dom={dom} | PREREG target={target} | q_max={q_max}", flush=True)
        print(f"====================================================================", flush=True)
        smooth_t, ns_t = precompute_coefs(mat)
        attempts = []
        best = None

        # Step 1: Reproduce Claude's exact cs [2.2395, 2.2405] pad=0.02 if mat == 'cs'
        if mat == "cs":
            r0 = try_band(mat, smooth_t, ns_t, q_max, 2.2400, 0.001, 20_000_000, pad_override=0.02)
            attempts.append(r0)
            if r0["ok"]:
                best = r0

        # Step 2: Test PREREG target with dynamic pad (cap=3_000_000, timeout 90s)
        if best is None:
            rt = try_band(mat, smooth_t, ns_t, q_max, target, 0.001, 3_000_000, timeout_s=90)
            attempts.append(rt)
            if rt["ok"]:
                best = rt

        if best is not None:
            # Step 3a: Descend by -0.05 (cap=2_000_000, timeout 55s) to bracket quickly
            fail_lo = None
            cur = round(best["mid"] - 0.05, 4)
            while cur > 1.55:
                r = try_band(mat, smooth_t, ns_t, q_max, cur, 0.001, 2_000_000, timeout_s=55)
                attempts.append(r)
                if r["ok"]:
                    best = r
                    cur = round(cur - 0.05, 4)
                else:
                    fail_lo = cur
                    break
            # Step 3b: Binary bisection on 0.005 grid between fail_lo and best["mid"]
            if fail_lo is not None:
                hi_i = int(round(best["mid"] * 200))
                lo_i = int(round(fail_lo * 200))
                while hi_i - lo_i > 1:
                    mid_i = (hi_i + lo_i) // 2
                    cand = round(mid_i / 200.0, 4)
                    r = try_band(mat, smooth_t, ns_t, q_max, cand, 0.001, 3_000_000, timeout_s=65)
                    attempts.append(r)
                    if r["ok"]:
                        best = r
                        hi_i = mid_i
                    else:
                        lo_i = mid_i
        else:
            # Target failed -> climb upward by +0.02 until first PASS, then bisect on 0.005 grid
            fail_lo = target
            cur = round(target + 0.02, 4)
            while cur <= dom + 0.01:
                r = try_band(mat, smooth_t, ns_t, q_max, cur, 0.001, 3_000_000, timeout_s=65)
                attempts.append(r)
                if r["ok"]:
                    best = r
                    break
                fail_lo = cur
                cur = round(cur + 0.02, 4)
            if best is not None:
                hi_i = int(round(best["mid"] * 200))
                lo_i = int(round(fail_lo * 200))
                while hi_i - lo_i > 1:
                    mid_i = (hi_i + lo_i) // 2
                    cand = round(mid_i / 200.0, 4)
                    r = try_band(mat, smooth_t, ns_t, q_max, cand, 0.001, 3_500_000, timeout_s=70)
                    attempts.append(r)
                    if r["ok"]:
                        best = r
                        hi_i = mid_i
                    else:
                        lo_i = mid_i

        ctrls = None
        w5_test = None
        if best is not None:
            ctrls = run_controls(mat, best)
            # Also try a width-0.005 strip near best["mid"] + 0.005
            w5_mid = round(best["mid"] + 0.005, 4)
            w5_test = try_band(mat, smooth_t, ns_t, q_max, w5_mid, 0.005, 3_000_000, timeout_s=65)

        rec = {
            "group": group,
            "dom": dom,
            "target": target,
            "best": {k: v for k, v in best.items() if k != "cert_file"} if best else None,
            "controls": ctrls,
            "width_005_test": {k: v for k, v in w5_test.items() if k != "cert_file"} if w5_test else None,
            "attempts_count": len(attempts),
            "attempts": [{k: v for k, v in a.items() if k != "cert_file"} for a in attempts],
        }
        summary[mat] = rec
        # Save per-material JSON immediately into F46 or F47 V2_agy directory!
        dest_dir = os.path.join(
            WT,
            "experiments",
            "F46_non_charges" if group == "F46" else "F47_cristaux_charges",
            "V2_agy",
        )
        os.makedirs(dest_dir, exist_ok=True)
        with open(os.path.join(dest_dir, f"result_{mat}.json"), "w") as f:
            json.dump(rec, f, indent=2)
        # Clean up large cert files to keep /tmp tidy
        for a in attempts + ([w5_test] if w5_test else []):
            cf = a.get("cert_file")
            if cf and os.path.exists(cf):
                try:
                    os.remove(cf)
                except OSError:
                    pass

    print(f"\nBATCH DONE in {time.time() - t_all:.1f}s ({list(summary.keys())})", flush=True)


if __name__ == "__main__":
    main()
