"""Adversarial audit of repro/torus_partition_check.py and check_cert42.py input/C0/C1/G.require guards.

Runs entirely inside verify_v2b/ with python3 -I -B so zero files or __pycache__ are written elsewhere.
"""
import itertools
import json
import os
import random
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
REPRO = os.path.join(REPO, "repro")
CHECKER = os.path.join(REPO, "experiments", "F42_smooth_torus", "E1", "check_cert42.py")
PART_SCRIPT = os.path.join(REPRO, "torus_partition_check.py")
DRY_CERT = "/mnt/data/xdev-cache/v2-f42-a2/cert_cscl_2.400.json"
V2_DIR = os.path.join(REPO, "experiments", "F42_smooth_torus", "V2_gemini")
PY = sys.executable

sys.path.insert(0, REPRO)
from torus_partition_check import is_partition  # noqa: E402


def leaf_intervals(path, d, scale_exp):
    """Exact integer intervals [(lo_0, hi_0), ...] in [0, 2^scale_exp]^d for a path."""
    full = 1 << scale_exp
    ivs = [[0, full] for _ in range(d)]
    for e in path:
        if type(e) is not int or not (0 <= e < 2 * d):
            return None
        j, side = e // 2, e % 2
        lo, hi = ivs[j]
        if (hi - lo) % 2 != 0:
            raise ValueError("scale_exp too small")
        mid = (lo + hi) // 2
        if side == 0:
            ivs[j] = [lo, mid]
        else:
            ivs[j] = [mid, hi]
    return [tuple(iv) for iv in ivs]


