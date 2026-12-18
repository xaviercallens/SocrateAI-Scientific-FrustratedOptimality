#!/usr/bin/env python3
"""Build mutant copies of E8/f18_e8.py (tag prereg/F18-e) under <root>/<name>/ with the same relative layout
(repro/prereg_guard.py, experiments/F18_beyond_lattices/{E7/second_hand_values.json, E8/f18_e8.py}).
Every mutant (and the baseline M0) also gets a SMALL metric grid: phi = pi/2 + 35/1000 only, sigma = 1.1322, 1.1323
(so that a mutant that passes the controls shows its verdict in about 90 s instead of 11 min).
Usage: python3 -I make_mutants.py <clone_root> <out_root>
"""
import json
import os
import shutil
import sys

SRC, ROOT = sys.argv[1], sys.argv[2]
E8 = open(os.path.join(SRC, "experiments/F18_beyond_lattices/E8/f18_e8.py")).read()
SH = json.load(open(os.path.join(SRC, "experiments/F18_beyond_lattices/E7/second_hand_values.json")))
GUARD = os.path.join(SRC, "repro/prereg_guard.py")

SMALL = [("PHIJ = list(range(0, 81, 5))", "PHIJ = [35]"), ("for m in range(11320, 11327):", "for m in range(11322, 11324):")]


def rep(src: str, pairs: list) -> str:
    for a, b in pairs:
        assert src.count(a) >= 1, a
        src = src.replace(a, b)
    return src


MUT = {
    "M0_baseline": [],
    "M1_B_halved": [("    B = up(B)\n", "    B = up(B / 2)\n")],
    "M2_tail_upper_dropped": [("    return up(main) + up(fmpq(2, 3) * arb(N) ** (1 - 3 * sig) / ((3 * sig - 1) * (1 - arb(N) ** (-2 * sig))))",
                               "    return arb(0)")],
    "M3_rotation_sign": [("    rot = (-I * phi).exp()", "    rot = (I * phi).exp()")],
    "M4_two_arcsin_5part": [("    a, b = maxdir(\"5\", arb(5) ** (-sig), phi)",
                             "    r5 = arb(5) ** (-sig); a = b = r5.asin() + (3 * r5).asin()")],
    "M5_pi_not_pi_sin_phi": [("dd = PI * ph.sin() - a - tl10", "dd = PI - a - tl10"),
                             ("D = PI * ph.sin() - (b + tl)", "D = PI - (b + tl)")],
    "M6_secondhand_json_plus_1e-6": [],
    "M7_no_5part": [("    a, b = maxdir(\"5\", arb(5) ** (-sig), phi)", "    a, b = arb(0), arb(0)")],
    "M8_C7_no_tail_lower": [("dd = PI * ph.sin() - a - tl10", "dd = PI * ph.sin() - a")],
    "M9_TOL_1e-4": [("TOL = arb(10) ** -11", "TOL = arb(10) ** -4")],
    "M10_tail_cubic_dropped": [("    return up(main) + up(fmpq(2, 3) * arb(N) ** (1 - 3 * sig) / ((3 * sig - 1) * (1 - arb(N) ** (-2 * sig))))",
                                "    return up(main)")],
    "M11_lower_instead_of_upper": [("a, b = Rpart(sig, ph); D = PI * ph.sin() - (b + tl)", "a, b = Rpart(sig, ph); D = PI * ph.sin() - (a + tl)")],
    "M12_target_sin_mirror": [("D = PI * ph.sin() - (b + tl)", "D = PI * (PI - ph).sin() - (b + tl)")],
    "M13_B_times_0.01": [("    B = up(B)\n", "    B = up(B / 100)\n")],
}

for name, pairs in MUT.items():
    d = os.path.join(ROOT, name)
    if os.path.exists(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, "repro"))
    os.makedirs(os.path.join(d, "experiments/F18_beyond_lattices/E7"))
    os.makedirs(os.path.join(d, "experiments/F18_beyond_lattices/E8"))
    shutil.copy(GUARD, os.path.join(d, "repro/prereg_guard.py"))
    sh = json.loads(json.dumps(SH))
    if name == "M6_secondhand_json_plus_1e-6":
        r = sh["points"][1]["R"]
        sh["points"][1]["R"] = repr(float(r) + 1e-6)
    json.dump(sh, open(os.path.join(d, "experiments/F18_beyond_lattices/E7/second_hand_values.json"), "w"), indent=2)
    src = rep(E8, pairs + SMALL)
    open(os.path.join(d, "experiments/F18_beyond_lattices/E8/f18_e8.py"), "w").write(src)
    print(name, "ok")
