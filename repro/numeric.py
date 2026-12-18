#!/usr/bin/env python3
"""Level 1: rerun the certified computations behind the Leech results and compare with the archived outputs.

  python3 -I repro/numeric.py            (packages: pip install --require-hashes -r repro/requirements.lock)

Every script runs on a copy in a temporary directory: the repository is not modified. rc=0 only if all steps pass.
Comparison of a certificate: same JSON if possible ("identical"), otherwise the same verdicts ("same verdicts"):
enclosures may print differently with another FLINT build or processor, the certified yes/no answers must not.
"""
import json, os, re, shutil, subprocess, sys, tempfile, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controls  # noqa: E402  (shared, mutation-tested checks: repro/test_controls.py)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1 = "experiments/F1_leech_zeros"
failures = []


def run(name, cmd, cwd, judge):
    t = time.time()
    p = subprocess.run([sys.executable, "-I", *cmd], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    ok, note = (False, "exit code %d\n%s" % (p.returncode, p.stdout[-2000:])) if p.returncode else judge(p.stdout)
    print(f"{'PASS' if ok else 'FAIL'}  {name}  [{time.time() - t:.0f} s]  {note}", flush=True)
    if not ok:
        failures.append(name)


def same_json(work, name, certificate=True):
    def judge(_):
        new, old = (json.load(open(os.path.join(d, F1, name))) for d in (work, ROOT))
        ok, note = controls.compare_certificate(new, old, certificate)
        return ok, f"{name}: {note}"
    return judge


def line(expected):
    """The output must contain `expected` as a whole line, and no line reporting FAIL / NOT OK / ERROR."""
    return lambda out: (controls.exact_line(out, expected), "expected line: " + expected)


def main():
    import flint, mpmath
    print("python", sys.version.split()[0], "| python-flint", flint.__version__, "| mpmath", mpmath.__version__, flush=True)
    with tempfile.TemporaryDirectory() as work:
        shutil.copytree(os.path.join(ROOT, F1), os.path.join(work, F1))
        # The outputs to recompute are removed from the copy, so a script that writes nothing cannot pass.
        for n in ("zeros_re_gt_12_verified", "certificate", "certificate_1000", "certificate_dominance"):
            os.remove(os.path.join(work, F1, n + ".json"))
        f1 = os.path.join(work, F1)
        run("three zeros, 90 digits, two formulas", ["verify.py"], f1, same_json(work, "zeros_re_gt_12_verified.json", False))
        run("three zeros certified (Arb, argument principle)", ["certify_Z.py"], f1, same_json(work, "certificate.json"))
        run("51 zeros certified (Arb, argument principle)", ["certify_1000.py"], f1, same_json(work, "certificate_1000.json"))
        run("no zero for Re s >= 13.412 (Arb)", ["certify_dominance.py"], f1, same_json(work, "certificate_dominance.json"))
        # The 51 disks stated in Lean, read from the Lean source, tested by another method (Krawczyk).
        src = open(os.path.join(ROOT, "lean/FrustratedOptimality/LeechZeros51.lean"), encoding="utf-8").read()
        body = src.split("def boxes", 1)[1].split(":=", 1)[1].split("]", 1)[0]
        boxes = re.findall(r"\((\d+), (\d+), (\d+), (\d+)\)", body)
        boxes_i = [tuple(int(v) for v in b) for b in boxes]
        geo = controls.disk_errors(boxes_i, re_min=12, expected=51)
        pinned = open(os.path.join(ROOT, "repro/LEAN_BOXES_SHA256")).read().split()[0]
        if controls.boxes_sha256(boxes_i) != pinned:
            geo.append("the 51 disks in LeechZeros51.lean differ from repro/LEAN_BOXES_SHA256")
        if geo:
            failures.append("boxes")
            print("FAIL  Lean disks:", "; ".join(geo[:5]))
        else:
            print("PASS  51 Lean disks: pinned SHA-256, pairwise disjoint, Re s - r > 12 (exact rationals)")
        with open(os.path.join(work, "boxes.txt"), "w") as f:
            f.writelines(" ".join(b) + "\n" for b in boxes)
        run("51 Lean disks, one zero each (Arb, Krawczyk)",
            [os.path.join(ROOT, "lean/leech_m3p_verify_krawczyk.py"), "boxes.txt", os.path.join(ROOT, F1, "zeros_1000.json")],
            work, line("ALL OK 51 / 51"))
        run("hand demonstration, all numbers", [os.path.join(ROOT, "paper/leech_a_la_main_check.py")], work, line("OK"))
    print("RESULT:", "ALL PASS" if not failures else "FAILED: " + "; ".join(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
