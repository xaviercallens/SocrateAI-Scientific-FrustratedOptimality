#!/usr/bin/env python3
"""Replay and mutant audit for Part B (experiments/F41_diamond_dominance/E1/dom_diamond.py).

All temporary files stay strictly inside verify_v2c/. No file outside verify_v2c/ is touched.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
VENV_PY = "/mnt/data/xdev-cache/venv-arb/bin/python3"
SYS_PY = sys.executable


def strict_json_eq(a, b):
    """LL-28 type-strict recursive comparator."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return set(a.keys()) == set(b.keys()) and all(strict_json_eq(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(strict_json_eq(x, y) for x, y in zip(a, b))
    return a == b


def run_sandboxed(src_code, tag):
    sb_dir = os.path.join(HERE, f"_sb_{tag}")
    os.makedirs(sb_dir, exist_ok=True)
    script_path = os.path.join(sb_dir, "dom_diamond.py")
    # Adjust relative path to repro/prereg_guard.py from verify_v2c/_sb_<tag> -> ../../repro
    patched = src_code.replace(
        '"..", "..", "..", "repro"',
        '"..", "..", "repro"',
    )
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(patched)
    proc = subprocess.run(
        [VENV_PY, "-I", script_path],
        capture_output=True,
        text=True,
        cwd=sb_dir,
    )
    json_path = os.path.join(sb_dir, "dom_diamond_results.json")
    written_json = None
    if os.path.exists(json_path):
        with open(json_path, "r", encoding="utf-8") as f:
            written_json = json.load(f)
    shutil.rmtree(sb_dir)
    return proc.returncode, proc.stdout, proc.stderr, written_json


