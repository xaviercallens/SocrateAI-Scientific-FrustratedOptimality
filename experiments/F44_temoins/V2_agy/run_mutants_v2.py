#!/usr/bin/env python3
"""Independent V2 Mutant Suite targeting Claude's 7 added materials & q_max scaling (commit cf2b92a).

Verifier: Antigravity / Gemini (2026-12-22).
Compiles temporary mutated copies of cert_check_g.rs inside /tmp/v2_mutants_build (never touches repo!),
and evaluates EACH mutant against:
  (a) `rustc --test` (unit tests of cert_check_g.rs), AND
  (b) runtime execution of `cert_check_g` on genuine valid certificates for `cs`, `fcc`, `bcc`, `cuprite`,
      `perovA`, `perovB`, `perovO`.

Tests:
  - Baseline: unmodified cf2b92a passes all unit tests + certifies baseline strips + rejects pad=0 cs cert.
  - Q1: q_max removed from tail_upper ONLY (kept in C2 lower_bound) -> MUST FAIL C2.
  - Q2: q_max removed from C2 lower_bound ONLY + tail_upper halved to 2.0 on perovA -> DEMONSTRATES weakened C2 lets unsound half-tail pass!
  - M1: q_max = 1.0 on perovA/B/O (in Material::q_max, affecting BOTH sides equally) -> tests whether cf2b92a catches the exact mutant named in CONSIGNE §1.4!
  - M2: Cuprite Cu charge flipped (-1 -> +1, breaks cell neutrality).
  - M3: PerovO offset changed (1,1,0) -> (1,0,0) (empty Wyckoff 3d origin).
  - M4: FCC parity flipped (even -> odd).
  - M5: BCC parity check drops z coordinate.
  - M6: Cuprite mod-4 Cu site (3,3,1) -> (3,3,3) (breaks tetrahedral symmetry).
  - M7: PerovB global sign flip (2->-2, 4->-4, -2->2).
"""
import os
import shutil
import subprocess
import sys
import tempfile
import time

WT = "/home/antigravity/wt_cert_check_v2"
SRC = os.path.join(WT, "rust/frustopt/src/bin/cert_check_g.rs")
TORUS_G = os.path.join(WT, "rust/frustopt/target/release/torus_g")
CHECK_G = os.path.join(WT, "rust/frustopt/target/release/cert_check_g")
WORK = "/tmp/v2_mutants_build"


def run_cmd(cmd, cwd=None):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout, round(time.time() - t0, 2)


LIB_RS = os.path.join(WT, "rust/frustopt/src/lib.rs")
LIB_RLIB = os.path.join(WORK, "libfrustopt.rlib")


def build_lib():
    rc, out, _ = run_cmd(["rustc", "--edition", "2021", "--crate-type", "lib", "--crate-name", "frustopt", "-O", LIB_RS, "-o", LIB_RLIB])
    assert rc == 0, f"Compile frustopt lib failed:\n{out}"


def compile_mutant(name: str, code: str):
    mdir = os.path.join(WORK, name)
    os.makedirs(mdir, exist_ok=True)
    rs = os.path.join(mdir, "cert_check_g.rs")
    bin_run = os.path.join(mdir, "cert_check_g")
    bin_test = os.path.join(mdir, "cert_check_g_test")
    with open(rs, "w") as f:
        f.write(code)
    common = ["--edition", "2021", "-O", "--extern", f"frustopt={LIB_RLIB}", "-L", WORK]
    rc1, out1, _ = run_cmd(["rustc", *common, rs, "-o", bin_run])
    assert rc1 == 0, f"Compile bin failed for {name}:\n{out1}"
    rc2, out2, _ = run_cmd(["rustc", *common, "--test", rs, "-o", bin_test])
    assert rc2 == 0, f"Compile test failed for {name}:\n{out2}"
    return bin_run, bin_test


def patch_once(src: str, old: str, new: str, label: str) -> str:
    cnt = src.count(old)
    assert cnt == 1, f"Patch {label}: expected 1 occurrence of target, found {cnt}"
    return src.replace(old, new, 1)


