"""VR-23 Second Pass — Step 4 & 5: Programmatic verification of every number, rounding,
control, timing, reproduce command, and addendum-deviation disclosure in RESULT_PB_B.md.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
from flint import arb, acb, ctx

PY = sys.executable
DOC = "experiments/PINCE/RESULT_PB_B.md"


def verify_section1_table_and_conditions(text: str) -> None:
    print("=== 1. Auditing RESULT_PB_B.md §1 (Certified brackets, upward-rounded radii, dual conditions) ===")
    checks = [
        ("experiments/PINCE/PB/B/B0_cscl_11.json", 0, "+0,0076591314287563", "3e-28", "3·10⁻²⁸"),
        ("experiments/PINCE/PB/B/B0_cscl_11.json", 1, "−0,0075861581734336", "4e-28", "4·10⁻²⁸"),
        ("experiments/PINCE/PB/B/B2_cscl_7_11_19.json", 0, "+0,0108017380616337", "4e-28", "4·10⁻²⁸"),
        ("experiments/PINCE/PB/B/B2_cscl_7_11_19.json", 1, "−0,0106961684236386", "4e-28", "4·10⁻²⁸"),
        ("experiments/PINCE/PB/B/B1_nacl_bracket.json", 0, "+0,095770295471", "6e-13", "6·10⁻¹³"),
        ("experiments/PINCE/PB/B/B1_nacl_bracket.json", 1, "−0,085552474735", "7e-13", "7·10⁻¹³"),
    ]
    ctx.prec = 256
    for path, idx, mid_fr, rad_num, rad_fr in checks:
        d = json.load(open(path))
        v = arb(d["values"][idx]["value_re"])
        assert mid_fr in text, f"Missing midpoint {mid_fr} in RESULT_PB_B.md"
        assert rad_fr in text, f"Missing radius {rad_fr} in RESULT_PB_B.md"
        json_rad = float(v.rad())
        doc_rad = float(rad_num)
        assert doc_rad >= json_rad, f"Radius rounded DOWNWARD: doc {doc_rad} < json {json_rad}"
        # Check midpoint rounding to displayed decimals
        mid_ascii = mid_fr.replace("−", "-").replace(",", ".")
        dec_places = len(mid_ascii.split(".")[1])
        json_mid = float(v.mid())
        assert f"{json_mid:+.{dec_places}f}" == mid_ascii, f"Midpoint rounding mismatch: {json_mid:+.{dec_places}f} != {mid_ascii}"
        print(f"  OK: {os.path.basename(path)}[{idx}] -> {mid_fr} ± {rad_fr} (doc_rad {doc_rad:.2e} >= json_rad {json_rad:.2e})")

    # Check dual conditions in §1
    sec1 = text.split("## 2.")[0]
    assert "Conséquence, à deux conditions" in sec1, "Missing dual-condition header in §1"
    assert "relation de Hecke" in sec1 and "Righetti" in sec1 and "arXiv:1601.05212" in sec1, "Missing Hecke or Righetti in §1"
    print("  OK: Both conditions (Hecke relation and Righetti Th. B) explicitly named in §1.")


def verify_section2_controls(text: str) -> None:
    print("\n=== 2. Auditing RESULT_PB_B.md §2 (Controls C-direct, C-vac, C-mut, C-mut2, C-fourier) ===")
    ctx.prec = 256
    # C-direct CsCl {11}
    cd11 = arb(json.load(open("experiments/PINCE/PB/B/Cdirect_cscl_11.json"))["values"][0]["value_re"])
    assert f"{float(cd11.mid()):.15f}".replace("-", "−").replace(".", ",") in text
    # C-direct CsCl {7,11,19}
    cd2 = arb(json.load(open("experiments/PINCE/PB/B/Cdirect_cscl_7_11_19.json"))["values"][0]["value_re"])
    assert f"{float(cd2.mid()):.15f}".replace("-", "−").replace(".", ",") in text
    # C-direct NaCl {3,5,11,17,29} at s=3
    b1_s3 = arb(json.load(open("experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json"))["values"][2]["value_re"])
    assert "−4,03153489284 ± 2·10⁻¹²" in text
    assert 2e-12 >= float(b1_s3.rad()), f"B1 s=3 radius rounded downward: 2e-12 < {float(b1_s3.rad())}"
    print(f"  OK: B1 s=3 radius {float(b1_s3.rad()):.2e} rounded UPWARD to 2e-12.")

    # C-direct float outputs
    cdir_txt = open("experiments/PINCE/PB/cdirect_float_output.txt").read()
    for val in ("-0.155744710334", "-0.147210978415", "-4.031534892835", "-4.788443713891"):
        val_fr = val.replace("-", "−").replace(".", ",")
        assert val in cdir_txt and val_fr in text, f"Mismatch on C-direct float value {val}"
    print("  OK: All four C-direct float N=300,000 sums match cdirect_float_output.txt.")

    # C-vac Newton step
    cv = json.load(open("experiments/PINCE/PB/B/Cvac_nacl.json"))["values"]
    z0 = acb(arb(cv[0]["value_re"]), arb(cv[0]["value_im"]))
    zp = acb(arb(cv[1]["value_re"]), arb(cv[1]["value_im"]))
    zm = acb(arb(cv[2]["value_re"]), arb(cv[2]["value_im"]))
    h = arb("1e-20")
    deriv = (zp - zm) / (2 * h)
    abs_z0 = float(abs(z0).mid())
    newton = float(abs(z0 / deriv).mid())
    print(f"  OK: C-vac |Z(s0)| = {abs_z0:.3e} (doc: 3,1e-14), Z'(s0) = {float(deriv.real.mid()):.2f} {float(deriv.imag.mid()):+.2f}i, Newton = {newton:.3e} (doc: 4,7e-15)")
    assert abs(abs_z0 - 3.1e-14) < 0.05e-14
    assert abs(newton - 4.7e-15) < 0.05e-15

    # C-mut count in check_output.txt
    chk_lines = [ln for ln in open("experiments/PINCE/PB/B/check_output.txt").read().splitlines() if ln.strip()]
    mut_refused = [ln for ln in chk_lines if ln.startswith("B/mutants/") and "REFUSE" in ln]
    acc_lines = [ln for ln in chk_lines if "ACCEPT" in ln]
    assert len(mut_refused) == 33 and len(acc_lines) == 4
    print(f"  OK: check_output.txt records 4 ACCEPT lines and {len(mut_refused)}/33 refused mutants.")


def verify_section4_and_5_timings_repro_deviations(text: str) -> None:
    print("\n=== 3. Auditing RESULT_PB_B.md §4 (Timings & Reproduce commands) and §5 (Addendum deviations) ===")
    b0_t = [r["seconds"] for r in json.load(open("experiments/PINCE/PB/B/B0_cscl_11.json"))["values"]]
    b2_t = sum(r["seconds"] for r in json.load(open("experiments/PINCE/PB/B/B2_cscl_7_11_19.json"))["values"])
    t_txt = open("experiments/PINCE/PB/B/B1_nacl_time.txt").read()
    u_sec = float(re.search(r"User time \(seconds\): ([0-9.]+)", t_txt).group(1))
    s_sec = float(re.search(r"System time \(seconds\): ([0-9.]+)", t_txt).group(1))
    elapsed = re.search(r"Elapsed .*?: ([0-9:]+)", t_txt).group(1)
    core_h = (u_sec + s_sec) / 3600.0
    print(f"  OK: Timings -> B0={b0_t}s (<1s/pt), B2={b2_t:.1f}s (doc: 120s), B1 elapsed={elapsed} (doc: 1 h 26), CPU={core_h:.2f} core-h ({core_h/3:.2f}/pt, doc: 3,4 & 1,1)")
    assert all(t < 1.0 for t in b0_t) and abs(b2_t - 120.0) < 1.0 and elapsed.startswith("1:26:") and abs(round(core_h, 1) - 3.4) < 1e-9

    # Test reproduce workflow end-to-end in our own scratch directory under V2_agy_B2/repro_test
    repro_dir = "experiments/PINCE/PB/V2_agy_B2/repro_test"
    os.makedirs(repro_dir, exist_ok=True)
    b0_out = os.path.abspath(os.path.join(repro_dir, "B0.json"))
    # Run from experiments/PINCE as written in RESULT_PB_B.md §4:
    p1 = subprocess.run([PY, "-I", "PB/pb_stageB.py", "cscl", "11", b0_out, "1.873", "1.893"], cwd="experiments/PINCE", capture_output=True, text=True, timeout=60)
    p2 = subprocess.run([PY, "-I", "PB/pb_check.py", b0_out], cwd="experiments/PINCE", capture_output=True, text=True, timeout=30)
    p3 = subprocess.run([PY, "-I", "PB/pb_check.py", "PB/B/B1_nacl_3_5_11_17_29.json", "1.79", "1.815"], cwd="experiments/PINCE", capture_output=True, text=True, timeout=30)
    p4 = subprocess.run([PY, "-I", "PB/pb_mutants.py", b0_out, "B0"], cwd="experiments/PINCE", capture_output=True, text=True, timeout=30)
    assert p1.returncode == 0 and p2.returncode == 0 and p3.returncode == 0 and p4.returncode == 0
    gen_muts = sorted(os.listdir(os.path.join(repro_dir, "mutants")))
    assert len(gen_muts) == 11
    shutil.rmtree(repro_dir)
    print(f"  OK: All reproduce commands in RESULT_PB_B.md §4 work from experiments/PINCE/ (generated {len(gen_muts)} mutants in scratch).")

    # Check addendum deviations (F5) in §5
    sec5 = text.split("## 5.")[1]
    assert "acb.integral" in sec5 and "Gauss–Legendre" in sec5 and "128 bits" in sec5
    assert "200 000" in sec5 and "300 000" in sec5 and "sans borne de troncature rigoureuse" in sec5
    assert "C-fourier" in sec5
    print("  OK: All three addendum deviations (GL vs acb.integral + 128-bit B1; C-direct float N=300,000 without rigorous truncation bound; C-fourier threshold) are explicitly disclosed in §5.")


if __name__ == "__main__":
    doc_text = open(DOC).read()
    verify_section1_table_and_conditions(doc_text)
    verify_section2_controls(doc_text)
    verify_section4_and_5_timings_repro_deviations(doc_text)
