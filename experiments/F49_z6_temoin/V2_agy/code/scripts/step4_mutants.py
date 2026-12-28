#!/usr/bin/env python3
"""Step 4: Negative controls (mutation testing) on an isolated copy of rust/frustopt.

Never touches the repository worktree. Copies rust/frustopt to
$OUT/mutants/frustopt, runs a baseline
check, applies 7 distinct mutants of the 134 added lines (none already named in
z6alt_coefficients_and_tail), runs cargo test --offline --release --bin cert_check_g
-- --test-threads 1 under taskset -c 2,3, restores the original file after each mutant,
and computes exact numerical explanations for all surviving mutants.
"""

import os
import shutil
import subprocess
import time
import flint

WORKTREE_CRATE = "$REPO/rust/frustopt"
WORKTREE_ROOT = "$REPO"
MUTANT_ROOT = "$OUT/mutants"
MUTANT_CRATE = os.path.join(MUTANT_ROOT, "frustopt")
MUTANT_TARGET = os.path.join(MUTANT_ROOT, "target")
CERT_RS = os.path.join(MUTANT_CRATE, "src/bin/cert_check_g.rs")


MUTANTS = [
    (
        "M1_swap_chi_e_and_chi_d",
        "Swap chi(e) and chi(d) in r6_jacobi (line 764)",
        "acc[n] += (16 * chi(e) - 4 * chi(d)) * d2;",
        "acc[n] += (16 * chi(d) - 4 * chi(e)) * d2;",
    ),
    (
        "M2_invert_sign_rule",
        "Invert alternating sign rule in exact_coefs (line 741): (-1)^(n+1) r6(n)",
        "a[n] = if n % 2 == 0 { r6[n] as i128 } else { -(r6[n] as i128) };",
        "a[n] = if n % 2 != 0 { r6[n] as i128 } else { -(r6[n] as i128) };",
    ),
    (
        "M3_plus_second_divisor_sum",
        "Flip -4*chi(d) to +4*chi(d) in r6_jacobi (line 764)",
        "acc[n] += (16 * chi(e) - 4 * chi(d)) * d2;",
        "acc[n] += (16 * chi(e) + 4 * chi(d)) * d2;",
    ),
    (
        "M4_c2_lower_const_8_to_14",
        "Replace C2 lower-bound constant 8.0 by 14.0 (invalid lower bound: r6(1)/1^2 = 12 < 14, r6(4389)/4389^2 = 10.334 < 14) (line 1022)",
        "(iv_pow(n1, Iv::point(3.0) - sig) / (sig - Iv::point(3.0))).scale(8.0)",
        "(iv_pow(n1, Iv::point(3.0) - sig) / (sig - Iv::point(3.0))).scale(14.0)",
    ),
    (
        "M5_upper_tail_N_plus_1",
        "Replace N^(3-sig) by (N+1)^(3-sig) in tail_upper (unsound integral direction) (line 841)",
        "let pwr = iv_pow(Iv::point(n_max as f64), Iv::point(3.0) - sig);",
        "let pwr = iv_pow(Iv::point((n_max + 1) as f64), Iv::point(3.0) - sig);",
    ),
    (
        "M6_c2_guard_zeroed",
        "Disable Z6Alt C2 lower bound completely (empty N..2N counts and 0.0 beyond-2N factor) (lines 967-970, 1022)",
        """            Material::Z6Alt => {
                let r6 = r6_jacobi(two_n);
                for n in (n_max + 1)..=two_n {
                    counts.push((n, r6[n]));
                }
            }""",
        """            Material::Z6Alt => {}""",
    ),
    (
        "M7_s_min_3_to_2",
        "Lower Z6Alt s_min from 3/1 to 2/1 (below abscissa of absolute convergence 3) (line 541)",
        "Material::Z6Alt => Rat { num: 3, den: 1 },",
        "Material::Z6Alt => Rat { num: 2, den: 1 },",
    ),
]


