"""V3 Complete Lowest-Strip Certification Campaign for F46 (cs, bcc, fcc) and F47 (cuprite, perovA, perovB, perovO).

Completes the V2_agy campaign (which timed out before fcc/cuprite/perovA/B/O) on main's merged `cert_check_g`
(commit 69916b7), using exact tight search pads:
  pad = round(1.12 * (E_exact + dNS + dTail) + 1.5e-4, 5)
Strictly sequential execution under `nice -n 19`, taking material names as CLI args so each batch stays well
under single-command timeout limits.

Run: /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F46_non_charges/V3_agy/v3_f46_f47_lowest_campaign.py <mat1> [mat2 ...]
"""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
TORUS_BIN = ROOT / "rust/frustopt/target/release/torus_g"
CHECK_BIN = ROOT / "rust/frustopt/target/release/cert_check_g"
PRIMES = (2, 3, 5, 7, 11, 13)
N_MAX = 20000


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_coefs_for(target_mats: set[str], n_max: int = N_MAX) -> dict[str, list[int]]:
    r = math.isqrt(n_max) + 1
    mats = {k: [0] * (n_max + 1) for k in target_mats}
    need_cs = "cs" in target_mats
    need_fcc = "fcc" in target_mats
    need_bcc = "bcc" in target_mats
    need_cup = "cuprite" in target_mats
    need_pa = "perovA" in target_mats
    need_pb = "perovB" in target_mats
    need_po = "perovO" in target_mats
    for x in range(-r, r + 1):
        x2 = x * x
        if x2 > n_max:
            continue
        px = x & 1
        mx4 = x & 3
        for y in range(-r, r + 1):
            xy = x2 + y * y
            if xy > n_max:
                continue
            py = y & 1
            my4 = y & 3
            for z in range(-r, r + 1):
                n = xy + z * z
                if n <= 0 or n > n_max:
                    continue
                pz = z & 1
                if need_cs:
                    mats["cs"][n] += 1
                if need_fcc and ((px + py + pz) & 1) == 0:
                    mats["fcc"][n] += 1
                if need_bcc and (px == py == pz):
                    mats["bcc"][n] += 1
                if need_cup:
                    m4 = (mx4, my4, z & 3)
                    if m4 == (0, 0, 0) or m4 == (2, 2, 2):
                        mats["cuprite"][n] += 2
                    elif m4 in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
                        mats["cuprite"][n] -= 1
                if need_pa or need_pb:
                    pa = px + py + pz
                    if need_pa:
                        if pa == 0:
                            mats["perovA"][n] += 2
                        elif pa == 3:
                            mats["perovA"][n] += 4
                        elif pa == 2:
                            mats["perovA"][n] -= 2
                    if need_pb:
                        pb = 3 - pa
                        if pb == 0:
                            mats["perovB"][n] += 2
                        elif pb == 3:
                            mats["perovB"][n] += 4
                        elif pb == 2:
                            mats["perovB"][n] -= 2
                if need_po:
                    po = (1 - px) + (1 - py) + pz
                    if po == 0:
                        mats["perovO"][n] += 2
                    elif po == 3:
                        mats["perovO"][n] += 4
                    elif po == 2:
                        mats["perovO"][n] -= 2
    return mats


def split_smooth(a: list[int]) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    s_list, ns_list = [], []
    for n in range(1, len(a)):
        v = abs(a[n])
        if v == 0:
            continue
        rem = n
        for p in PRIMES:
            while rem % p == 0:
                rem //= p
        if rem == 1:
            s_list.append((n, v))
        else:
            ns_list.append((n, v))
    return s_list, ns_list


def tail_z3_scaled(mat: str, sig: float, n_max: int = N_MAX) -> float:
    qm = {"cuprite": 2.0, "perovA": 4.0, "perovB": 4.0, "perovO": 4.0}.get(mat, 1.0)
    rf = math.sqrt(n_max)
    h = math.sqrt(3.0) / 2.0
    return qm * ((rf / (rf - h)) ** (2.0 * sig)) * 4.0 * math.pi * ((rf - h) ** (3.0 - 2.0 * sig)) / (2.0 * sig - 3.0)


def compute_tight_pad(
    mat: str, s_list: list[tuple[int, int]], ns_list: list[tuple[int, int]], sm: float, width: float
) -> tuple[float, float]:
    s1 = sm - width / 2.0
    e_term = sum(v * (n ** (-s1)) * math.log(n) * (width / 2.0) for n, v in s_list if n > 1)
    dns = sum(v * (n ** (-s1) - n ** (-sm)) for n, v in ns_list)
    dt = tail_z3_scaled(mat, s1) - tail_z3_scaled(mat, sm)
    dslack = e_term + dns + dt
    return round(1.12 * dslack + 1.5e-4, 5), dslack


