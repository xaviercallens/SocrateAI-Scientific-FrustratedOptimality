"""V3 Blind Audit of F46/F47 Producer Strips & Pad Sufficiency Analysis.

Strict blind order: run BEFORE opening experiments/F46_F47_certify/{certs_sha256.txt,certify_output.txt,cuprite_retry_output.txt,RESULT.md}.
1. Computes exact shell coefficients for all 7 materials (cs, bcc, fcc, cuprite, perovA, perovO, perovB) up to N = 20000
   and evaluates in 150-bit Arb the exact required strip shift:
     Delta_slack(s1, s2) = E_exact(s1, s2) + (NS(s1) - NS(sm)) + (tail(s1) - tail(sm))
   comparing against the producer's crude E_crude (using |a(n)| <= q_max * r3(n)) and chosen search pads from run_certify.sh / run_cuprite_retry.sh.
2. Blindly regenerates and checks the 6 producer strips from run_certify.sh (width 0.005, M=13, N=20000, cap=20000000, smooth o2)
   sequentially with `nice -n 19` in a fresh temporary directory, recording full 64-hex SHA-256 and cert_check_g output.

Run: /home/antigravity/red_team_work/venv/bin/python3 -I experiments/F46_non_charges/V3_agy/v3_f46_f47_producer_replay_and_pad.py
"""
from datetime import datetime, timezone
import hashlib
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from flint import arb, ctx

ctx.prec = 150

ROOT = Path(__file__).resolve().parents[3]
TORUS_BIN = ROOT / "rust/frustopt/target/release/torus_g"
CHECK_BIN = ROOT / "rust/frustopt/target/release/cert_check_g"
PRIMES = (2, 3, 5, 7, 11, 13)
N_MAX = 20000

QMAX = {
    "cs": 1,
    "bcc": 1,
    "fcc": 1,
    "cuprite": 2,
    "perovA": 4,
    "perovB": 4,
    "perovO": 4,
}

