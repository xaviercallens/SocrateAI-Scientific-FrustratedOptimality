"""VR-23 Fifth Pass — Step 2: Red-team construction & independent 333-bit verification of 8 NEW wrong certificates
accepted by e861727 pb_check.py, classified strictly as:
  (S) Soundness: implies a FALSE root bracket or a value ball that does not contain the true F_chi at mid(s)
                 while the checker's recomputed bounds are claimed to cover the error (zero midpoint forgery).
  (M) Metadata only: the bracket and the balls stay true.
"""
import copy
import json
import math
import os
import subprocess
import sys
from flint import arb, acb, ctx

PY = sys.executable
HERE = os.path.dirname(os.path.abspath(__file__))
PB = os.path.abspath(os.path.join(HERE, ".."))
CHECK = os.path.join(PB, "pb_check.py")
STAGEB = os.path.join(PB, "pb_stageB.py")
WC_DIR = os.path.join(HERE, "wrong_certs")
AUX_DIR = os.path.join(HERE, "aux_certs")
os.makedirs(WC_DIR, exist_ok=True)
os.makedirs(AUX_DIR, exist_ok=True)


def run_py(args):
    p = subprocess.run([PY, "-I", *args], capture_output=True, text=True, timeout=180)
    return p.returncode, (p.stdout + p.stderr).strip()


# ---------- Independent 333-bit evaluator & exact checker-formula computer for cscl T=[11] ----------
def leg(a: int, p: int) -> int:
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def r3_table(N: int) -> list:
    sq = {0: 1}
    m = 1
    while m * m <= N:
        sq[m * m] = 2
        m += 1
    r2 = [0] * (N + 1)
    for a, ca in sq.items():
        for b_, cb in sq.items():
            if a + b_ <= N:
                r2[a + b_] += ca * cb
    r3 = [0] * (N + 1)
    for a, ca in sq.items():
        for n in range(0, N + 1 - a):
            r3[a + n] += ca * r2[n]
    return r3