PLANS: dict[str, list[tuple[str, str, str, int, int]]] = {
    # (sm, s1, s2, node_cap, timeout_sec)
    "cs": [
        ("2.0400", "2.0375", "2.0425", 1_500_000, 180),
        ("2.0300", "2.0295", "2.0305", 2_000_000, 180),
        ("2.0250", "2.0245", "2.0255", 2_000_000, 180),
        ("2.0200", "2.0195", "2.0205", 2_000_000, 180),
    ],
    "bcc": [
        ("2.2600", "2.2575", "2.2625", 1_500_000, 180),
        ("2.2400", "2.2395", "2.2405", 2_000_000, 240),
        ("2.2350", "2.2345", "2.2355", 2_000_000, 240),
    ],
    "fcc": [
        ("1.9400", "1.9375", "1.9425", 1_500_000, 180),
        ("1.9200", "1.9195", "1.9205", 2_000_000, 200),
        ("1.9100", "1.9095", "1.9105", 2_000_000, 200),
        ("1.9000", "1.8995", "1.9005", 2_000_000, 200),
    ],
    "cuprite": [
        ("2.1500", "2.1475", "2.1525", 2_000_000, 180),
        ("2.1250", "2.1225", "2.1275", 2_000_000, 180),
        ("2.1000", "2.0995", "2.1005", 4_500_000, 360),
        ("2.0950", "2.0945", "2.0955", 2_500_000, 180),
    ],
    "perovA": [
        ("2.3000", "2.2975", "2.3025", 1_500_000, 180),
        ("2.2500", "2.2495", "2.2505", 2_000_000, 200),
        ("2.2400", "2.2395", "2.2405", 2_000_000, 200),
        ("2.2300", "2.2295", "2.2305", 2_000_000, 200),
    ],
    "perovB": [
        ("1.9400", "1.9375", "1.9425", 1_500_000, 180),
        ("1.9200", "1.9195", "1.9205", 2_000_000, 200),
        ("1.9100", "1.9095", "1.9105", 2_000_000, 200),
        ("1.9000", "1.8995", "1.9005", 2_000_000, 200),
    ],
    "perovO": [
        ("1.9800", "1.9775", "1.9825", 1_500_000, 180),
        ("1.9600", "1.9595", "1.9605", 2_000_000, 200),
        ("1.9500", "1.9495", "1.9505", 2_000_000, 200),
        ("1.9400", "1.9395", "1.9405", 2_000_000, 200),
    ],
}


def run_step(
    mat: str, sm_s: str, s1_s: str, s2_s: str, pad: float, dslack: float, cap: int, timeout_s: int, cdir: Path, run_controls: bool = False
) -> dict:
    cfile = cdir / f"cert_{mat}_{float(sm_s):.4f}.json"
    cfile.unlink(missing_ok=True)
    t0 = time.time()
    try:
        rs = subprocess.run(
            [
                "nice", "-n", "19", str(TORUS_BIN),
                mat, "13", str(N_MAX), sm_s, sm_s, "0.1", str(cap), f"{pad:.5f}", str(cdir), "smooth", "o2",
            ],
            text=True,
            capture_output=True,
            timeout=timeout_s,
        )
        dt_s = time.time() - t0
        s_line = rs.stdout.strip()
        rc_s = rs.returncode
    except subprocess.TimeoutExpired:
        dt_s = time.time() - t0
        s_line = f"TIMEOUT>{timeout_s}s"
        rc_s = 124
    print(f"  [{mat} [{s1_s},{s2_s}] pad={pad:.5f} (dSl={dslack:.5f}) cap={cap}] search {dt_s:.1f}s (rc={rc_s}): {s_line}", flush=True)
    rec = {
        "material": mat,
        "sm": sm_s,
        "s1": s1_s,
        "s2": s2_s,
        "width": round(float(s2_s) - float(s1_s), 6),
        "pad": pad,
        "dslack": round(dslack, 6),
        "cap": cap,
        "search_sec": round(dt_s, 2),
        "search_line": s_line,
        "certified": False,
    }
    if "CERT_NO_ZERO" not in s_line or not cfile.exists():
        return rec

    sha = hashlib.sha256(cfile.read_bytes()).hexdigest()
    t1 = time.time()
    rc = subprocess.run(
        ["nice", "-n", "19", str(CHECK_BIN), mat, str(cfile), s1_s, s2_s],
        text=True,
        capture_output=True,
        timeout=timeout_s,
    )
    dt_c = time.time() - t1
    sum_lines = [ln for ln in rc.stdout.strip().splitlines() if "strip [" in ln or "STRIP_CERTIFIED" in ln]
    rec["check_rc"] = rc.returncode
    rec["check_sec"] = round(dt_c, 2)
    rec["cert_sha256"] = sha
    rec["certified"] = rc.returncode == 0
    rec["summary"] = " | ".join(sum_lines)
    print(f"    -> check {dt_c:.1f}s rc={rc.returncode} sha={sha}", flush=True)
    for ln in sum_lines:
        print(f"       {ln}", flush=True)

    if run_controls and rc.returncode == 0:
        ctrls = []
        for flag, want in (("--plant", 0), ("drop_leaf", 2), ("--sound", 0)):
            r2 = subprocess.run(
                ["nice", "-n", "19", str(CHECK_BIN), mat, str(cfile), s1_s, s2_s, flag],
                text=True,
                capture_output=True,
                timeout=120,
            )
            ok = r2.returncode == want
            print(f"    [CTRL {mat} {flag}] rc={r2.returncode} (want {want}) -> {'PASS' if ok else 'FAIL'}", flush=True)
            assert ok, f"Control failed: {mat} {flag} rc={r2.returncode}"
            ctrls.append({"flag": flag, "rc": r2.returncode, "pass": ok})
        rec["controls"] = ctrls

    cfile.unlink(missing_ok=True)
    return rec


