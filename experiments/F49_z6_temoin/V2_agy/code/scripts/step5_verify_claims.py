#!/usr/bin/env python3
"""Step 5 helper: Measure claims in PREREG.md, ADDENDUM_1.md, RESULT.md, and code comments.

All outputs and temporary certificates stay strictly inside
$OUT/.
Budget: < 90 seconds under taskset -c 2,3.
"""

import hashlib
import os
import subprocess
import time
import flint

WORKTREE = "$REPO"
CRATE_DIR = os.path.join(WORKTREE, "rust/frustopt")
OUT_DIR = "$OUT"
TARGET_DIR = os.path.join(OUT_DIR, "target")
CERTS_OUT = os.path.join(OUT_DIR, "outputs/repro_certs")


def run_cmd(args: list[str], cwd: str = WORKTREE) -> tuple[int, str]:
    env = os.environ.copy()
    env["CARGO_TARGET_DIR"] = TARGET_DIR
    env["CARGO_BUILD_JOBS"] = "2"
    env["LC_ALL"] = "C"
    p = subprocess.run(
        ["taskset", "-c", "2,3"] + args,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    return p.returncode, p.stdout


def primes_upto(m: int) -> list[int]:
    out = []
    for p in range(2, m + 1):
        if all(p % q != 0 for q in range(2, int(p**0.5) + 1)):
            out.append(p)
    return out


def is_smooth(n: int, prs: list[int]) -> bool:
    r = n
    for p in prs:
        while r % p == 0:
            r //= p
    return r == 1


def r6_jacobi_py(n_max: int) -> list[int]:
    acc = [0] * (n_max + 1)
    for d in range(1, n_max + 1):
        cd = 1 if (d & 3) == 1 else (-1 if (d & 3) == 3 else 0)
        d2 = d * d
        e = 1
        for n in range(d, n_max + 1, d):
            ce = 1 if (e & 3) == 1 else (-1 if (e & 3) == 3 else 0)
            acc[n] += (16 * ce - 4 * cd) * d2
            e += 1
    return acc


def main() -> None:
    t0 = time.perf_counter()
    os.makedirs(CERTS_OUT, exist_ok=True)

    # 1. Build torus_g and cert_check_g into TARGET_DIR
    rc, out = run_cmd(["cargo", "build", "--offline", "--release", "--bin", "torus_g", "--bin", "cert_check_g"], cwd=CRATE_DIR)
    assert rc == 0, f"Build failed:\n{out}"
    torus_bin = os.path.join(TARGET_DIR, "release/torus_g")
    check_bin = os.path.join(TARGET_DIR, "release/cert_check_g")
    print(f"[1] Built torus_g and cert_check_g in {time.perf_counter() - t0:.2f}s")

    # 2. Compute exact strip term E, smooth term counts, search slacks, and checker slacks in Arb
    flint.ctx.prec = 256
    pi = flint.arb.pi()
    c_up = (flint.arb(5) * pi * pi) / flint.arb(2)
    r6 = r6_jacobi_py(20000)
    pr13 = primes_upto(13)
    smooth13 = [n for n in range(1, 20001) if is_smooth(n, pr13)]
    nonsmooth13 = [n for n in range(1, 20001) if not is_smooth(n, pr13)]
    print(f"\n[2] 13-smooth integers in 1..=20000: {len(smooth13)} (non-smooth: {len(nonsmooth13)})")

    print("\n    Strip term E and slack breakdown (M=13, N=20000, hw=0.0025):")
    for s_str in ["3.90", "3.85", "3.80", "3.75", "3.70", "3.65", "3.60", "3.55", "3.50", "3.4714"]:
        s_mid = flint.arb(s_str)
        s1 = s_mid - flint.arb("0.0025")
        hw = flint.arb("0.0025")
        e_smooth = sum((flint.arb(r6[n]) * (flint.arb(n) ** (-s1)) * flint.arb(n).log() * hw for n in smooth13 if n > 1), flint.arb(0))
        e_all = sum((flint.arb(r6[n]) * (flint.arb(n) ** (-s1)) * flint.arb(n).log() * hw for n in range(2, 20001)), flint.arb(0))
        ns_s1 = sum((flint.arb(r6[n]) * (flint.arb(n) ** (-s1)) for n in nonsmooth13), flint.arb(0))
        tu_s1 = c_up * (flint.arb(20000) ** (flint.arb(3) - s1)) / (s1 - flint.arb(3))
        chk_slack = tu_s1 + ns_s1 + e_smooth
        # Search slack in torus_g at s_mid with pad=0.20:
        ns_mid = sum((flint.arb(r6[n]) * (flint.arb(n) ** (-s_mid)) for n in nonsmooth13), flint.arb(0))
        tu_search = flint.arb("24.67402") * (flint.arb(20000) ** (flint.arb(3) - s_mid)) / (s_mid - flint.arb(3))
        srch_slack = ns_mid + tu_search + flint.arb("1e-7") + flint.arb("0.20")
        print(
            f"    s={s_str:6s} (s1={s1.str(6, radius=False)}): E_smooth={e_smooth.str(6, radius=False)} | "
            f"E_all={e_all.str(6, radius=False)} | search_slack(pad=0.20)={srch_slack.str(6, radius=False)} | "
            f"checker_slack={chk_slack.str(8, radius=False)}"
        )

    # Also check PREREG dry-run non-smooth mode at s=3.70, pad=0:
    s370 = flint.arb("3.70")
    non_m13 = [n for n in range(14, 20001)]
    srch_slack_nonsmooth_370 = (
        sum((flint.arb(r6[n]) * (flint.arb(n) ** (-s370)) for n in non_m13), flint.arb(0))
        + flint.arb("24.67402") * (flint.arb(20000) ** (flint.arb(3) - s370)) / (s370 - flint.arb(3))
        + flint.arb("1e-7")
    )
    print(f"\n    Non-smooth mode search slack at s=3.70, pad=0 (PREREG dry run): {srch_slack_nonsmooth_370.str(6, radius=False)}")

    # 3. Re-run PREREG non-smooth dry run at 3.90 (1167 nodes, <0.2s)
    rc, out = run_cmd([torus_bin, "z6alt", "13", "20000", "3.90", "3.90", "0.1", "2000000", "0"])
    print(f"\n[3] Re-run dry-run non-smooth at 3.90 (rc={rc}): {out.strip()}")

    # 4. Re-run C4 (e8 at 4.60, pad 0.25) and P4 rungs 3.90, 3.85, 3.80, 3.75, 3.70 end-to-end + SHA256 + C3 + --sound + P5(b)
    archived_hashes = {}
    with open(os.path.join(WORKTREE, "experiments/F49_z6_temoin/E3/certs2_sha256.txt"), encoding="utf-8") as f:
        for ln in f:
            h, path = ln.strip().split()
            archived_hashes[os.path.basename(path)] = h

    print("\n[4] End-to-end replay of C4 (e8 4.60) and z6alt rungs 3.90, 3.85, 3.80, 3.75, 3.70:")
    replay_cases = [
        ("e8", "4.60", "4.5975", "4.6025", "0.25"),
        ("z6alt", "3.90", "3.8975", "3.9025", "0.20"),
        ("z6alt", "3.85", "3.8475", "3.8525", "0.20"),
        ("z6alt", "3.80", "3.7975", "3.8025", "0.20"),
        ("z6alt", "3.75", "3.7475", "3.7525", "0.20"),
        ("z6alt", "3.70", "3.6975", "3.7025", "0.20"),
    ]
    for mat, s, s1, s2, pad in replay_cases:
        tr = time.perf_counter()
        rc_s, out_s = run_cmd([torus_bin, mat, "13", "20000", s, s, "0.1", "20000000", pad, CERTS_OUT, "smooth", "o2"])
        cert_name = f"cert_{mat}_{float(s):.4f}.json"
        cert_path = os.path.join(CERTS_OUT, cert_name)
        with open(cert_path, "rb") as cf:
            sha = hashlib.sha256(cf.read()).hexdigest()
        sha_match = sha == archived_hashes.get(cert_name)
        rc_k, out_k = run_cmd([check_bin, mat, cert_path, s1, s2])
        dt = time.perf_counter() - tr
        print(f"  -- {mat} s={s} ({dt:.2f}s): search_rc={rc_s}, check_rc={rc_k}, sha256_match={sha_match}")
        print(f"     search: {out_s.strip()}")
        for ln in out_k.strip().splitlines():
            if "C2_tail" in ln or "strip [" in ln or "STRIP_CERTIFIED" in ln:
                print(f"     check : {ln}")

        if mat == "z6alt":
            rc_pl, out_pl = run_cmd([check_bin, mat, cert_path, s1, s2, "--plant"])
            rc_dl, out_dl = run_cmd([check_bin, mat, cert_path, s1, s2, "drop_leaf"])
            rc_sd, out_sd = run_cmd([check_bin, mat, cert_path, s1, s2, "--sound"])
            p5_rcs = []
            for a1, a2 in [("3.4690", "3.4740"), ("3.3852", "3.3902"), ("3.3124", "3.3174")]:
                rc_p5, _ = run_cmd([check_bin, mat, cert_path, a1, a2])
                p5_rcs.append(rc_p5)
            print(f"     controls: --plant rc={rc_pl} (certified=False: {'certified=False' in out_pl}), drop_leaf rc={rc_dl}, --sound rc={rc_sd}, P5(b) rcs={p5_rcs}")

    print(f"\nTotal Step 5 verification time: {time.perf_counter() - t0:.2f}s")


if __name__ == "__main__":
    main()