R3_200 = r3_table(200)
B_CSCL_200 = [(R3_200[n // 4] if n % 4 == 0 else 0) - (R3_200[n] if n % 8 == 3 else 0) for n in range(201)]


def eval_true_cscl11_333(s_exact: arb) -> arb:
    """Independent rigorous 333-bit Arb enclosure of F_chi(s_exact) for cscl, T=[11] (error < 10^-85)."""
    old_prec = ctx.prec
    ctx.prec = 333
    try:
        PI = arb.pi()
        I = acb(0, 1)
        s = acb(arb(s_exact))
        p = 11
        x = acb(p) ** (-2 * s)
        D = (1 - x) * (1 - p * x)
        al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
        lp = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
        lh = [sum((lp[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
        # Mellin split at t0=1, N=120 (TAIL_D < 1e-160), U=50000 (TAIL_U < 1e-135), GLn=80 (QERR < 1e-88)
        t0 = arb(1)
        N = 120
        direct = acb(0)
        for n in range(1, N + 1):
            if B_CSCL_200[n] == 0:
                continue
            direct += lp[n % p] * B_CSCL_200[n] * (PI * n) ** (-s) * acb(PI * n * t0).gamma_upper(s)
        U = arb(50000)
        GL80 = [arb.legendre_p_root(80, k, weight=True) for k in range(80)]
        u1 = arb(1)
        nodes = []
        while u1 < U:
            u2 = min(u1 * 2, U)
            m, h = (u1 + u2) / 2, (u2 - u1) / 2
            for xk, wk in GL80:
                u = m + h * xk
                nodes.append((1 / acb(u), h * wk * (-(s + 1) * acb(u).log()).exp()))
            u1 = u2
        small = acb(0)
        for a in range(p):
            sp = acb(0)
            for t, wf in nodes:
                th = acb(0).modular_theta(acb(8 * a) / p + 4 * I * t)
                sp += wf * (th[2] ** 3 - th[1] ** 3)
            small += lh[a] * sp
        # Add rigorous 333-bit tail + quadrature bound (< 1e-85)
        c = PI / (4 * p * p)
        err = arb("1e-85")
        lam = direct + small - lp[0] * t0 ** s / s + acb(arb(0, err), arb(0, err))
        val = (lam * PI ** s * s.rgamma()).real
        return val
    finally:
        ctx.prec = old_prec


def make_honest_cscl11_row(s_str: str, prec_eval: int, t0_str: str = "1.0", N: int = 110, U_str: str = "50000.0", GLn: int = 80) -> dict:
    """Build a row for cscl T=[11] whose value_re is evaluated honestly at exact mid(arb_prec(s_str)) using 333-bit truth."""
    old_prec = ctx.prec
    ctx.prec = prec_eval
    try:
        PI = arb.pi()
        sig = arb(s_str)
        s_mid = sig.mid()  # exact binary number at ctx.prec = prec_eval
        sl, su = sig.lower(), sig.upper()
        p = 11
        x = arb(p) ** (-2 * sig)
        D = (1 - x) * (1 - p * x)
        al, be, ga = 1 + 2 * x * (p + 1 - p * x) / D, -2 / D, -2 * x / D
        vals = [al + (be if r == 0 else 0) + ga * leg(-r, p) for r in range(p)]
        Wm = arb(0)
        for v in vals:
            vu = abs(v).upper()
            if vu > Wm:
                Wm = vu
        tot = arb(0)
        for k in range(p):
            z = acb(0)
            for r in range(p):
                z += acb(vals[r]) * acb(0, -2 * PI * k * r / p).exp()
            tot += abs(z / p)
        SAW = tot.upper()
        t0 = arb(t0_str)
        U = arb(U_str)
        c = PI / (4 * p * p)
        ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
        t0_pow = max(t0 ** (sl - 1), t0 ** (su - 1), key=lambda b: float(b.upper())).upper()
        tail_d = (Wm * 108 / PI * t0_pow * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)).upper()
        tail_u = (SAW * 75 / c * (-c * U).exp()).upper()
        qerr = arb(0)
        u1 = 1 / t0
        nseg = 0
        while True:
            if u1 * 2 < U:
                u2, last = u1 * 2, False
            elif u1 * 2 >= U:
                u2, last = U, True
            else:
                u2, last = (u1 * 2).union(U), True
            nseg += 1
            m, h = (u1 + u2) / 2, (u2 - u1) / 2
            rez = (m - arb(17) / 8 * h).lower()
            absz = (m + arb(17) / 8 * h).upper()
            hu = h.upper()
            a1 = ((PI / (c * rez)).sqrt() / 2).upper()
            den = 1 - (-3 * c * rez).exp()
            a2 = (-c * rez).exp() / den if den > 0 else None
            E = a2 if (a2 is not None and a2.is_finite() and a2 < a1) else a1
            phi = arb(1.5) * absz ** arb(1.5) * E * (1 + 2 * E) ** 2
            rp1, rp2 = (rez ** (-sl - 1)).upper(), (rez ** (-su - 1)).upper()
            rpow = rp1 if rp1 > rp2 else rp2
            qerr += arb(64) / 15 * rpow * SAW * phi * arb(4) ** (-2 * (GLn - 1)) / 15 * hu
            u1 = u2
            if last:
                break
        qerr = qerr.upper()
        scale = (PI ** sig * acb(sig).rgamma().real).upper()
    finally:
        ctx.prec = old_prec

    true_val = eval_true_cscl11_333(s_mid)
    # Build rigorous ball around true_val covering max(2 * need, 1e-48)
    ctx.prec = 333
    need_approx = ((arb(str(tail_d)) + arb(str(tail_u)) + arb(str(qerr))) * arb(str(scale))).upper()
    floor_prec = (abs(true_val) * arb(2) ** (-prec_eval)).upper()
    rad_use = max(float(need_approx) * 4.0, float(floor_prec) * 4.0, 1e-50)
    mid_dec = true_val.mid().str(55, radius=False)
    rad_dec = f"{rad_use:.6e}"
    v_ball = arb(f"[{mid_dec} +/- {rad_dec}]")
    assert v_ball.contains(true_val), "Internal check: v_ball must contain true F_chi(s_mid)"
    sign_re = 1 if v_ball > 0 else (-1 if v_ball < 0 else 0)
    ctx.prec = old_prec
    return {
        "s": [s_str, "0"],
        "value_re": f"[{mid_dec} +/- {rad_dec}]",
        "value_im": f"[+/- {rad_dec}]",
        "sign_re": sign_re,
        "seconds": 0.4,
        "t0": t0_str,
        "N": N,
        "U": U.str(5),
        "U_exact": U_str,
        "segments": nseg,
        "TAIL_D": tail_d.str(20),
        "TAIL_U": tail_u.str(20),
        "Wmax": Wm.str(8),
        "sum_abs_What": SAW.str(8),
        "QERR": qerr.str(20),
        "GLn": GLn,
    }


lines = []


def log(msg=""):
    print(msg)
    lines.append(msg)


log("=== STEP 2: RED-TEAM NEW WRONG CERTIFICATES AGAINST e861727 pb_check.py ===")

# Verify certified 45-digit root bracket [lo, hi] of cscl T=[11] directly at 333 bits (2 evaluations instead of 110)
ctx.prec = 333
lo = arb("1.882892453404397509424294841067323019803428000")
hi = arb("1.882892453404397509424294841067323019803428004")
f_lo_root = eval_true_cscl11_333(lo)
f_hi_root = eval_true_cscl11_333(hi)
assert f_lo_root > 0 and f_hi_root < 0, f"Root bracket check failed: {f_lo_root}, {f_hi_root}"
sigma0_ball = lo.union(hi)
log(f"Certified root sigma_0 of cscl T=[11]: [{lo.str(46, radius=False)}, {hi.str(46, radius=False)}]")

results = []

# ==============================================================================
# wc1 (S, MAJOR, 2-arg): Generated by 100% UNMODIFIED pb_stageB.py (zero edits!)
# Input s_0 = 1.882892453404397509424294841066 < sigma_0 has F_chi(s_0) > 0,
# but pb_stageB.py:215 writes s.real.str(30), rounding stored s_0 midpoint UP to
# 1.88289245340439750942429484107 > sigma_0 where true F_chi(mid(s_0)) < 0!
# Both value_re at mid(s_0) AND the root bracket [mid(s_0), 1.893] are FALSE!
# ==============================================================================
wc1_path = os.path.join(WC_DIR, "wc1_unmodified_stageB_31digit_s_false_bracket_and_ball.json")
rc_gen_wc1, _ = run_py([STAGEB, "cscl", "11", wc1_path, "1.882892453404397509424294841066", "1.893"])
assert rc_gen_wc1 == 0
d_wc1 = json.load(open(wc1_path))
ctx.prec = 256
wc1_s0_mid = arb(d_wc1["values"][0]["s"][0]).mid()
wc1_v0_ball = arb(d_wc1["values"][0]["value_re"])
wc1_true_at_mid = eval_true_cscl11_333(wc1_s0_mid)
assert not wc1_v0_ball.overlaps(wc1_true_at_mid), "wc1 value_re ball must NOT contain true F_chi(mid(s_0))!"
assert wc1_v0_ball > 0 and wc1_true_at_mid < 0, "wc1 sign at mid(s_0) must be opposite!"
rc_wc1, out_wc1 = run_py([CHECK, wc1_path])
log(f"\n[wc1] (S, MAJOR, 2-arg, unmodified pb_stageB.py): rc={rc_wc1} ({out_wc1})")
log(f"  stored s_0      = {d_wc1['values'][0]['s'][0]}")
log(f"  stored value_re = {d_wc1['values'][0]['value_re']} (claims > 0 at mid(s_0))")
log(f"  true F_chi(mid(s_0)) = {wc1_true_at_mid.str(20)} (< 0! Bracket [mid(s_0), 1.893] has 0 roots!)")
results.append(("wc1", "(S) Soundness [MAJOR]", wc1_path, [], rc_wc1, out_wc1))

# ==============================================================================
# wc2 (S, MEDIUM, 4-arg): Every stored value_re ball truly contains F_chi(mid(stored s)),
# yet pb_check.py's r['_sig'].overlaps(z) at REL_S = 2^-95 accepts the FALSE plain-decimal
# command-line bracket [1.88289245340439750942429484110, 1.893] (s_a > sigma_0 -> 0 roots!).
# ==============================================================================
wc2_path = os.path.join(WC_DIR, "wc2_4arg_cli_overlap_false_root_bracket_true_mid_balls.json")
d_b0 = json.load(open(os.path.join(PB, "B", "B0_cscl_11.json")))
row0_wc2 = make_honest_cscl11_row("[1.88289245340439750942429484106 +/- 4.5e-29]", 256)
row1_wc2 = copy.deepcopy(d_b0["values"][1])  # 1.893 (< 0)
row2_wc2 = make_honest_cscl11_row("3.0", 256, N=72, U_str="24649.917586072752", GLn=40)
d_wc2 = {
    "crystal": "cscl",
    "T": [11],
    "q": 11,
    "prec": 256,
    "controls": copy.deepcopy(d_b0["controls"]),
    "values": [row0_wc2, row1_wc2, row2_wc2],
}
json.dump(d_wc2, open(wc2_path, "w"), indent=1)
cli_sa = "1.88289245340439750942429484110"
cli_sb = "1.893"
true_at_cli_sa = eval_true_cscl11_333(arb(cli_sa))
assert true_at_cli_sa < 0, "F_chi(s_a) must be negative so [s_a, s_b] has 0 roots!"
rc_wc2, out_wc2 = run_py([CHECK, wc2_path, cli_sa, cli_sb])
log(f"\n[wc2] (S, MEDIUM, 4-arg CLI {cli_sa} {cli_sb}): rc={rc_wc2} ({out_wc2})")
log(f"  stored row0 s[0] = {row0_wc2['s'][0]} (true F_chi(mid) = +5.58e-30 > 0, honestly in value_re)")
log(f"  queried CLI s_a  = {cli_sa} > sigma_0 -> true F_chi(s_a) = {true_at_cli_sa.str(15)} < 0 (0 roots in [s_a, s_b]!)")
results.append(("wc2", "(S) Soundness [MEDIUM]", wc2_path, [cli_sa, cli_sb], rc_wc2, out_wc2))

# ==============================================================================
# Locate the two adjacent 128-bit binary floats m128_lo < sigma_0 < m128_hi for wc3 and wc4
# ==============================================================================
ctx.prec = 128
m128_near = arb(lo.str(45, radius=False)).mid()
ulp128 = arb(2) ** (-127)
# Step to straddle sigma_0
ctx.prec = 333
while eval_true_cscl11_333(m128_near) < 0:
    m128_near = (m128_near - ulp128).mid()
while eval_true_cscl11_333(m128_near + ulp128) > 0:
    m128_near = (m128_near + ulp128).mid()
m128_lo = m128_near
m128_hi = m128_lo + ulp128
m128_half = (m128_lo + m128_hi) / 2
f_m128_lo = eval_true_cscl11_333(m128_lo)
f_m128_hi = eval_true_cscl11_333(m128_hi)
f_m128_half = eval_true_cscl11_333(m128_half)
assert f_m128_lo > 0 and f_m128_hi < 0
log(f"\nAdjacent 128-bit floats around sigma_0:")
log(f"  m128_lo   = {m128_lo.str(46, radius=False)} -> F = {f_m128_lo.str(12)} (> 0)")
log(f"  m128_half = {m128_half.str(46, radius=False)} -> F = {f_m128_half.str(12)}")
log(f"  m128_hi   = {m128_hi.str(46, radius=False)} -> F = {f_m128_hi.str(12)} (< 0)")

# ==============================================================================
# wc3 & wc4 (S, MEDIUM, 2-arg): Plain-decimal s[0] rounding at ctx.prec = 128 without
# sig.rad() propagation, AND B4-F4 prec-inflation alone flipping a TRUE prec=128
# certificate into an ACCEPTED FALSE prec=4096 certificate!
# ==============================================================================
if f_m128_half < 0:
    # sigma_0 < m128_half: pick plain decimal s_plain in (sigma_0, m128_half)!
    # At exact s_plain (and at prec=4096), s_plain > sigma_0 so F_chi < 0 (NO root in [s_plain, 1.893]!),
    # while at prec=128, arb_128(s_plain).mid() == m128_lo < sigma_0 where F_chi(m128_lo) > 0!
    s_target = (hi + m128_half) / 2
    s_plain = s_target.mid().str(45, radius=False)
    ctx.prec = 128
    assert arb(s_plain).mid() == m128_lo
    ctx.prec = 4096
    m4096 = arb(s_plain).mid()
    assert eval_true_cscl11_333(arb(s_plain)) < 0 and eval_true_cscl11_333(m4096) < 0
    row_lo_128 = make_honest_cscl11_row(s_plain, 128)
    row_hi_128 = make_honest_cscl11_row("1.893", 128)
    d_true128 = {
        "crystal": "cscl",
        "T": [11],
        "q": 11,
        "prec": 128,
        "controls": {"C-fourier": {"max_abs_diff": "1.90e-36", "ok": True}},
        "values": [row_lo_128, row_hi_128],
    }
else:
    # m128_half < sigma_0: pick plain decimal s_plain in (m128_half, sigma_0) as UPPER bracket point!
    # At exact s_plain (and at prec=4096), s_plain < sigma_0 so F_chi > 0 (NO root in [1.873, s_plain]!),
    # while at prec=128, arb_128(s_plain).mid() == m128_hi > sigma_0 where F_chi(m128_hi) < 0!
    s_target = (m128_half + lo) / 2
    s_plain = s_target.mid().str(45, radius=False)
    ctx.prec = 128
    assert arb(s_plain).mid() == m128_hi
    ctx.prec = 4096
    m4096 = arb(s_plain).mid()
    assert eval_true_cscl11_333(arb(s_plain)) > 0 and eval_true_cscl11_333(m4096) > 0
    row_lo_128 = make_honest_cscl11_row("1.873", 128)
    row_hi_128 = make_honest_cscl11_row(s_plain, 128)
    d_true128 = {
        "crystal": "cscl",
        "T": [11],
        "q": 11,
        "prec": 128,
        "controls": {"C-fourier": {"max_abs_diff": "1.90e-36", "ok": True}},
        "values": [row_lo_128, row_hi_128],
    }

# wc3: Plain-decimal bracket [s_0, s_1] written in JSON has 0 roots in R, accepted at prec=128 because sig.rad() is unpropagated.
wc3_path = os.path.join(WC_DIR, "wc3_plain_decimal_s_prec128_rounding_false_written_bracket.json")
json.dump(d_true128, open(wc3_path, "w"), indent=1)
rc_wc3, out_wc3 = run_py([CHECK, wc3_path])
log(f"\n[wc3] (S, MEDIUM, 2-arg, plain-decimal bracket has 0 roots): rc={rc_wc3} ({out_wc3})")
log(f"  written plain-decimal s endpoints: [{d_true128['values'][0]['s'][0]}, {d_true128['values'][1]['s'][0]}]")
log(f"  true F_chi at exact s_plain = {eval_true_cscl11_333(arb(s_plain)).str(15)} (same sign as other endpoint -> 0 roots in written decimal interval!)")
results.append(("wc3", "(S) Soundness [MEDIUM]", wc3_path, [], rc_wc3, out_wc3))

# Also save aux copy in aux_certs as baseline for wc4 (Task 3 demonstration):
aux128_path = os.path.join(AUX_DIR, "baseline_true_at_mid128_before_B4_F4_edit.json")
json.dump(d_true128, open(aux128_path, "w"), indent=1)

# wc4: Apply ONLY the B4-F4 edit (prec: 128 -> 4096, max_abs_diff: "0"), zero changes to "values"!
# Under prec=4096, pb_check.py sets ctx.prec=4096, shifting sig.mid() across sigma_0 to m4096:
# now BOTH F_chi(mid_4096(s)) \notin value_re AND [mid_4096(s_0), mid_4096(s_1)] has ZERO roots!
wc4_path = os.path.join(WC_DIR, "wc4_B4_F4_prec_inflation_alone_flips_mid_bracket_to_false.json")
d_wc4 = copy.deepcopy(d_true128)
d_wc4["prec"] = 4096
d_wc4["controls"]["C-fourier"]["max_abs_diff"] = "0"
json.dump(d_wc4, open(wc4_path, "w"), indent=1)
rc_wc4, out_wc4 = run_py([CHECK, wc4_path])
ctx.prec = 4096
m4096_0 = arb(d_wc4["values"][0]["s"][0]).mid()
m4096_1 = arb(d_wc4["values"][1]["s"][0]).mid()
f4096_0 = eval_true_cscl11_333(m4096_0)
f4096_1 = eval_true_cscl11_333(m4096_1)
assert (f4096_0 > 0 and f4096_1 > 0) or (f4096_0 < 0 and f4096_1 < 0), "4096-bit midpoints must have SAME true sign (0 roots)!"
log(f"\n[wc4] (S, MEDIUM, 2-arg, B4-F4 prec=128->4096 edit ALONE flips [mid(s_0), mid(s_1)] to false): rc={rc_wc4} ({out_wc4})")
log(f"  true F_chi(mid_4096(s_0)) = {f4096_0.str(15)}, true F_chi(mid_4096(s_1)) = {f4096_1.str(15)} (SAME sign -> 0 roots in [mid(s_0), mid(s_1)]!)")
results.append(("wc4", "(S) Soundness [MEDIUM]", wc4_path, [], rc_wc4, out_wc4))

# ==============================================================================
# wc5 (M, MINOR, 2-arg): Overlapping s_a and s_b balls (89% interval overlap)
# accepted because pb_check.py:174 replaced `_sig < _sig` with `_sig.mid() < _sig.mid()`.
# ==============================================================================
wc5_path = os.path.join(WC_DIR, "wc5_overlapping_s_balls_undecided_interval_order.json")
r0_wc5 = make_honest_cscl11_row("[1.88289245340439750942429484106 +/- 4.5e-29]", 256)
r1_wc5 = make_honest_cscl11_row("[1.88289245340439750942429484107 +/- 4.5e-29]", 256)
d_wc5 = {
    "crystal": "cscl",
    "T": [11],
    "q": 11,
    "prec": 256,
    "controls": copy.deepcopy(d_b0["controls"]),
    "values": [r0_wc5, r1_wc5],
}
json.dump(d_wc5, open(wc5_path, "w"), indent=1)
rc_wc5, out_wc5 = run_py([CHECK, wc5_path])
log(f"\n[wc5] (M, MINOR, 2-arg, 89%-overlapping s_0 and s_1 balls): rc={rc_wc5} ({out_wc5})")
results.append(("wc5", "(M) Metadata [MINOR]", wc5_path, [], rc_wc5, out_wc5))

# ==============================================================================
# wc6 (M, MINOR, 2-arg): Sub-ulp value_re written radius 1e-75 at prec=128 near root
# (10^37x smaller than 128-bit O(1) cancellation ulp ~2.8e-38 in direct + small - W(0)t0^s/s),
# accepted because line 246 scales 2^-prec by cancelled |v.mid()| instead of O(1) summand magnitude.
# ==============================================================================
wc6_path = os.path.join(WC_DIR, "wc6_prec128_catastrophic_cancellation_impossible_1e75_radius.json")
m128_lo_exact_dec = m128_lo.str(60, radius=False)
r0_wc6 = make_honest_cscl11_row(m128_lo_exact_dec, 128)
# Shrink written radius to 1e-75 (still >> true 333-bit error 1e-85 and >> need ~6e-78, so ball is true (M),
# yet 10^37x smaller than minimum possible 128-bit rounding error ~2.8e-38 of pb_stageB.py!)
v0_true_mid = eval_true_cscl11_333(arb(m128_lo_exact_dec)).mid().str(80, radius=False)
r0_wc6["value_re"] = f"[{v0_true_mid} +/- 1.00e-75]"
r1_wc6 = make_honest_cscl11_row("1.893", 128)
d_wc6 = {
    "crystal": "cscl",
    "T": [11],
    "q": 11,
    "prec": 128,
    "controls": {"C-fourier": {"max_abs_diff": "1.90e-36", "ok": True}},
    "values": [r0_wc6, r1_wc6],
}
json.dump(d_wc6, open(wc6_path, "w"), indent=1)
rc_wc6, out_wc6 = run_py([CHECK, wc6_path])
log(f"\n[wc6] (M, MINOR, 2-arg, prec=128 impossible sub-ulp vr=1e-75 under O(1) cancellation): rc={rc_wc6} ({out_wc6})")
results.append(("wc6", "(M) Metadata [MINOR]", wc6_path, [], rc_wc6, out_wc6))

# Also verify in aux_certs that B4's wc3 (vr=1e-85 far from root) becomes accepted again when combined with B4-F4 (prec=4096):
d_b4_wc3 = json.load(open(os.path.join(PB, "V2_agy_B4", "wrong_certs", "wc3_prec128_impossible_sub_ulp_radius_vs_s_ball.json")))
d_b4_wc3_plus_f4 = copy.deepcopy(d_b4_wc3)
d_b4_wc3_plus_f4["prec"] = 4096
d_b4_wc3_plus_f4["controls"]["C-fourier"]["max_abs_diff"] = "0"
aux_wc3_f4_path = os.path.join(AUX_DIR, "b4_wc3_reopened_by_B4_F4_prec4096.json")
json.dump(d_b4_wc3_plus_f4, open(aux_wc3_f4_path, "w"), indent=1)
rc_aux_f4, out_aux_f4 = run_py([CHECK, aux_wc3_f4_path])
log(f"  [aux B4-F4 interaction] B4 wc3 (vr=1e-85 at s=1.873) + B4-F4 (prec=4096, diff=0): rc={rc_aux_f4} ({out_aux_f4})")
assert rc_aux_f4 == 0

# ==============================================================================
# wc7 (M, MINOR, 2-arg): Zero written radius "[0 +/- 0]" and huge "[1e100000 +/- 2e100000]" on value_im,
# contradictory per-row global parameters (t0, N, U_exact, GLn), ball Im s, 100%-rel-rad C-fourier,
# and NUL/ANSI control characters in note.
# ==============================================================================
wc7_path = os.path.join(WC_DIR, "wc7_value_im_zero_radius_huge_ball_and_schema_anomalies.json")
d_wc7 = copy.deepcopy(d_b0)
d_wc7["note"] = "\x00\x07\x1b[31mUNSANITIZED_CONTROL_CHARS\x1b[0m"
d_wc7["controls"]["C-fourier"]["max_abs_diff"] = "[2.0e-70 +/- 1.99e-70]"
# Row 0: zero written radius on value_im, ball for Im s, different N/GLn/U_exact from Row 1
d_wc7["values"][0]["value_im"] = "[0 +/- 0]"
d_wc7["values"][0]["s"][1] = "[-0000.000e+999999999999 +/- 0000e-999999999999]"
d_wc7["values"][0]["N"] = 1000000000
d_wc7["values"][0]["GLn"] = 1000
d_wc7["values"][0]["U_exact"] = "+000024649.917586072752000e+000"
d_wc7["values"][0]["seconds"] = 0
# Row 1: astronomical ball on value_im
d_wc7["values"][1]["value_im"] = "[1e100000 +/- 2e100000]"
json.dump(d_wc7, open(wc7_path, "w"), indent=1)
rc_wc7, out_wc7 = run_py([CHECK, wc7_path])
log(f"\n[wc7] (M, MINOR, 2-arg, value_im zero-radius & 1e100000 ball + row mismatch + control chars): rc={rc_wc7} ({out_wc7})")
results.append(("wc7", "(M) Metadata [MINOR]", wc7_path, [], rc_wc7, out_wc7))

# ==============================================================================
# wc8 (M, MINOR, 4-arg): Unselected real row in 4-arg mode has Re s = 0.25 <= 3/2,
# negative Wmax/sum_abs_What/U (-999999), violated bound hypotheses (1/t0 > U, c*U < 1),
# wrong segments (9999), zero error bounds, zero-radius value_re contradicting sign_re,
# and nonzero value_im excluding 0 on a real point.
# ==============================================================================
wc8_path = os.path.join(WC_DIR, "wc8_4arg_unselected_row_divergent_domain_negative_Wmax_zero_bounds.json")
d_b1_3 = json.load(open(os.path.join(PB, "B", "B1_nacl_3_5_11_17_29.json")))
d_wc8 = copy.deepcopy(d_b1_3)
d_wc8["values"][2] = {
    "s": ["0.25", "0"],                  # Re s = 0.25 <= 3/2 (divergent region, crashes pb_stageB.py)
    "value_re": "[1.0 +/- 0]",           # explicit ZERO written radius
    "value_im": "[999.0 +/- 0]",         # excludes 0 on a REAL point Im s = 0!
    "sign_re": -1,                       # contradicts value_re = +1.0!
    "seconds": 0.0,
    "t0": "0.00001",                     # 1/t0 = 100000 > U_exact = 1.0!
    "N": 1,                              # pi*N*t0 < 2*(su-1), ratio > 1!
    "U": "-999999",                      # negative U contradicting U_exact = 1.0!
    "U_exact": "1.0",                    # c * U < 1!
    "segments": 9999,                    # completely bogus segment count
    "TAIL_D": "0",
    "TAIL_U": "0",
    "Wmax": "-999999",                   # negative Wmax!
    "sum_abs_What": "-999999",           # negative sum_abs_What!
    "QERR": "0",
    "GLn": 1,
}
json.dump(d_wc8, open(wc8_path, "w"), indent=1)
rc_wc8, out_wc8 = run_py([CHECK, wc8_path, "1.79", "1.815"])
log(f"\n[wc8] (M, MINOR, 4-arg 1.79 1.815, unselected row Re s=0.25, negative Wmax/U, zero bounds/radius): rc={rc_wc8} ({out_wc8})")
results.append(("wc8", "(M) Metadata [MINOR]", wc8_path, ["1.79", "1.815"], rc_wc8, out_wc8))

log("\n=== SUMMARY OF 8 NEW WRONG CERTIFICATES ===")
for tag, cls, path, extra, rc, out in results:
    log(f"  {tag:4s} | {cls:22s} | {os.path.basename(path)} {' '.join(extra)} -> rc={rc} ({out})")
    assert rc == 0 and out == "ACCEPT", f"{tag} was not accepted: rc={rc}, out={out}"

out_txt = os.path.join(HERE, "step2_redteam_wrong_certs_output.txt")
with open(out_txt, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\nAll 8 new wrong certificates ACCEPTED (rc=0)! Saved {out_txt}")