def main() -> None:
    args = sys.argv[1:]
    if not args:
        print("Usage: v3_f46_f47_lowest_campaign.py [--strip mat:sm:w:cap[:ctrl] ...] | <mat1> [mat2 ...]")
        sys.exit(2)
    if args[0] == "--strip":
        specs = []
        target_mats = set()
        for sp in args[1:]:
            parts = sp.split(":")
            mat, sm_s, w_s, cap_s = parts[0], parts[1], parts[2], parts[3]
            ctrl = len(parts) > 4 and parts[4] == "ctrl"
            to_s = int(parts[5]) if len(parts) > 5 else 240
            specs.append((mat, sm_s, float(w_s), int(cap_s), ctrl, to_s))
            target_mats.add(mat)
        print(f"UTC_START={utc_now()} | mode=strip | specs={args[1:]}", flush=True)
        coefs = build_coefs_for(target_mats, N_MAX)
        decomp = {m: split_smooth(a) for m, a in coefs.items()}
        tmp = Path(tempfile.mkdtemp(prefix="v3_f46_47_strip_"))
        out = []
        try:
            for mat, sm_s, w, cap, ctrl, to_s in specs:
                s_list, ns_list = decomp[mat]
                sm = float(sm_s)
                s1_s = f"{sm - w / 2.0:.4f}"
                s2_s = f"{sm + w / 2.0:.4f}"
                pad, dsl = compute_tight_pad(mat, s_list, ns_list, sm, w)
                cdir = tmp / f"{mat}_{sm_s}_{w}"
                cdir.mkdir(parents=True, exist_ok=True)
                rec = run_step(mat, sm_s, s1_s, s2_s, pad, dsl, cap, to_s, cdir, run_controls=ctrl)
                out.append(rec)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        print("\nJSON_SUMMARY=" + json.dumps(out))
        print(f"UTC_END={utc_now()}", flush=True)
        return

    mats_arg = args
    for m in mats_arg:
        if m not in PLANS:
            raise ValueError(f"Unknown material {m}")
    print(f"UTC_START={utc_now()} | materials={mats_arg}", flush=True)
    coefs = build_coefs_for(set(mats_arg), N_MAX)
    decomp = {m: split_smooth(a) for m, a in coefs.items()}
    tmp = Path(tempfile.mkdtemp(prefix="v3_f46_47_camp_"))
    all_out = {}
    try:
        for mat in mats_arg:
            print(f"\n=== CAMPAIGN {mat} ===", flush=True)
            s_list, ns_list = decomp[mat]
            cdir = tmp / mat
            cdir.mkdir(parents=True, exist_ok=True)
            recs = []
            for idx, (sm_s, s1_s, s2_s, cap, to_s) in enumerate(PLANS[mat]):
                w = round(float(s2_s) - float(s1_s), 6)
                pad, dsl = compute_tight_pad(mat, s_list, ns_list, float(sm_s), w)
                run_ctrl = (idx == 0) and (mat in ("fcc", "cuprite", "perovA"))
                rec = run_step(mat, sm_s, s1_s, s2_s, pad, dsl, cap, to_s, cdir, run_controls=run_ctrl)
                recs.append(rec)
                if not rec["certified"]:
                    print(f"  [{mat}] frontier reached at [{s1_s},{s2_s}]; stopping descent.", flush=True)
                    break
            all_out[mat] = recs
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\nJSON_SUMMARY=" + json.dumps(all_out))
    print(f"UTC_END={utc_now()}", flush=True)


if __name__ == "__main__":
    main()
