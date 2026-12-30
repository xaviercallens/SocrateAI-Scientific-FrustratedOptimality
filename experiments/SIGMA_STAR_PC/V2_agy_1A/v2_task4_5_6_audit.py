"""VR-31 Tasks 4, 5, and 6 Audit Script:
- Task 4: Full audit of all verdict files in E1A/verdicts/, gapless half-plane check from 2.24 down,
          SHA-256 verification against D:\xdev\optfrust-pb2b-run\pc1a\certs\, pad consistency,
          leaf count & binary tree consistency, PREREG_PC1A.md.sha256 check, and top-strip controls.
- Task 5: False arm [1.850, 1.860] audit & meaningfulness quantification:
          exact Arb slack vs |Z_S(1.855, theta)| distribution over the 6-torus,
          and direct check_cert_1a.py rejection test on a valid partition at [1.850, 1.860].
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from fractions import Fraction

import numpy as np
from flint import arb, ctx

ROOT = r"D:\xdev\optfrust-pb2b"
E1A = os.path.join(ROOT, "experiments", "SIGMA_STAR_PC", "E1A")
VERDICTS_DIR = os.path.join(E1A, "verdicts")
CERTS_DIR = r"D:\xdev\optfrust-pb2b-run\pc1a\certs"
PREREG = os.path.join(ROOT, "experiments", "SIGMA_STAR_PC", "PREREG_PC1A.md")
PREREG_SHA = PREREG + ".sha256"
CHECKER = os.path.join(E1A, "check_cert_1a.py")
PAD_PY = os.path.join(E1A, "pad_for.py")
PY = sys.executable

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest().lower()

print("=== 0. PREREG_PC1A.md SHA-256 CHECK ===")
actual_prereg_sha = sha256_file(PREREG)
recorded_prereg_sha = open(PREREG_SHA, "r", encoding="utf-8").read().strip().split()[0].lower()
print(f"Recorded: {recorded_prereg_sha}")
print(f"Actual  : {actual_prereg_sha}")
print(f"Match   : {actual_prereg_sha == recorded_prereg_sha}")

print("\n=== 1. TASK 4: VERDICT FILES, GAPLESS HALF-PLANE, AND SHA-256 AUDIT ===")
vfiles = sorted(f for f in os.listdir(VERDICTS_DIR) if f.endswith(".txt"))
print(f"Total verdict files present: {len(vfiles)}")

strips_info = []
false_arm_text = None

for vf in vfiles:
    full = os.path.join(VERDICTS_DIR, vf)
    txt = open(full, "r", encoding="utf-8").read()
    lines = [l.strip() for l in txt.splitlines() if l.strip()]
    m = re.match(r"nacl_(\d+\.\d+)_(\d+\.\d+)\.txt$", vf)
    assert m, vf
    s1s, s2s = m.group(1), m.group(2)
    s1f, s2f = Fraction(s1s), Fraction(s2s)
    if s1s == "1.850":
        false_arm_text = txt
        continue

    # Parse header
    mh = re.match(r"== nacl \[([^,]+),([^\]]+)\] search at (\d+\.\d+), pad (\d+\.\d+), cap (\d+)", lines[0])
    assert mh, lines[0]
    mid_s, pad_s, cap_s = mh.group(3), mh.group(4), int(mh.group(5))
    # Verify pad_for.py matches
    pad_recomp = subprocess.check_output([PY, "-I", PAD_PY, s1s, s2s], text=True).strip()
    pad_ok = (pad_recomp == pad_s)

    # Parse Rust search line
    ms = re.search(r"CERT_NO_ZERO\(f64\) nodes=(\d+) open=(\d+) min\|Ztrunc\| centre=(\S+) slack=(\S+) certified_volume=(\S+)", lines[1])
    search_ok = ms is not None
    nodes = int(ms.group(1)) if ms else None

    # Parse SHA-256 line
    msha = re.match(r"([0-9a-f]{64})\s+(cert_nacl_\S+\.json)", lines[2])
    sha_rec = msha.group(1) if msha else None
    cert_fn = msha.group(2) if msha else None
    cert_path = os.path.join(CERTS_DIR, cert_fn) if cert_fn else None
    cert_exists = bool(cert_path and os.path.exists(cert_path))
    sha_actual = sha256_file(cert_path) if cert_exists else None
    sha_ok = (sha_rec == sha_actual) and sha_rec is not None

    # Parse controls
    pi_ok = any(l.startswith("control PI: pass") for l in lines)
    c0_ok = any(l.startswith("control C0_cert_header: pass") for l in lines)
    c1_ok = any(l.startswith("control C1_complete_tree: pass") and "'exact_partition': True" in l and "'kraft': '1'" in l for l in lines)
    c2_ok = any(l.startswith("control C2_tail_formula_exceeds_lower_bound_of_true_tail: pass") for l in lines)
    sc_ok = any(l.startswith("control STRIP_CERTIFIED: pass") for l in lines)
    rc_ok = (lines[-1] == "rc=0")

    # Parse summary line
    msum = re.search(r"leaves=(\d+) first_order=(\d+) second_order=(\d+) certified=(\w+) worst_lower_bound=(\[[^\]]+\])", txt)
    leaves_v = int(msum.group(1)) if msum else None
    n1_v = int(msum.group(2)) if msum else None
    n2_v = int(msum.group(3)) if msum else None
    cert_flag = (msum.group(4) == "True") if msum else False
    wlb = msum.group(5) if msum else None
    tree_ok = (leaves_v is not None and n1_v + n2_v == leaves_v and nodes == 2 * leaves_v - 1)

    all_strip_ok = all([pad_ok, search_ok, sha_ok, pi_ok, c0_ok, c1_ok, c2_ok, sc_ok, rc_ok, cert_flag, tree_ok])
    status_str = "CERT" if all_strip_ok else ("UNDEC" if "SEARCH UNDECIDED" in txt else "FAIL")
    strips_info.append({
        "s1": s1f, "s2": s2f, "s1s": s1s, "s2s": s2s, "mid": mid_s,
        "pad": pad_s, "pad_ok": pad_ok, "nodes": nodes, "leaves": leaves_v,
        "n1": n1_v, "n2": n2_v, "wlb": wlb, "sha_ok": sha_ok, "all_ok": all_strip_ok,
        "status": status_str, "rc": lines[-1],
        "cert_fn": cert_fn, "sha": sha_rec
    })

# Sort descending from top (2.240) downwards
strips_info.sort(key=lambda x: x["s2"], reverse=True)
print(f"{'Strip':15s} {'Leaves':>8s} {'1st':>6s} {'2nd':>8s} {'Pad':>6s} {'SHA':>4s} {'Stat':>5s}  Worst Lower Bound / Note")
prev_s1 = Fraction(224, 100)
gapless_down_to = Fraction(224, 100)
gap_found = False
for st in strips_info:
    contig = (st["s2"] == prev_s1)
    if contig and st["all_ok"] and not gap_found:
        gapless_down_to = st["s1"]
        prev_s1 = st["s1"]
    else:
        gap_found = True
    lv_s = f"{st['leaves']:8d}" if st["leaves"] is not None else "       -"
    n1_s = f"{st['n1']:6d}" if st["n1"] is not None else "     -"
    n2_s = f"{st['n2']:8d}" if st["n2"] is not None else "       -"
    sha_s = "OK" if st["sha_ok"] else ("-" if st["status"] == "UNDEC" else "BAD")
    stat_s = "OK" if (st["all_ok"] and contig) else st["status"]
    note_s = st["wlb"] if st["wlb"] is not None else st["rc"]
    print(f"[{st['s1s']},{st['s2s']}] {lv_s} {n1_s} {n2_s} {st['pad']:>6s} {sha_s:>4s} {stat_s:>5s}  {note_s}")

print(f"\nGapless certified range from verdicts: [{float(gapless_down_to):.3f}, 2.240] ({len(strips_info)} strips, gap_found={gap_found})")
print("Note: planned lower strips not yet in verdicts:")
planned_all = [(Fraction(210 + k, 100), Fraction(211 + k, 100)) for k in range(13, -1, -1)] + \
              [(Fraction(2050 + 5 * k, 1000), Fraction(2055 + 5 * k, 1000)) for k in range(9, -1, -1)]
present_pairs = {(st["s1"], st["s2"]) for st in strips_info}
missing = [(s1, s2) for s1, s2 in planned_all if (s1, s2) not in present_pairs]
for s1, s2 in missing:
    mid_s = f"{float((s1 + s2) / 2):.4f}"
    cpath = os.path.join(CERTS_DIR, f"cert_nacl_{mid_s}.json")
    print(f"  [{float(s1):.3f}, {float(s2):.3f}]  cert_on_disk={os.path.exists(cpath)} ({os.path.getsize(cpath) if os.path.exists(cpath) else 0} bytes)")

print("\n=== 1B. TOP-STRIP CONTROLS ([2.230, 2.240]) READ-ONLY VERIFICATION ===")
top_cert = os.path.join(CERTS_DIR, "cert_nacl_2.2350.json")
for mode in ("--plant", "drop_leaf", "--sound"):
    p = subprocess.run([PY, "-I", CHECKER, "nacl", top_cert, "2.230", "2.240", mode], capture_output=True, text=True)
    ctrl_lines = [l for l in p.stdout.splitlines() if l.startswith("control ") or l.startswith("NO VERDICT") or l.startswith("nacl strip")]
    print(f"  mode={mode:10s} rc={p.returncode}")
    for cl in ctrl_lines:
        print(f"    {cl}")

print("\n=== 2. TASK 5: FALSE ARM [1.850, 1.860] AUDIT & MEANINGFULNESS ===")
print("Raw verdict file nacl_1.850_1.860.txt:")
print(false_arm_text)
fa_cert = os.path.join(CERTS_DIR, "cert_nacl_1.8550.json")
print(f"cert_nacl_1.8550.json exists on disk: {os.path.exists(fa_cert)}")

# Compute exact Arb slack and Z_S distribution at sigma = 1.855
ctx.prec = 128
N = 20000
M = 13
pr = [2, 3, 5, 7, 11, 13]
R = math.isqrt(N)
a = [0] * (N + 1)
for x in range(0, R + 1):
    x2 = x * x
    for y in range(x, R + 1):
        xy = x2 + y * y
        if xy > N: break
        for z in range(y, R + 1):
            n = xy + z * z
            if n > N: break
            if n == 0: continue
            perms = 1 if (x == y == z) else (3 if (x == y or y == z) else 6)
            nz = (x > 0) + (y > 0) + (z > 0)
            a[n] += perms * (1 << nz) * (1 if (x + y + z) % 2 == 0 else -1)

smooth_idx = []
smooth_ex = []
ns_idx = []
for n in range(1, N + 1):
    if a[n] == 0: continue
    m = n
    ex = [0] * 6
    for j, p in enumerate(pr):
        while m % p == 0:
            ex[j] += 1; m //= p
    if m == 1:
        smooth_idx.append(n); smooth_ex.append(ex)
    else:
        ns_idx.append(n)

def arb_tail(s, Nval):
    R_ = arb(Nval).sqrt(); H_ = arb(3).sqrt() / 2
    return (R_ / (R_ - H_)) ** (2 * s) * 4 * arb.pi() * (R_ - H_) ** (3 - 2 * s) / (2 * s - 3)

S1 = arb(185) / 100
SM = arb(1855) / 1000
HW = arb(5) / 1000
NS_s1 = sum((abs(a[n]) * arb(n) ** (-S1) for n in ns_idx), arb(0))
T_s1 = arb_tail(S1, N)
E_185 = sum((abs(a[n]) * arb(n) ** (-S1) * arb(n).log() * HW for n in smooth_idx), arb(0))
slack_chk_185 = NS_s1 + T_s1 + E_185
NS_sm = sum((abs(a[n]) * arb(n) ** (-SM) for n in ns_idx), arb(0))
T_sm = arb_tail(SM, N)
sum_abs_S = sum((abs(a[n]) * arb(n) ** (-SM) for n in smooth_idx), arb(0))

print(f"Exact Arb at [1.850, 1.860]:")
print(f"  NS(1.850) = {NS_s1.str(8)}, T(1.850, 20000) = {T_s1.str(8)}, E = {E_185.str(8)}")
print(f"  Checker slack = {slack_chk_185.str(8)}")
print(f"  Search base NS(1.855)+T(1.855) = {(NS_sm + T_sm).str(8)}, + pad 0.2631 = {(NS_sm + T_sm + arb('0.2631')).str(8)}")
print(f"  Triangle upper bound sum_{{n in S}} |a(n)| n^(-1.855) = {sum_abs_S.str(8)}")

# Monte Carlo over [0, 2pi]^6 for |Z_S(1.855, theta)|
rng = np.random.default_rng(20261230)
K_mat = np.array(smooth_ex, dtype=np.float64)  # (852, 6)
w_vec = np.array([a[n] * (n ** -1.855) for n in smooth_idx], dtype=np.float64)
thetas = rng.uniform(0.0, 2.0 * np.pi, size=(50000, 6))
phases = thetas @ K_mat.T  # (50000, 852)
Z_vals = np.cos(phases) @ w_vec - 1j * (np.sin(phases) @ w_vec)
absZ = np.abs(Z_vals)
sl_f = float((NS_sm + T_sm + arb("0.2631")).mid())
frac_above = float(np.mean(absZ > sl_f))
# Also evaluate at root centre theta = (pi, pi, pi, pi, pi, pi)
ph_root = np.full(6, np.pi) @ K_mat.T
z_root = abs(np.sum(w_vec * np.exp(-1j * ph_root)))
# Also at theta = (0,0,0,0,0,0) (all signs = (-1)^n)
z_zero = abs(np.sum(w_vec))
print(f"  |Z_S(1.855, theta)| over 50,000 uniform torus points:")
print(f"    min={absZ.min():.4f}, p10={np.percentile(absZ,10):.4f}, median={np.median(absZ):.4f}, p90={np.percentile(absZ,90):.4f}, max={absZ.max():.4f}")
print(f"    |Z_S(1.855, 0)| = {z_zero:.4f}, |Z_S(1.855, pi)| = {z_root:.4f}")
print(f"    Fraction of torus with |Z_S(1.855, theta)| > search_slack ({sl_f:.4f}): {100*frac_above:.2f}%")

# Also test passing a valid full-torus partition (cert_nacl_2.2350.json) directly to check_cert_1a.py on [1.850, 1.860]
p_fa = subprocess.run([PY, "-I", CHECKER, "nacl", top_cert, "1.850", "1.860"], capture_output=True, text=True)
print(f"\nDirect checker test on [1.850, 1.860] using valid partition cert_nacl_2.2350.json: rc={p_fa.returncode}")
for l in p_fa.stdout.splitlines():
    print("  ", l)