def run_cargo_test() -> tuple[int, float, str]:
    env = os.environ.copy()
    env["CARGO_TARGET_DIR"] = MUTANT_TARGET
    env["CARGO_BUILD_JOBS"] = "2"
    t0 = time.perf_counter()
    proc = subprocess.run(
        [
            "taskset",
            "-c",
            "2,3",
            "cargo",
            "test",
            "--offline",
            "--release",
            "--bin",
            "cert_check_g",
            "--",
            "--test-threads",
            "1",
        ],
        cwd=MUTANT_CRATE,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    dt = time.perf_counter() - t0
    return proc.returncode, dt, proc.stdout


def main() -> None:
    if os.path.exists(MUTANT_CRATE):
        shutil.rmtree(MUTANT_CRATE)
    os.makedirs(MUTANT_ROOT, exist_ok=True)
    shutil.copytree(WORKTREE_CRATE, MUTANT_CRATE)

    with open(CERT_RS, "r", encoding="utf-8") as f:
        orig_src = f.read()

    print("=== Baseline on clean crate copy ===")
    rc0, dt0, out0 = run_cargo_test()
    print(f"Baseline exit={rc0} ({dt0:.2f}s)")
    for line in out0.splitlines():
        if "test result:" in line:
            print(" ", line)
    assert rc0 == 0, f"Baseline failed:\n{out0}"

    results = []
    for name, desc, target, replacement in MUTANTS:
        print(f"\n=== {name}: {desc} ===")
        count = orig_src.count(target)
        assert count == 1, f"Target for {name} appeared {count} times (expected 1)"
        mut_src = orig_src.replace(target, replacement, 1)
        if name == "M6_c2_guard_zeroed":
            t2 = "(iv_pow(n1, Iv::point(3.0) - sig) / (sig - Iv::point(3.0))).scale(8.0)"
            assert mut_src.count(t2) == 1
            mut_src = mut_src.replace(
                t2,
                "(iv_pow(n1, Iv::point(3.0) - sig) / (sig - Iv::point(3.0))).scale(0.0)",
                1,
            )
        with open(CERT_RS, "w", encoding="utf-8") as f:
            f.write(mut_src)
        try:
            rc, dt, out = run_cargo_test()
        finally:
            with open(CERT_RS, "w", encoding="utf-8") as f:
                f.write(orig_src)

        status = "CAUGHT (test failed)" if rc != 0 else "SURVIVED (all 13 tests passed)"
        print(f"Result: {status} | exit={rc} | time={dt:.2f}s")
        relevant = [
            ln
            for ln in out.splitlines()
            if ("FAILED" in ln or "panicked at" in ln or "test result:" in ln or "must be positive" in ln or "assertion" in ln)
        ]
        for ln in relevant[:8]:
            print(" ", ln)
        results.append((name, desc, rc, dt))

    # Restore verification & worktree cleanliness check
    with open(CERT_RS, "r", encoding="utf-8") as f:
        assert f.read() == orig_src, "Copy was not cleanly restored!"
    git_st = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=WORKTREE_ROOT,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    ).stdout
    assert git_st == "", f"Worktree dirty: {git_st}"
    print("\nWorktree cleanliness check (`git status --porcelain`): CLEAN (empty)")

    # Quantitative explanation of every surviving mutant in 256-bit Arb
    flint.ctx.prec = 256
    pi = flint.arb.pi()
    c_up = (flint.arb(5) * pi * pi) / flint.arb(2)

    # Jacobi helper up to 4000
    def r6_upto(m: int) -> list[int]:
        acc = [0] * (m + 1)
        for d in range(1, m + 1):
            cd = 1 if (d & 3) == 1 else (-1 if (d & 3) == 3 else 0)
            d2 = d * d
            e = 1
            for n in range(d, m + 1, d):
                ce = 1 if (e & 3) == 1 else (-1 if (e & 3) == 3 else 0)
                acc[n] += (16 * ce - 4 * cd) * d2
                e += 1
        return acc

    r6_4000 = r6_upto(4000)

    print("\n=== Quantitative Analysis of Surviving Mutants ===")
    s36 = flint.arb(36) / flint.arb(10)
    tu_orig = c_up * (flint.arb(2000) ** (flint.arb(3) - s36)) / (s36 - flint.arb(3))
    s_ex_2000 = sum((flint.arb(r6_4000[n]) * (flint.arb(n) ** (-s36)) for n in range(2001, 4001)), flint.arb(0))
    beyond_8 = flint.arb(8) * (flint.arb(4001) ** (flint.arb(3) - s36)) / (s36 - flint.arb(3))
    beyond_14 = flint.arb(14) * (flint.arb(4001) ** (flint.arb(3) - s36)) / (s36 - flint.arb(3))
    tl_8 = s_ex_2000 + beyond_8
    tl_14 = s_ex_2000 + beyond_14

    print("[M4 explanation] At N=2000, sigma=3.6:")
    print(f"  s_exact (2001..=4000) = {s_ex_2000.str(12, radius=False)}")
    print(f"  beyond (const=8)      = {beyond_8.str(12, radius=False)} -> tl(8)  = {tl_8.str(12, radius=False)}")
    print(f"  beyond (const=14)     = {beyond_14.str(12, radius=False)} -> tl(14) = {tl_14.str(12, radius=False)}")
    print(f"  tail_upper            = {tu_orig.str(12, radius=False)}")
    max_surviving_c = (tu_orig - s_ex_2000) * (s36 - flint.arb(3)) / (flint.arb(4001) ** (flint.arb(3) - s36))
    print(f"  Any C2 constant c < {max_surviving_c.str(8, radius=False)} satisfies tl(c) < tu at (N=2000, sigma=3.6)!")
    print("  Why M4 is NOT equivalent: r6(n) >= 14 n^2 is false (e.g. r6(1)/1^2 = 12, r6(4389)/4389^2 = 10.3339). At run-time on N=20000, sigma=3.5, tl(14) = 0.20077 < 0.34894 = tu, whereas if c=25, C2 would spuriously abort valid certificates.")

    tu_np1 = c_up * (flint.arb(2001) ** (flint.arb(3) - s36)) / (s36 - flint.arb(3))
    print("\n[M5 explanation] Replacing N^(3-sig) by (N+1)^(3-sig):")
    print(f"  At test point (N=2000, sigma=3.6): tu_orig = {tu_orig.str(12, radius=False)}, tu_M5 = {tu_np1.str(12, radius=False)} (ratio (2001/2000)^(-0.6) = {(tu_np1/tu_orig).str(10, radius=False)})")
    print("  Still > dsum(2001..400000) = 0.25887378 and > tl(8) = 0.183910 because 5*pi^2/2 has a 1.59x cushion over mean pi^3/2.")
    # Counterexample at valid certificate parameters M=2, N=2, sigma=8:
    s8 = flint.arb(8)
    tu_m5_N2_s8 = c_up * (flint.arb(3) ** (flint.arb(3) - s8)) / (s8 - flint.arb(3))
    term_n3_s8 = flint.arb(r6_4000[3]) * (flint.arb(3) ** (-s8))
    true_tail_N2_s8 = sum((flint.arb(r6_4000[n]) * (flint.arb(n) ** (-s8)) for n in range(3, 501)), flint.arb(0))
    print("  Refutation of equivalence (unsoundness at valid C0 parameters M=2, N=2, sigma=8):")
    print(f"    Mutated tail_upper(N=2, sigma=8) = (5*pi^2/2)*3^(-5)/5 = {tu_m5_N2_s8.str(12, radius=False)}")
    print(f"    Single omitted term n=3: r6(3)*3^(-8) = 160/6561       = {term_n3_s8.str(12, radius=False)}")
    print(f"    Partial true tail sum_{{n=3..500}} r6(n)*n^(-8)          = {true_tail_N2_s8.str(12, radius=False)}")
    print("    => M5 underestimates the true tail by 28.4% at (N=2, sigma=8)!")

    print("\n[M6 explanation] Zeroing out Z6Alt's C2 lower bound (tl = 0):")
    print("  Unlike wurtzite_coefficients_and_c2_guard (line 2628: assert!(tu.scale(0.5).hi < tl.lo)), no test for Z6Alt asserts tl > 0 or that C2 rejects a scaled-down Z6Alt tail_upper.")

    print("\n[M7 explanation] Changing Material::Z6Alt.s_min() from 3/1 to 2/1:")
    print("  Material::s_min(), Material::s_ref(), and Material::parse(\"z6alt\") are only called in main(), never in mod tests.")


if __name__ == "__main__":
    main()