# Producer parameters from run_certify.sh and run_cuprite_retry.sh (blind-safe script headers only)
PRODUCER_CASES = [
    # (mat, sm_str, s1_str, s2_str, prod_E_crude_comment, prod_pad)
    ("cs", "2.24", "2.2375", "2.2425", 0.0218, "0.04"),
    ("bcc", "2.31", "2.3075", "2.3125", 0.0189, "0.04"),
    ("fcc", "1.99", "1.9875", "1.9925", 0.0386, "0.07"),
    ("perovA", "2.45", "2.4475", "2.4525", 0.0581, "0.10"),
    ("perovO", "2.01", "2.0075", "2.0125", 0.1468, "0.23"),
    ("perovB", "1.97", "1.9675", "1.9725", 0.1624, "0.25"),
    ("cuprite", "2.10", "2.0975", "2.1025", 0.0592, "0.10"),
    ("cuprite", "2.10", "2.0975", "2.1025", 0.0592, "0.06"),
    ("cuprite", "2.15", "2.1475", "2.1525", 0.0592, "0.06"),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_all_coefs(n_max: int = N_MAX) -> tuple[dict[str, list[int]], list[int]]:
    r = math.isqrt(n_max) + 1
    mats = {k: [0] * (n_max + 1) for k in ("cs", "fcc", "bcc", "cuprite", "perovA", "perovB", "perovO")}
    r3 = [0] * (n_max + 1)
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
                mz4 = z & 3
                r3[n] += 1
                mats["cs"][n] += 1
                if ((px + py + pz) & 1) == 0:
                    mats["fcc"][n] += 1
                if px == py == pz:
                    mats["bcc"][n] += 1
                m4 = (mx4, my4, mz4)
                if m4 == (0, 0, 0) or m4 == (2, 2, 2):
                    mats["cuprite"][n] += 2
                elif m4 in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
                    mats["cuprite"][n] -= 1
                pa = px + py + pz
                if pa == 0:
                    mats["perovA"][n] += 2
                elif pa == 3:
                    mats["perovA"][n] += 4
                elif pa == 2:
                    mats["perovA"][n] -= 2
                pb = 3 - pa
                if pb == 0:
                    mats["perovB"][n] += 2
                elif pb == 3:
                    mats["perovB"][n] += 4
                elif pb == 2:
                    mats["perovB"][n] -= 2
                po = (1 - px) + (1 - py) + pz
                if po == 0:
                    mats["perovO"][n] += 2
                elif po == 3:
                    mats["perovO"][n] += 4
                elif po == 2:
                    mats["perovO"][n] -= 2
    return mats, r3


def is_smooth(n: int) -> bool:
    if n <= 0:
        return False
    rem = n
    for p in PRIMES:
        while rem % p == 0:
            rem //= p
    return rem == 1


def tail_z3_arb(qmax: int, sig: arb, n_max: int = N_MAX) -> arb:
    rf = arb(n_max).sqrt()
    h = arb(3).sqrt() / 2
    rmh = rf - h
    two_s = 2 * sig
    return arb(qmax) * ((rf / rmh) ** two_s) * 4 * arb.pi() * (rmh ** (3 - two_s)) / (two_s - 3)


def analyze_pads(mats: dict[str, list[int]], r3: list[int]) -> None:
    print("=== 1. EXACT ARB PAD SUFFICIENCY AUDIT (width = 0.005, M=13, N=20000) ===", flush=True)
    smooth_flags = [is_smooth(n) for n in range(N_MAX + 1)]
    half_w = arb("0.0025")
    hdr = (
        f"{'mat':<8} {'sm':>5} {'pad_p':>6} {'E_crud_p':>8} {'E_crud_chk':>10} "
        f"{'E_exact':>10} {'dNS':>10} {'dTail':>10} {'dSlack':>10} {'pad/dSl':>8} {'suff?':>6}"
    )
    print(hdr, flush=True)
    for mat, sm_s, s1_s, s2_s, e_crud_p, pad_s in PRODUCER_CASES:
        sm = arb(sm_s)
        s1 = arb(s1_s)
        qm = QMAX[mat]
        a = mats[mat]

        e_exact = arb(0)
        e_crude_smooth = arb(0)
        dns = arb(0)
        for n in range(1, N_MAX + 1):
            av = abs(a[n])
            if smooth_flags[n]:
                if n > 1:
                    ln_n = arb(n).log()
                    n_ms1 = arb(n) ** (-s1)
                    if av > 0:
                        e_exact += arb(av) * n_ms1 * ln_n * half_w
                    if r3[n] > 0:
                        e_crude_smooth += arb(qm * r3[n]) * n_ms1 * ln_n * half_w
            else:
                if av > 0:
                    dns += arb(av) * ((arb(n) ** (-s1)) - (arb(n) ** (-sm)))
        dtail = tail_z3_arb(qm, s1) - tail_z3_arb(qm, sm)
        dslack = e_exact + dns + dtail
        pad_v = arb(pad_s)
        ratio = float(pad_v / dslack)
        suff = "YES" if pad_v.lower() > dslack.upper() else "NO!"
        # Also check whether E_crude_comment ALONE exceeds dSlack
        ec_ok = "E_c>dS" if e_crud_p > float(dslack.upper()) else "E_c<=dS"
        print(
            f"{mat:<8} {sm_s:>5} {pad_s:>6} {e_crud_p:>8.4f} {float(e_crude_smooth):>10.5f} "
            f"{float(e_exact):>10.5f} {float(dns):>10.5f} {float(dtail):>10.5f} "
            f"{float(dslack):>10.5f} {ratio:>7.2f}x {suff:>5} ({ec_ok})",
            flush=True,
        )


def run_blind_producer_replay() -> None:
    print("\n=== 2. BLIND REGENERATION OF 6 PRODUCER STRIPS (run_certify.sh, excluding cuprite) ===", flush=True)
    tmp = Path(tempfile.mkdtemp(prefix="v3_f46_47_prod_"))
    try:
        six = [
            ("cs", "2.24", "2.2375", "2.2425", "0.04"),
            ("bcc", "2.31", "2.3075", "2.3125", "0.04"),
            ("fcc", "1.99", "1.9875", "1.9925", "0.07"),
            ("perovA", "2.45", "2.4475", "2.4525", "0.10"),
            ("perovO", "2.01", "2.0075", "2.0125", "0.23"),
            ("perovB", "1.97", "1.9675", "1.9725", "0.25"),
        ]
        for mat, sm_s, s1_s, s2_s, pad_s in six:
            cdir = tmp / mat
            cdir.mkdir(parents=True, exist_ok=True)
            t0 = time.time()
            try:
                rs = subprocess.run(
                    [
                        "nice", "-n", "19", str(TORUS_BIN),
                        mat, "13", str(N_MAX), sm_s, sm_s, "0.1", "20000000", pad_s, str(cdir), "smooth", "o2",
                    ],
                    text=True,
                    capture_output=True,
                    timeout=240,
                )
                dt_s = time.time() - t0
                s_out = rs.stdout.strip()
                print(f"  [SEARCH] {mat:<7} s={sm_s} pad={pad_s} ({dt_s:6.1f}s, rc={rs.returncode}): {s_out}", flush=True)
            except subprocess.TimeoutExpired:
                dt_s = time.time() - t0
                print(f"  [SEARCH] {mat:<7} s={sm_s} pad={pad_s} ({dt_s:6.1f}s): TIMEOUT>240s", flush=True)
                continue

            cfile = cdir / f"cert_{mat}_{float(sm_s):.4f}.json"
            if "CERT_NO_ZERO" in s_out and cfile.exists():
                sha = hashlib.sha256(cfile.read_bytes()).hexdigest()
                t1 = time.time()
                rc = subprocess.run(
                    ["nice", "-n", "19", str(CHECK_BIN), mat, str(cfile), s1_s, s2_s],
                    text=True,
                    capture_output=True,
                    timeout=240,
                )
                dt_c = time.time() - t1
                lines = [ln for ln in rc.stdout.strip().splitlines() if "strip [" in ln or "STRIP_CERTIFIED" in ln]
                print(f"  [CHECK ] {mat:<7} [{s1_s},{s2_s}] ({dt_c:6.1f}s, rc={rc.returncode}) sha={sha}", flush=True)
                for ln in lines:
                    print(f"           {ln}", flush=True)
                cfile.unlink(missing_ok=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    print(f"UTC_START={utc_now()}", flush=True)
    mats, r3 = build_all_coefs(N_MAX)
    analyze_pads(mats, r3)
    run_blind_producer_replay()
    print(f"UTC_END={utc_now()}", flush=True)


if __name__ == "__main__":
    main()