def exact_voxel_oracle(paths, d):
    """Independent brute-force voxel-grid oracle for small d and moderate depth.
    Returns (is_exact_cover_without_overlap, covered_fraction, max_multiplicity).
    """
    if not paths:
        return False, 0.0, 0
    for p in paths:
        for e in p:
            if type(e) is not int or not (0 <= e < 2 * d):
                return False, -1.0, -1
    max_splits = 0
    for p in paths:
        counts = [0] * d
        for e in p:
            counts[e // 2] += 1
        max_splits = max(max_splits, max(counts, default=0))
    L = max(max_splits, 1)
    side = 1 << L
    total_voxels = side ** d
    if total_voxels > 200_000:
        raise ValueError(f"voxel grid too large: {total_voxels}")
    grid = [0] * total_voxels
    for p in paths:
        ivs = leaf_intervals(p, d, L)
        ranges = [range(lo, hi) for lo, hi in ivs]
        for coords in itertools.product(*ranges):
            idx = 0
            for c in coords:
                idx = idx * side + c
            grid[idx] += 1
    covered = sum(1 for v in grid if v >= 1)
    max_mult = max(grid)
    exact = (covered == total_voxels and max_mult == 1)
    return exact, covered / total_voxels, max_mult


def run_checker(args):
    cmd = [PY, "-I", "-B", CHECKER] + list(args)
    return subprocess.run(cmd, capture_output=True, text=True)


def write_temp_cert(name, obj):
    p = os.path.join(HERE, f"tmp_{name}.json")
    with open(p, "w") as f:
        json.dump(obj, f)
    return p


def main():
    print("=== 1. STANDALONE torus_partition_check.py --selftest & DRY/PRIOR CERTS ===")
    p_self = subprocess.run([PY, "-I", "-B", PART_SCRIPT, "--selftest"], capture_output=True, text=True)
    print(f"--selftest rc={p_self.returncode}: {p_self.stdout.strip()}")
    assert p_self.returncode == 0

    p_dry = subprocess.run([PY, "-I", "-B", PART_SCRIPT, DRY_CERT], capture_output=True, text=True)
    print(f"dry cert rc={p_dry.returncode}: {p_dry.stdout.strip()}")
    assert p_dry.returncode == 0

    prior_exploits = sorted(
        os.path.join(V2_DIR, f) for f in os.listdir(V2_DIR) if f.startswith("exploit_") and f.endswith(".json")
    )
    for ef in prior_exploits:
        pe = subprocess.run([PY, "-I", "-B", PART_SCRIPT, ef], capture_output=True, text=True)
        print(f"prior exploit {os.path.basename(ef)}: rc={pe.returncode} | {pe.stdout.strip()}")
        assert pe.returncode == 1

    print("\n=== 2. TEN ADVERSARIAL PARTITION CONSTRUCTIONS ===")
    with open(DRY_CERT) as f:
        dry = json.load(f)
    dry_leaves = [tuple(l) for l in dry["leaves"]]

    # Adv-1: 512 commuting interleavings of one depth-9 box [1,3,1,3,0,3,1,3,9]
    with open(os.path.join(V2_DIR, "exploit_depth9_512leaves.json")) as f:
        adv1_leaves = json.load(f)["leaves"]

    # Adv-2: Cross-axis root split [[0], [2]] (Kraft=1, prefix-free, 25% overlap, 25% uncovered)
    adv2_leaves = [[0], [2]]

    # Adv-3: Guillotine root {0,1}, cross-axis depth-2 [[0,2],[0,4],[1,3],[1,5]] (Kraft=1, prefix-free)
    adv3_leaves = [[0, 2], [0, 4], [1, 3], [1, 5]]

    # Adv-4: Commuted duplicate geometric box [[0,2,4],[0,2,5],[0,3,4],[0,4,3],[1,2],[1,3]]
    # [0,3,4] and [0,4,3] are distinct strings, prefix-free, Kraft=1, SAME box [0,pi]x[pi,2pi]x[0,pi]!
    adv4_leaves = [[0, 2, 4], [0, 2, 5], [0, 3, 4], [0, 4, 3], [1, 2], [1, 3]]

    # Adv-5: Single-axis duplicate compensating missing sibling [[0,0],[0,0],[1]] (Kraft=1)
    # and duplicate added on top of valid tree [[0,0],[0,0],[0,1],[1]] (Kraft=5/4)
    adv5a_leaves = [[0, 0], [0, 0], [1]]
    adv5b_leaves = [[0, 0], [0, 0], [0, 1], [1]]

    # Adv-6: Ancestor + descendant coexistence with Kraft=1 and both root sides present: [[0],[0,0],[1,0]]
    adv6_leaves = [[0], [0, 0], [1, 0]]

    # Adv-7: Surgical 1-leaf sibling axis swap deep inside real 30,398-leaf dry certificate
    leaf_set = set(dry_leaves)
    swapped_7 = None
    for idx, lf in enumerate(dry_leaves):
        if len(lf) >= 15 and lf[-1] % 2 == 1:
            sib = lf[:-1] + (lf[-1] - 1,)
            if sib in leaf_set:
                j = lf[-1] // 2
                k = (j + 1) % 6
                cand = lf[:-1] + (2 * k + 1,)
                if cand not in leaf_set:
                    swapped_7 = (idx, lf, cand)
                    break
    assert swapped_7 is not None
    adv7_leaves = [list(swapped_7[2] if i == swapped_7[0] else l) for i, l in enumerate(dry_leaves)]

    # Adv-8: Surgical commuted-cousin swap inside real 30,398-leaf dry certificate
    # Find prefix P with 4 leaf grandchildren P+(2j1,2j2), P+(2j1,2j2+1), P+(2j1+1,2j2), P+(2j1+1,2j2+1), j1 != j2,
    # where P+(2j2, 2j1) shares prefix P (which only branches on j1 in the real tree!) so replacing P+(2j1+1,2j2)
    # by P+(2j2,2j1) keeps Kraft=1 AND prefix_free=True across all 30,398 leaves, while geometrically duplicating
    # P+(2j1,2j2) and leaving P+(2j1+1,2j2) uncovered!
    swapped_8 = None
    for idx, lf in enumerate(dry_leaves):
        if len(lf) >= 10:
            P = lf[:-2]
            e1, e2 = lf[-2], lf[-1]
            j1, j2 = e1 // 2, e2 // 2
            if j1 != j2 and e1 == 2 * j1 + 1 and e2 == 2 * j2:
                g00 = P + (2 * j1, 2 * j2)
                g01 = P + (2 * j1, 2 * j2 + 1)
                g11 = P + (2 * j1 + 1, 2 * j2 + 1)
                if g00 in leaf_set and g01 in leaf_set and g11 in leaf_set:
                    cand = P + (2 * j2, 2 * j1)
                    # Check prefix-freeness if lf is replaced by cand
                    test_list = sorted(cand if i == idx else l for i, l in enumerate(dry_leaves))
                    pf = all(test_list[i + 1][:len(test_list[i])] != test_list[i] for i in range(len(test_list) - 1))
                    if pf:
                        swapped_8 = (idx, lf, cand, g00)
                        break
    assert swapped_8 is not None, "Could not find commuted cousin quartet in dry cert"
    adv8_leaves = [list(swapped_8[2] if i == swapped_8[0] else l) for i, l in enumerate(dry_leaves)]

    # Verify geometrically that swapped_8[2] and swapped_8[3] produce the IDENTICAL box!
    assert leaf_intervals(swapped_8[2], 6, 30) == leaf_intervals(swapped_8[3], 6, 30)

    small_cases = [
        ("Adv-2_cross_axis_root", adv2_leaves, 3),
        ("Adv-3_depth2_cross_axis", adv3_leaves, 3),
        ("Adv-4_commuted_dup_box", adv4_leaves, 3),
        ("Adv-5a_dup_missing_sib", adv5a_leaves, 3),
        ("Adv-5b_dup_extra_kraft", adv5b_leaves, 3),
        ("Adv-6_ancestor_descendant", adv6_leaves, 3),
    ]
    for name, lvs, d in small_cases:
        ip = is_partition(lvs, d)
        ex, cov, mult = exact_voxel_oracle(lvs, d)
        print(f"{name:28}: is_partition={ip} | voxel_exact={ex} covered={cov:.4f} max_mult={mult}")
        assert ip is False and ex is False

    # Run Adv-1, Adv-7, Adv-8, and prior false-strip exploit end-to-end through check_cert42.py!
    cert_adv7 = dict(dry, leaves=adv7_leaves)
    cert_adv8 = dict(dry, leaves=adv8_leaves)
    f_adv7 = write_temp_cert("adv7_sibling_axis_swap", cert_adv7)
    f_adv8 = write_temp_cert("adv8_commuted_cousin_swap", cert_adv8)

    e2e_certs = [
        ("Adv-1_512leaf_single_box", os.path.join(V2_DIR, "exploit_depth9_512leaves.json"), "2.3975", "2.4025"),
        ("Adv-1b_4096leaf_false_strip_2.01", os.path.join(V2_DIR, "exploit_depth13_false_strip_2.010.json"), "2.005", "2.015"),
        ("Adv-7_30398leaf_sibling_swap", f_adv7, "2.3975", "2.4025"),
        ("Adv-8_30398leaf_commuted_cousin", f_adv8, "2.3975", "2.4025"),
    ]
    for name, cpath, s1, s2 in e2e_certs:
        c_obj = json.load(open(cpath))
        ip = is_partition(c_obj["leaves"], c_obj["dim"])
        res = run_checker(["cscl", cpath, s1, s2])
        c1_line = [ln for ln in res.stdout.splitlines() if "C1_complete_tree" in ln]
        nv_line = [ln for ln in res.stdout.splitlines() if "NO VERDICT" in ln]
        cert_line = [ln for ln in res.stdout.splitlines() if "STRIP_CERTIFIED" in ln]
        print(f"{name:34}: is_partition={ip} checker_rc={res.returncode} | {c1_line[0] if c1_line else ''} | {nv_line[0] if nv_line else ''} | verdict_lines={len(cert_line)}")
        assert ip is False and res.returncode == 2 and len(cert_line) == 0

    # Adv-9: Type and range confusion attacks
    type_attacks = [
        ("Adv-9a_booleans", [[False], [True]], 6),
        ("Adv-9b_floats", [[0.0], [1.0]], 6),
        ("Adv-9c_negative_int", [[-2], [-1]], 6),
        ("Adv-9d_out_of_range", [[12], [13]], 6),
        ("Adv-9e_strings", [["0"], ["1"]], 6),
        ("Adv-9f_empty_leaves", [], 6),
        ("Adv-9g_generator_input", (p for p in [[0], [1]]), 6),
    ]
    for name, lvs, d in type_attacks:
        ip = is_partition(lvs, d)
        print(f"{name:28}: is_partition={ip}")
        assert ip is False

    # Adv-10: Boundary / standalone parameter & container probes
    print("\n=== 3. ADV-10 BOUNDARY & CONTAINER TYPE PROBES ===")
    for desc, lvs, d_val in [
        ("root_leaf_d_zero", [[]], 0),
        ("root_leaf_d_neg5", [[]], -5),
        ("root_leaf_d_None", [[]], None),
        ("split_d_bool_True", [[0], [1]], True),
        ("split_d_float_1.5", [[0], [1]], 1.5),
        ("leaves_with_empty_str", [""], 6),
    ]:
        try:
            ip = is_partition(lvs, d_val)
            print(f"standalone is_partition({desc:22}): returned {ip}")
        except Exception as exc:
            print(f"standalone is_partition({desc:22}): raised {type(exc).__name__}: {exc}")

    # Test non-list leaves container in check_cert42.py
    for cname, leaves_val in [
        ("leaves_empty_list", []),
        ("leaves_list_of_ints", [0, 1]),
        ("leaves_empty_str_elem", [""]),
        ("leaves_dict_0_1", {"0": 1, "1": 1}),
    ]:
        fp = write_temp_cert(cname, dict(dry, leaves=leaves_val))
        r = run_checker(["cscl", fp, "2.3975", "2.4025"])
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else (r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "")
        print(f"checker container {cname:24}: rc={r.returncode} | {last}")

    print("\n=== 4. RANDOMIZED FUZZING OF is_partition vs EXACT VOXEL ORACLE (d=3) ===")
    rng = random.Random(20261220)
    # 1,000 random valid adaptive kd-trees + 2,000 random perturbed/corrupted Kraft-1 or near-Kraft-1 path sets
    valid_tested = 0
    corrupt_tested = 0
    false_positives = 0
    false_negatives_on_guillotine = 0
    commuted_non_guillotine_rejected = 0

    for _ in range(1000):
        tree = [[]]
        steps = rng.randint(0, 12)
        for _ in range(steps):
            idx = rng.randrange(len(tree))
            if len(tree[idx]) >= 4:
                continue
            p = tree.pop(idx)
            ax = rng.randrange(3)
            tree.append(p + [2 * ax])
            tree.append(p + [2 * ax + 1])
        rng.shuffle(tree)
        ip = is_partition(tree, 3)
        ex, cov, mult = exact_voxel_oracle(tree, 3)
        valid_tested += 1
        if not ip:
            false_negatives_on_guillotine += 1
        if ip and not ex:
            false_positives += 1

        # Perturb this valid tree in adversarial ways
        if len(tree) >= 2:
            t2 = [list(x) for x in tree]
            mode_p = rng.randrange(4)
            if mode_p == 0 and t2[0]:
                # Change one symbol in one leaf
                pos = rng.randrange(len(t2[0]))
                t2[0][pos] = (t2[0][pos] + rng.randint(1, 5)) % 6
            elif mode_p == 1 and len(t2[0]) >= 2:
                # Swap two symbols in one leaf (commutativity test!)
                i1, i2 = rng.sample(range(len(t2[0])), 2)
                t2[0][i1], t2[0][i2] = t2[0][i2], t2[0][i1]
            elif mode_p == 2:
                # Duplicate one leaf and drop another of same length if possible
                t2[1] = list(t2[0])
            else:
                # Drop a leaf
                t2.pop()
            ip2 = is_partition(t2, 3)
            ex2, _, _ = exact_voxel_oracle(t2, 3)
            corrupt_tested += 1
            if ip2 and not ex2:
                false_positives += 1
            if ex2 and not ip2:
                commuted_non_guillotine_rejected += 1

    print(
        f"fuzz summary: valid_guillotine={valid_tested} (false_neg={false_negatives_on_guillotine}), "
        f"perturbed={corrupt_tested} (commuted_true_covers_conservatively_rejected={commuted_non_guillotine_rejected}), "
        f"FALSE_POSITIVES={false_positives}"
    )
    assert false_positives == 0 and false_negatives_on_guillotine == 0

    print("\n=== 5. INPUT VALIDATION, C0 TYPE STRICTNESS, AND G.require ORDERING ===")
    cli_tests = [
        ("reversed_strip", ["cscl", DRY_CERT, "2.4025", "2.3975"]),
        ("equal_strip", ["cscl", DRY_CERT, "2.4000", "2.4000"]),
        ("s1_eq_1.5", ["cscl", DRY_CERT, "1.5", "1.6"]),
        ("s1_lt_1.5", ["cscl", DRY_CERT, "1.49", "1.55"]),
        ("unknown_mode_dash_dropleaf", ["cscl", DRY_CERT, "2.3975", "2.4025", "--drop_leaf"]),
        ("unknown_mode_foo", ["cscl", DRY_CERT, "2.3975", "2.4025", "--foo"]),
        ("too_few_args", ["cscl", DRY_CERT, "2.3975"]),
        ("too_many_args", ["cscl", DRY_CERT, "2.3975", "2.4025", "--sound", "extra"]),
        ("unknown_material", ["nacl", DRY_CERT, "2.3975", "2.4025"]),
        ("material_mismatch_zns_on_cscl", ["zns", DRY_CERT, "2.3975", "2.4025"]),
    ]
    for tname, args in cli_tests:
        r = run_checker(args)
        msg = " | ".join(r.stdout.strip().splitlines())
        print(f"CLI {tname:30}: rc={r.returncode} | {msg}")
        assert r.returncode == 2

    header_mutations = [
        ("M_float_13.0", dict(dry, M=13.0)),
        ("M_bool_True", dict(dry, M=True)),
        ("N_float_20000.0", dict(dry, N=20000.0)),
        ("N_bool_True", dict(dry, N=True)),
        ("dim_float_6.0", dict(dry, dim=6.0)),
        ("smooth_int_1", dict(dry, smooth=1)),
        ("o2_int_1", dict(dry, o2=1)),
        ("material_missing", {k: v for k, v in dry.items() if k != "material"}),
        ("N_zero_root_leaf", dict(dry, N=0, leaves=[[]])),
        ("N_neg1_root_leaf", dict(dry, N=-1, leaves=[[]])),
        ("M_1_dim_0_root_leaf", dict(dry, M=1, dim=0, primes=[], leaves=[[]])),
    ]
    for hname, hobj in header_mutations:
        fp = write_temp_cert(hname, hobj)
        r = run_checker(["cscl", fp, "2.3975", "2.4025"])
        out_summary = " | ".join(r.stdout.strip().splitlines()[-2:]) if r.stdout.strip() else r.stderr.strip().splitlines()[-1]
        print(f"Header {hname:24}: rc={r.returncode} | {out_summary}")

    # Clean temporary JSON files created during this run? Keep Adv-7 and Adv-8 certs, remove transient header probes
    for fn in os.listdir(HERE):
        if fn.startswith("tmp_") and fn not in ("tmp_adv7_sibling_axis_swap.json", "tmp_adv8_commuted_cousin_swap.json"):
            os.remove(os.path.join(HERE, fn))


if __name__ == "__main__":
    main()