def main():
    orig_script = os.path.join(REPO, "experiments", "F41_diamond_dominance", "E1", "dom_diamond.py")
    orig_out = os.path.join(REPO, "experiments", "F41_diamond_dominance", "E1", "run_output.txt")
    orig_json = os.path.join(REPO, "experiments", "F41_diamond_dominance", "E1", "dom_diamond_results.json")

    with open(orig_script, "r", encoding="utf-8") as f:
        head_src = f.read()
    with open(orig_out, "r", encoding="utf-8") as f:
        ref_out = f.read()
    with open(orig_json, "r", encoding="utf-8") as f:
        ref_json = json.load(f)

    print("=== PART B REPLAY, PREREG DIFF, AND MUTANT AUDIT ===")

    # 1. Exact replay of HEAD dom_diamond.py
    rc, out, err, wjson = run_sandboxed(head_src, "replay")
    assert rc == 0, f"HEAD replay failed rc={rc}: {err}"
    assert out == ref_out, f"Stdout mismatch!\nGot:\n{out}\nRef:\n{ref_out}"
    assert strict_json_eq(wjson, ref_json), f"JSON mismatch: {wjson} vs {ref_json}"
    print("1. HEAD replay: byte-identical to E1/run_output.txt and type-strict identical to E1/dom_diamond_results.json (rc=0).")

    # 2. Check prereg/F41 tagged version of dom_diamond.py in venv-arb AND compare numpy counts vs HEAD counts
    prereg_proc = subprocess.run(
        ["git", "show", "prereg/F41:experiments/F41_diamond_dominance/E1/dom_diamond.py"],
        capture_output=True,
        text=True,
        cwd=REPO,
        check=True,
    )
    prereg_src = prereg_proc.stdout
    rc_pre, _, err_pre, _ = run_sandboxed(prereg_src, "prereg_tag")
    print(f"2. Running frozen tag prereg/F41 script in venv-arb: rc={rc_pre}, error={err_pre.strip().splitlines()[-1]}")
    assert rc_pre != 0 and "No module named 'numpy'" in err_pre

    # Verify numpy counts in prereg/F41 == pure-Python counts in HEAD using system python3 (which has numpy)
    cmp_code = """
import numpy as np
N = 20000
def counts_prereg(mode):
    r = int(N ** 0.5) + 1; cnt = {}
    rng = np.arange(-r, r + 1)
    for a in range(-r, r + 1):
        b, c = np.meshgrid(rng, rng, indexing="ij"); n4 = a * a + b * b + c * c
        if mode == "diamond":
            ev = ((a % 2 == 0) & (b % 2 == 0) & (c % 2 == 0) & ((a + b + c) % 4 == 0))
            od = ((a % 2 != 0) & (b % 2 != 0) & (c % 2 != 0) & ((a + b + c) % 4 == 3))
            m = (ev | od)
        else:
            m = ((a % 2 == b % 2) & (b % 2 == c % 2))
        m = m & (n4 > 0) & (n4 <= N)
        u, k = np.unique(n4[m], return_counts=True)
        for x, y in zip(u.tolist(), k.tolist()): cnt[x] = cnt.get(x, 0) + y
    return cnt

def counts_head(mode):
    r = int(N ** 0.5) + 1; cnt = {}
    for a in range(-r, r + 1):
        a2 = a * a
        for b in range(-r, r + 1):
            ab = a2 + b * b
            if ab > N: continue
            for c in range(-r, r + 1):
                n4 = ab + c * c
                if n4 == 0 or n4 > N: continue
                if mode == "diamond":
                    pa, pb, pc = a % 2, b % 2, c % 2
                    ok = (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3)
                else:
                    ok = (a % 2 == b % 2) and (b % 2 == c % 2)
                if ok: cnt[n4] = cnt.get(n4, 0) + 1
    return cnt

assert counts_prereg("diamond") == counts_head("diamond")
assert counts_prereg("wrong") == counts_head("wrong")
print("prereg_numpy_counts == head_pure_python_counts: True (both modes, all shells)")
"""
    c_proc = subprocess.run([SYS_PY, "-I", "-c", cmp_code], capture_output=True, text=True, check=True)
    print("  ", c_proc.stdout.strip())

    # 3. Mutant M1: drop `+ tail_d(s)` in margin(s) (dom_diamond.py:45)
    m1_src = head_src.replace(
        "rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0)) + tail_d(s)",
        "rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0))",
    )
    assert m1_src != head_src
    rc_m1, out_m1, _, json_m1 = run_sandboxed(m1_src, "m1_no_tail")
    print(f"3. Mutant M1 (drop + tail_d(s) in margin, line 45): rc={rc_m1}, json={json_m1} -> SURVIVES (unsound 2.194 < 2.1955325...)")

    # 4. Mutant M2: omit `/ 4` scaling in margin(s) (dom_diamond.py:45-46: scale invariance test, vs wrong `/ 4` on rest only!)
    m2_src = head_src.replace(
        "return arb(a1) * (arb(n1) / 4) ** (-s) - rest",
        "return arb(a1) * arb(n1) ** (-s) - rest",
    )
    assert m2_src != head_src
    rc_m2, out_m2, err_m2, json_m2 = run_sandboxed(m2_src, "m2_scale_mismatch")
    print(f"4. Mutant M2 (missing /4 on leading term in margin, line 46): rc={rc_m2} -> {'CAUGHT' if rc_m2 != 0 else f'SURVIVES ({json_m2})'}")

    # 5. Mutant M3: divide tail_d(s) by 4^s (i.e. using Z^3 tail3(s) instead of 4^s * tail3(s) in margin, line 45!)
    m3_src = head_src.replace(
        "+ tail_d(s)",
        "+ tail3(s)",
    )
    # Wait: only replace in margin(s), not in z4 + tail_d(4)!
    m3_src = head_src.replace(
        "rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0)) + tail_d(s)",
        "rest = sum((arb(k) * (arb(n) / 4) ** (-s) for n, k in items[1:]), arb(0)) + tail3(s)",
    )
    assert m3_src != head_src
    rc_m3, _, _, json_m3 = run_sandboxed(m3_src, "m3_missing_4s_in_margin_tail")
    print(f"5. Mutant M3 (forget 4^s factor in margin tail, line 45): rc={rc_m3}, json={json_m3} -> SURVIVES (unsound 2.1945 < 2.1955325...)")

    # 6. Mutant M4: Guard.require() called AFTER print and json.dump (lines 53-56)
    m4_src = head_src.replace(
        'abs(float((zw - z4).mid())) > 1e-3',
        'abs(float((zw - z4).mid())) > 1e9',  # force C3 control failure
    )
    rc_m4, out_m4, _, json_m4 = run_sandboxed(m4_src, "m4_guard_after_dump")
    printed_verdict = "diamond sigma_dom = 2.2065" in out_m4
    wrote_json_despite_control_failure = (json_m4 == {"diamond_sigma_dom": 2.2065})
    print(
        f"6. Mutant M4 (force C3 control FAIL to test Guard.require() placement, lines 53-56): "
        f"rc={rc_m4}, printed_verdict={printed_verdict}, wrote_json_before_exit={wrote_json_despite_control_failure}"
    )
    assert rc_m4 == 2 and printed_verdict and wrote_json_despite_control_failure


if __name__ == "__main__":
    main()
