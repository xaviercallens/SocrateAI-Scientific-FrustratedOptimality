"""V2 Stage-B Certification Campaign for F46 (cs, fcc, bcc) and F47 (cuprite, perovA, perovB, perovO).

For each of the 7 materials:
  1. Computes exact Delta_slack(s1, s2) = E(s1, s2) + (NS(s1) - NS(sm)) + (tail(s1) - tail(sm)) so the search pad
     is tight and sufficient (avoiding both pad=0 rejections and over-padded search explosions).
  2. Certifies the PREREG target sigma_T, then descends by adaptive steps (0.025 -> 0.005 -> 0.001, strip width
     0.005 on coarse steps and 0.001 at the lower frontier) to find the lowest certified strip within the node/time
     budget, logging every search (certified or UNDECIDED) and every cert_check_g verdict with wall-clock times and
     certificate SHA-256 digests.
  3. Runs `--plant`, `drop_leaf`, and `--sound` controls on certified F46 (`cs`) and F47 (`perovA`) strips.

Run: /usr/bin/python3 -I experiments/F46_non_charges/V2_agy/certify_f46_f47.py
"""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[3]
TORUS_BIN = ROOT / "rust/frustopt/target/release/torus_g"
CHECK_BIN = ROOT / "rust/frustopt/target/release/cert_check_g"
CERT_STORE = Path("/mnt/data/xdev-cache/agy-v2/certs_f46_f47")
PRIMES = [2, 3, 5, 7, 11, 13]
N_MAX = 20000


def build_all_coefs(n_max: int = N_MAX) -> dict[str, list[int]]:
    r = math.isqrt(n_max) + 1
    mats = {k: [0] * (n_max + 1) for k in ("cs", "fcc", "bcc", "cuprite", "perovA", "perovB", "perovO")}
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
    mat: str,
    s_list: list[tuple[int, int]],
    ns_list: list[tuple[int, int]],
    sm: float,
    width: float,
) -> float:
    s1 = sm - width / 2.0
    e_term = sum(v * (n ** (-s1)) * math.log(n) * (width / 2.0) for n, v in s_list if n > 1)
    dns = sum(v * (n ** (-s1) - n ** (-sm)) for n, v in ns_list)
    dt = tail_z3_scaled(mat, s1) - tail_z3_scaled(mat, sm)
    dslack = e_term + dns + dt
    # Add 12% + 1.5e-4 safety cushion so every leaf closed in f64 has strict interval margin > 0 in cert_check_g
    return round(1.12 * dslack + 1.5e-4, 5)