def main():
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK, exist_ok=True)
    build_lib()
    certs_dir = os.path.join(WORK, "certs")
    os.makedirs(certs_dir, exist_ok=True)

    print("=== [0] GENERATE VALID CERTIFICATES FOR MUTANT TESTING ===")
    # Include tight strips below dominance for cs (2.24) AND strips for all 7 materials!
    gen_specs = [
        ("cs",      "2.24", "0.02", "2.2395", "2.2405"),
        ("cs_pad0", "2.24", "0.0",  "2.2395", "2.2405"),
        ("fcc",     "2.06", "0.02", "2.0595", "2.0605"),
        ("bcc",     "2.38", "0.02", "2.3795", "2.3805"),
        ("cuprite", "2.18", "0.02", "2.1795", "2.1805"),
        ("perovA",  "2.52", "0.02", "2.5195", "2.5205"),
        ("perovB",  "2.05", "0.03", "2.0495", "2.0505"),
        ("perovO",  "2.09", "0.02", "2.0895", "2.0905"),
    ]
    cert_files = {}
    for label, sig, pad, s1, s2 in gen_specs:
        mat = "cs" if label == "cs_pad0" else label
        sub = os.path.join(certs_dir, label)
        os.makedirs(sub, exist_ok=True)
        rc, out, sec = run_cmd([TORUS_G, mat, "13", "20000", sig, sig, "0.1", "2000000", pad, sub, "smooth", "o2"])
        assert rc == 0 and "CERT_NO_ZERO" in out, f"Failed generating {label}:\n{out}"
        cfile = os.path.join(sub, f"cert_{mat}_{float(sig):.4f}.json")
        assert os.path.exists(cfile)
        cert_files[label] = (mat, cfile, s1, s2)
        rc_c, out_c, sec_c = run_cmd([CHECK_G, mat, cfile, s1, s2])
        last_line = [l for l in out_c.strip().splitlines() if l.strip()][-1]
        print(f"  {label:8s} ({sig}, pad={pad}): search={sec}s | baseline check rc={rc_c} ({sec_c}s) | {last_line}")
        if label == "cs_pad0":
            assert rc_c != 0 and "certified=False" in out_c, f"Expected cs pad=0 to be REJECTED!\n{out_c}"
        else:
            assert rc_c == 0 and "certified=True" in out_c, f"Expected {label} baseline to PASS!\n{out_c}"

    orig = open(SRC).read()

    # Build all mutants against unmodified cf2b92a
    mutants = []

    # Q1: q_max removed from tail_upper ONLY (kept on C2 lower bound)
    q1 = patch_once(
        orig,
        "(factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0))).scale(mat.q_max())",
        "(factor * pi.scale(4.0) * pwr / (two_s - Iv::point(3.0)))",
        "Q1",
    )
    mutants.append(("Q1_no_qmax_on_tail_upper", q1, ["perovA", "cuprite"], "C2 MUST REJECT"))

    # Q2: q_max removed from C2 lower_bound ONLY, AND tail_upper silently halved to 2.0 on perovA!
    q2 = patch_once(
        orig,
        "let qm = mat.q_max() as u128;",
        "let qm = 1u128;",
        "Q2a",
    )
    q2 = patch_once(
        q2,
        "(pi.scale(4.0) * (t1 - t2 + t3)).scale(self.mat.q_max())",
        "(pi.scale(4.0) * (t1 - t2 + t3))",
        "Q2b",
    )
    q2 = patch_once(
        q2,
        "Material::PerovA | Material::PerovB | Material::PerovO => 4.0,",
        "Material::PerovA | Material::PerovB | Material::PerovO => 2.0,",
        "Q2c",
    )
    mutants.append(("Q2_qmax_only_on_tail_unsound_half_perov", q2, ["perovA"], "EXPOSES WEAKENED C2 (accepts 2x-too-small tail!)"))

    # M1: q_max = 1.0 on perovskite (CONSIGNE §1.4 exact mutant!)
    m1 = patch_once(
        orig,
        "Material::PerovA | Material::PerovB | Material::PerovO => 4.0,",
        "Material::PerovA | Material::PerovB | Material::PerovO => 1.0,",
        "M1",
    )
    mutants.append(("M1_perov_qmax_1_both_sides", m1, ["perovA", "perovB"], "TEST WHETHER cf2b92a CATCHES q_max=1 ON PEROV"))

    # M2: Cuprite Cu charge inverted (-1 -> +1, breaks neutrality)
    m2 = patch_once(
        orig,
        "(1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => -1,",
        "(1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => 1,",
        "M2",
    )
    mutants.append(("M2_cuprite_cu_charge_flipped", m2, ["cuprite"], "MUST REJECT"))

    # M3: PerovO wrong parity offset (1,1,0) -> (1,0,0) (empty Wyckoff 3d site!)
    m3 = patch_once(
        orig,
        "Material::PerovO => (1, 1, 0),",
        "Material::PerovO => (1, 0, 0),",
        "M3",
    )
    mutants.append(("M3_perovO_wrong_offset_100", m3, ["perovO"], "MUST REJECT"))

    # M4: FCC parity flipped (even -> odd)
    m4 = patch_once(
        orig,
        "if (x + y + z).rem_euclid(2) == 0 { 1 } else { 0 }",
        "if (x + y + z).rem_euclid(2) == 1 { 1 } else { 0 }",
        "M4",
    )
    mutants.append(("M4_fcc_parity_odd", m4, ["fcc"], "MUST REJECT"))

    # M5: BCC parity check drops z coordinate
    m5 = patch_once(
        orig,
        "if x.rem_euclid(2) == y.rem_euclid(2) && y.rem_euclid(2) == z.rem_euclid(2) { 1 } else { 0 }",
        "if x.rem_euclid(2) == y.rem_euclid(2) { 1 } else { 0 }",
        "M5",
    )
    mutants.append(("M5_bcc_drops_z_parity", m5, ["bcc"], "MUST REJECT"))

    # M6: Cuprite wrong mod-4 Cu site (3,3,1) -> (3,3,3)
    m6 = patch_once(
        orig,
        "(1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => -1,",
        "(1, 1, 1) | (3, 3, 3) | (3, 1, 3) | (1, 3, 3) => -1,",
        "M6",
    )
    mutants.append(("M6_cuprite_wrong_mod4_site", m6, ["cuprite"], "MUST REJECT"))

    # M7: PerovB global sign flip (2->-2, 4->-4, -2->2)
    m7 = patch_once(
        orig,
        """                                    0 => 2,
                                    3 => 4,
                                    2 => -2,""",
        """                                    0 => -2,
                                    3 => -4,
                                    2 => 2,""",
        "M7",
    )
    mutants.append(("M7_perov_global_sign_flip", m7, ["perovB"], "UNIT TEST REJECTS (|Z| invariant at runtime)"))

    # M6b: Cuprite drops one Cu site (3,3,1) -> non-neutral, non-equivalent!
    m6b = patch_once(
        orig,
        "(1, 1, 1) | (3, 3, 1) | (3, 1, 3) | (1, 3, 3) => -1,",
        "(1, 1, 1) | (3, 1, 3) | (1, 3, 3) => -1,",
        "M6b",
    )
    mutants.append(("M6b_cuprite_missing_cu_site", m6b, ["cuprite"], "MUST REJECT (non-neutral 3 Cu)"))

    # M8: CS charge set to 2 while q_max remains 1 (unsound 2x-too-small tail on cs!)
    m8 = patch_once(
        orig,
        "Material::Cs => 1,",
        "Material::Cs => 2,",
        "M8",
    )
    mutants.append(("M8_cs_charge_2_qmax_1", m8, ["cs"], "UNIT TEST REJECTS; TESTS WHETHER C2 CATCHES |a(n)| > q_max*r3(n)"))

    print("\n=== [1] EXECUTING ALL 9 MUTANTS AGAINST UNMODIFIED cf2b92a ===")
    for mname, mcode, targets, note in mutants:
        bin_run, bin_test = compile_mutant(mname, mcode)
        rc_t, out_t, _ = run_cmd([bin_test])
        t_summary = [l for l in out_t.splitlines() if "test result:" in l]
        t_line = t_summary[-1] if t_summary else f"rc={rc_t}"
        print(f"\n--- MUTANT {mname} ({note}) ---")
        print(f"  unit_tests: rc={rc_t} | {t_line}")
        for t in targets:
            mat, cfile, s1, s2 = cert_files[t]
            rc_r, out_r, sec_r = run_cmd([bin_run, mat, cfile, s1, s2])
            c2_lines = [l for l in out_r.splitlines() if "C2_tail" in l]
            verdict_lines = [l for l in out_r.splitlines() if "certified=" in l or "CONTROL FAILED" in l]
            print(f"  runtime({t}): rc={rc_r} ({sec_r}s) | C2={c2_lines[0] if c2_lines else 'N/A'}")
            print(f"               verdict={verdict_lines[-1] if verdict_lines else out_r.strip().splitlines()[-1]}")

    print("\nDONE MUTANT SUITE")


if __name__ == "__main__":
    main()