def run_step(
    mat: str,
    sm_str: str,
    s1_str: str,
    s2_str: str,
    pad: float,
    node_cap: int,
    out_dir: Path,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    cfile = out_dir / f"cert_{mat}_{float(sm_str):.4f}.json"
    if cfile.exists():
        cfile.unlink()
    t0 = time.time()
    rs = subprocess.run(
        [
            "taskset", "-c", "4,5", "nice", "-n", "19",
            str(TORUS_BIN), mat, "13", str(N_MAX),
            sm_str, sm_str, "0.1", str(node_cap), f"{pad:.5f}", str(out_dir), "smooth", "o2",
        ],
        text=True,
        capture_output=True,
    )
    t_search = time.time() - t0
    s_line = rs.stdout.strip()
    rec = {
        "material": mat,
        "sm": sm_str,
        "s1": s1_str,
        "s2": s2_str,
        "width": round(float(s2_str) - float(s1_str), 6),
        "pad": pad,
        "node_cap": node_cap,
        "search_sec": round(t_search, 3),
        "search_line": s_line,
        "certified": False,
    }
    print(f"[{mat} [{s1_str},{s2_str}] pad={pad:.5f} cap={node_cap}] search {t_search:.2f}s -> {s_line}", flush=True)
    if "CERT_NO_ZERO" not in s_line or not cfile.exists():
        return rec

    sha = hashlib.sha256(cfile.read_bytes()).hexdigest()
    t1 = time.time()
    rc = subprocess.run(
        ["taskset", "-c", "4,5", "nice", "-n", "19", str(CHECK_BIN), mat, str(cfile), s1_str, s2_str],
        text=True,
        capture_output=True,
    )
    t_check = time.time() - t1
    c_out = rc.stdout.strip()
    rec["check_rc"] = rc.returncode
    rec["check_sec"] = round(t_check, 3)
    rec["check_output"] = c_out
    rec["cert_sha256"] = sha
    rec["certified"] = rc.returncode == 0
    summary_line = [ln for ln in c_out.splitlines() if " strip [" in ln]
    rec["summary_line"] = summary_line[0] if summary_line else ""
    print(f"  -> check {t_check:.2f}s rc={rc.returncode} sha256={sha[:16]}... {rec['summary_line']}", flush=True)
    return rec


def main() -> None:
    t_global = time.time()
    print("Precomputing exact Z^3 shell coefficients up to N=20000...", flush=True)
    coefs = build_all_coefs(N_MAX)
    decomp = {m: split_smooth(a) for m, a in coefs.items()}

    # Planned ladders per material (informed by Stage-X min|Z|-slack profiles, using 0.005 width at PREREG target
    # and 0.001 width at the deep lower frontier so strip variation E never artificially blocks the torus floor):
    # Each entry: (sm_str, s1_str, s2_str, node_cap)
    plans: dict[str, list[tuple[str, str, str, int]]] = {
        "cs": [
            ("2.2400", "2.2375", "2.2425", 1_500_000),  # PREREG target (w=0.005)
            ("2.0400", "2.0375", "2.0425", 1_500_000),  # Stage-X lowest step (w=0.005)
            ("2.0200", "2.0195", "2.0205", 1_800_000),
            ("2.0100", "2.0095", "2.0105", 1_800_000),
            ("2.0050", "2.0045", "2.0055", 1_800_000),
        ],
        "bcc": [
            ("2.3100", "2.3075", "2.3125", 1_500_000),  # PREREG target (w=0.005)
            ("2.2600", "2.2575", "2.2625", 1_500_000),  # Stage-X lowest step (w=0.005)
            ("2.2400", "2.2395", "2.2405", 1_800_000),
            ("2.2300", "2.2295", "2.2305", 1_800_000),
        ],
        "fcc": [
            ("1.9900", "1.9875", "1.9925", 1_500_000),  # PREREG target (w=0.005)
            ("1.9400", "1.9375", "1.9425", 1_500_000),
            ("1.9150", "1.9145", "1.9155", 1_800_000),
            ("1.9050", "1.9045", "1.9055", 1_800_000),
        ],
        "cuprite": [
            ("2.1000", "2.0995", "2.1005", 4_500_000),  # PREREG target (w=0.001, tight pad ~0.0016)
            ("2.0950", "2.0945", "2.0955", 4_000_000),
        ],
        "perovA": [
            ("2.4500", "2.4475", "2.4525", 1_500_000),  # PREREG target (w=0.005)
            ("2.3000", "2.2975", "2.3025", 1_500_000),
            ("2.2500", "2.2495", "2.2505", 2_000_000),  # Stage-X lowest step (w=0.001)
            ("2.2400", "2.2395", "2.2405", 2_000_000),
        ],
        "perovB": [
            ("1.9700", "1.9675", "1.9725", 1_500_000),  # PREREG target (w=0.005)
            ("1.9200", "1.9195", "1.9205", 1_800_000),
            ("1.9000", "1.8995", "1.9005", 1_800_000),
        ],
        "perovO": [
            ("2.0100", "2.0075", "2.0125", 1_500_000),  # PREREG target (w=0.005)
            ("1.9600", "1.9595", "1.9605", 2_000_000),  # Stage-X lowest step (w=0.001)
            ("1.9500", "1.9495", "1.9505", 2_000_000),
        ],
    }

    all_results: dict[str, list[dict]] = {}
    for mat, ladder in plans.items():
        print(f"\n==================== {mat} ====================", flush=True)
        s_list, ns_list = decomp[mat]
        mat_dir = CERT_STORE / mat
        mat_recs = []
        for sm_str, s1_str, s2_str, cap in ladder:
            sm = float(sm_str)
            w = round(float(s2_str) - float(s1_str), 6)
            pad = compute_tight_pad(mat, s_list, ns_list, sm, w)
            rec = run_step(mat, sm_str, s1_str, s2_str, pad, cap, mat_dir)
            mat_recs.append(rec)
            if not rec["certified"]:
                print(f"  [{mat}] frontier reached at [{s1_str},{s2_str}] (not certified within cap={cap}); stopping descent.", flush=True)
                break
        all_results[mat] = mat_recs

    # End-to-end control checks (--plant, drop_leaf, --sound) on cs 2.2400 and perovA 2.4500
    print("\n==================== END-TO-END CONTROLS ====================", flush=True)
    controls_out = []
    for mat, sm_str, s1_str, s2_str in [
        ("cs", "2.2400", "2.2375", "2.2425"),
        ("perovA", "2.4500", "2.4475", "2.4525"),
    ]:
        cfile = CERT_STORE / mat / f"cert_{mat}_{sm_str}.json"
        if cfile.exists():
            for flag, want_rc in [("--plant", 0), ("drop_leaf", 2), ("--sound", 0)]:
                rc = subprocess.run(
                    ["taskset", "-c", "4,5", "nice", "-n", "19", str(CHECK_BIN), mat, str(cfile), s1_str, s2_str, flag],
                    text=True,
                    capture_output=True,
                )
                print(f"[control {mat} {flag}] rc={rc.returncode} (want {want_rc})\n{rc.stdout.strip()}", flush=True)
                assert rc.returncode == want_rc
                controls_out.append({"material": mat, "flag": flag, "rc": rc.returncode, "output": rc.stdout.strip()})

    out_f46 = ROOT / "experiments/F46_non_charges/V2_agy"
    out_f47 = ROOT / "experiments/F47_cristaux_charges/V2_agy"
    out_f46.mkdir(parents=True, exist_ok=True)
    out_f47.mkdir(parents=True, exist_ok=True)

    payload = {
        "total_wall_sec": round(time.time() - t_global, 2),
        "results": all_results,
        "controls": controls_out,
    }
    (out_f46 / "f46_v2_results.json").write_text(
        json.dumps({k: all_results[k] for k in ("cs", "fcc", "bcc")}, indent=2),
        encoding="utf-8",
    )
    (out_f47 / "f47_v2_results.json").write_text(
        json.dumps({k: all_results[k] for k in ("cuprite", "perovA", "perovB", "perovO")}, indent=2),
        encoding="utf-8",
    )
    (out_f46 / "campaign_full_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nALL F46/F47 CAMPAIGN RUNS COMPLETED in {payload['total_wall_sec']:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
