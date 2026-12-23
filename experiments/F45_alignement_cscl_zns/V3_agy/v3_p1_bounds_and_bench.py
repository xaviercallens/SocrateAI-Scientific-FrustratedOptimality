#!/usr/bin/env python3
"""V3 Priority 1 (§1.1 & §1.2): Rigorous audit of F45 B/TAIL_BOUNDS.md,
constant-divided-by-10 mutants, Cauchy majorant M = zeta_{Z^3}(1.51),
and single-evaluation timing benchmark for our independent Chebyshev-Lobatto certifier.

Verifier: Antigravity / Gemini (2026-12-23), Linux devbox (4 vCPUs, nice -n 19 sequential).
Strict blind order: executed BEFORE reading B/out_fine/f45b_results.json or RESULT.md (fine section).
"""
import datetime
from fractions import Fraction as Fr
import math
import os
import subprocess
import sys
import tempfile
import time

from flint import arb, acb, ctx
import mpmath as mp

WT = "/home/antigravity/wt_v3_crosscheck"
F45_B = os.path.join(WT, "experiments/F45_alignement_cscl_zns/B")
F45_FINE = os.path.join(F45_B, "f45b_fine.py")
ARB_PY = "/home/antigravity/red_team_work/venv/bin/python3"


def part1_rederive_tail_bounds():
    print("=== 1.1 RE-DERIVATION OF TAIL_BOUNDS.md CONSTANTS & TAYLOR TAIL FORMULAS ===", flush=True)
    ctx.prec = 300
    PI = arb.pi()

    # For real v >= 1, q = exp(-pi*v) <= exp(-pi)
    q1 = (-PI).exp()
    print(f"  q(1) = exp(-pi) = {q1.str(12)} < 0.04322: {bool(q1 < arb('0.04322'))}")

    # 1. theta3 - 1 = 2 sum_{n>=1} q^{n^2} <= 2 q / (1 - q^3) since n^2 >= 3n - 2 for n>=1 (1,4,9,16 >= 1,4,7,10)
    c_th3_m1 = arb(2) / (1 - q1 ** 3)
    th3_max = 1 + c_th3_m1 * q1
    assert c_th3_m1 <= arb("2.0002") and th3_max <= arb("1.08645")
    print(f"  (1) 2/(1-q^3) = {c_th3_m1.str(10)} <= 2.0002; theta3(1) <= {th3_max.str(10)} <= 1.08645")

    # 2. theta4 alternating with decreasing terms: 1 - 2q <= theta4 <= 1 - 2q + 2q^4 < 1
    th4_min = 1 - 2 * q1
    assert th4_min > arb("0.913")
    print(f"  (2) 1 - 2q(1) = {th4_min.str(10)} > 0.913; 0 <= 1 - theta4 <= 2q")

    # 3. theta3 - theta4 = 4(q + q^9 + q^25 + ...) <= 4q/(1 - q^8) since (2k+1)^2 >= 8k + 1 for k>=0
    c_3m4 = arb(4) / (1 - q1 ** 8)
    assert c_3m4 <= arb("4.0001")
    print(f"  (3) 4/(1-q^8) = {c_3m4.str(10)} <= 4.0001")

    # 4. theta3^3 - theta4^3 = (theta3 - theta4)(theta3^2 + theta3*theta4 + theta4^2) <= c_3m4 * 3 * th3_max^2 * q
    c_34_cub = c_3m4 * 3 * (th3_max ** 2)
    assert c_34_cub <= arb("14.2")
    print(f"  (4) C1(CsCl) exact bound = {c_34_cub.str(10)} <= 14.2 (a1 = pi)")

    # 5. theta2 = 2 q^{1/4}(1 + q^2 + q^6 + q^12 + ...) <= 2 q^{1/4}/(1 - q^2) since n(n+1) >= 2n for n>=0
    c_th2 = arb(2) / (1 - q1 ** 2)
    c_th2_cub = c_th2 ** 3
    assert c_th2 <= arb("2.00375") and c_th2_cub <= arb("8.05")
    print(f"  (5) 2/(1-q^2) = {c_th2.str(10)} <= 2.00375; theta2^3 coeff = {c_th2_cub.str(10)} <= 8.05")

    # G1(ZnS) = (theta3^3 - theta4^3)/2 + theta2^3/2
    c_g1_zns = (c_34_cub / 2) * (-PI / 4).exp() + c_th2_cub / 2
    assert c_g1_zns <= arb("7.3")
    print(f"  (G1 ZnS) bound = {c_g1_zns.str(10)} <= 7.3 (a1 = 3*pi/4)")

    # G2 (w = 4t >= 4, q_w = exp(-4*pi*t) <= exp(-4*pi))
    qw = (-4 * PI).exp()
    assert qw < arb("3.5e-6")
    th3_w_max = 1 + 2 * qw / (1 - qw ** 3)
    c_th3w_m1 = (2 / (1 - qw ** 3)) * (th3_w_max ** 2 + th3_w_max + 1)
    c_g2_cscl = c_th3w_m1 * (-PI).exp() + c_th2_cub
    c_g2_zns = (c_th3w_m1 + 6) / 2 * (-PI).exp() + c_th2_cub / 2
    assert c_th3w_m1 <= arb("6.01") and c_g2_cscl <= arb("8.4") and c_g2_zns <= arb("4.3")
    print(f"  (G2) q(4)={qw.str(8)}; th3(4t)^3-1 coeff={c_th3w_m1.str(10)}<=6.01; C2(CsCl)={c_g2_cscl.str(10)}<=8.4; C2(ZnS)={c_g2_zns.str(10)}<=4.3")

    # Verify concavity inequalities numerically on sample (j, Tc) pairs for tail1 and tail2
    # Also verify exact algebraic derivatives:
    # phi(v) = j log(log(4v)) => phi'(v) = j/(v log(4v)), phi''(v) = -j(log(4v)+1)/(v log(4v))^2 <= 0 for v > 1/4, j >= 0.
    # psi(t) = e log(t) + j log(log(t)) => psi''(t) = -e/t^2 - j(log(t)+1)/(t log(t))^2 < 0 for t > 1, e > 0, j >= 0.
    for j in (0, 1, 12, 24):
        Tc = arb(8)
        L4 = (4 * Tc).log()
        b = arb(j) / (Tc * L4)
        for v in (8, 9, 15, 50, 200):
            va = arb(v)
            lhs = (4 * va).log() ** j
            rhs = (L4 ** j) * (b * (va - Tc)).exp()
            assert lhs <= rhs + arb("1e-60"), (j, v, lhs, rhs)
        LT = Tc.log()
        e = arb("1.35")
        b2 = e / Tc + arb(j) / (Tc * LT)
        for t in (8, 9, 15, 50, 200):
            ta = arb(t)
            lhs = (ta ** e) * (ta.log() ** j)
            rhs = (Tc ** e) * (LT ** j) * (b2 * (ta - Tc)).exp()
            assert lhs <= rhs + arb("1e-60"), (j, t, lhs, rhs)
    print("  Concavity majorants for tail1_j and tail2_j verified analytically + spot-checked for j in {0,1,12,24}: PASS", flush=True)


def part1_mutants():
    print("\n=== 1.1b MUTANTS: ONE PER CONSTANT DIVIDED BY 10 (AND a1*10 / TAIL OMITTED) ===", flush=True)
    orig = open(F45_FINE).read()
    # Copy repro/prereg_guard.py + X/x_output.txt + B/C3_reference_values.txt into temp tree so f45b_fine.py imports work cleanly
    with tempfile.TemporaryDirectory(prefix="v3_f45_mut_") as td:
        bdir = os.path.join(td, "experiments/F45_alignement_cscl_zns/B")
        xdir = os.path.join(td, "experiments/F45_alignement_cscl_zns/X")
        rdir = os.path.join(td, "repro")
        os.makedirs(bdir)
        os.makedirs(xdir)
        os.makedirs(rdir)
        for src, dst in [
            (os.path.join(WT, "repro/prereg_guard.py"), os.path.join(rdir, "prereg_guard.py")),
            (os.path.join(WT, "experiments/F45_alignement_cscl_zns/X/x_output.txt"), os.path.join(xdir, "x_output.txt")),
            (os.path.join(F45_B, "C3_reference_values.txt"), os.path.join(bdir, "C3_reference_values.txt")),
        ]:
            open(dst, "w").write(open(src).read())

        mutants = [
            ("INTACT", "", ""),
            ("C1_cscl_div10", '"cscl": "14.2"', '"cscl": "1.42"'),
            ("C1_zns_div10", '"zns": "7.3"', '"zns": "0.73"'),
            ("C2_cscl_div10", '"cscl": "8.4"', '"cscl": "0.84"'),
            ("C2_zns_div10", '"zns": "4.3"', '"zns": "0.43"'),
            ("a1_cscl_div10 (conservative)", '"cscl": Fr(1)', '"cscl": Fr(1, 10)'),
            ("a1_zns_div10 (conservative)", '"zns": Fr(3, 4)', '"zns": Fr(3, 40)'),
            ("a1_cscl_mul10 (unsound)", '"cscl": Fr(1)', '"cscl": Fr(10)'),
            ("a1_zns_mul10 (unsound)", '"zns": Fr(3, 4)', '"zns": Fr(30, 4)'),
            ("tail_t1_t2_div10 (in lam_coeffs)", "tail = t1 + t2", "tail = (t1 + t2) / 10"),
        ]
        for name, old, new in mutants:
            src = orig if not old else orig.replace(old, new, 1)
            if old:
                assert src != orig, name
            mpath = os.path.join(bdir, "f45b_fine.py")
            open(mpath, "w").write(src)
            r = subprocess.run([ARB_PY, "-I", mpath, "selftest"], capture_output=True, text=True)
            fails = [l.strip() for l in r.stdout.splitlines() if "FAIL" in l or "NO VERDICT" in l]
            err = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""
            print(f"  {name:34s}: rc={r.returncode} fails={fails} err={err!r}", flush=True)


def part2_cauchy_majorant():
    print("\n=== 1.2 CAUCHY MAJORANT M = zeta_{Z^3}(1.51) & BOUNDARY/BOX DISC CLEARANCES ===", flush=True)
    # 1. Verify |a_X(n)| <= r_3(n) for all 1 <= n <= 5000 by direct 3D lattice enumeration
    N = 5000
    r = math.isqrt(N) + 1
    r3 = [0] * (N + 1)
    a_cscl = [0] * (N + 1)
    a_zns = [0] * (N + 1)
    for x in range(-r, r + 1):
        x2 = x * x
        if x2 > N:
            continue
        for y in range(-r, r + 1):
            xy = x2 + y * y
            if xy > N:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if 0 < n <= N:
                    r3[n] += 1
                    ev = (x & 1 == 0) and (y & 1 == 0) and (z & 1 == 0)
                    od = (x & 1 == 1) and (y & 1 == 1) and (z & 1 == 1)
                    if ev:
                        a_cscl[n] += 1
                        if (x + y + z) % 4 == 0:
                            a_zns[n] += 1
                    elif od:
                        a_cscl[n] -= 1
                        if (x + y + z) % 4 == 3:
                            a_zns[n] -= 1
    max_rat_cscl = max(abs(a_cscl[n]) / r3[n] for n in range(1, N + 1) if r3[n] > 0)
    max_rat_zns = max(abs(a_zns[n]) / r3[n] for n in range(1, N + 1) if r3[n] > 0)
    assert max_rat_cscl <= 1.0 and max_rat_zns <= 1.0
    print(f"  Pointwise lattice injection check (1 <= n <= {N}): max |a_CsCl|/r3 = {max_rat_cscl:.4f}, max |a_ZnS|/r3 = {max_rat_zns:.4f} (both <= 1)", flush=True)

    # 2. Independent Arb AND mpmath computation of zeta_{Z^3}(1.51) and zeta_{Z^3}(s_lo) table
    ctx.prec = 300
    PI = arb.pi()
    for s_str in ("1.505", "1.51", "1.52", "1.55", "1.60", "1.75", "2.00"):
        s = arb(s_str)
        def f_z3(t, an):
            lt = t.log(analytic=an)
            q = acb(0).modular_theta(acb(0, 1) * t)
            return (((acb(s) - 1) * lt).exp() + ((acb(1) / 2 - acb(s)) * lt).exp()) * (q[2] ** 3 - 1)
        I = acb.integral(f_z3, acb(1), acb(80), rel_tol=arb(2) ** -220, abs_tol=arb(2) ** -240).real
        tail = arb(16) * arb(80) * (-PI * 80).exp()
        lam = -1 / s - 1 / (arb(3) / 2 - s) + I + arb(0, tail.upper())
        val = lam * (PI ** s) * s.rgamma()
        print(f"  Arb zeta_{{Z^3}}({s_str:>5s}) = {val.str(14)}", flush=True)
        if s_str == "1.51":
            assert val.upper() < arb("632.14354365")
            # Cross-check with pure mpmath (40 dps)
            with mp.workdps(45):
                sm = mp.mpf("1.51")
                Im = mp.quad(lambda t: (mp.power(t, sm - 1) + mp.power(t, mp.mpf("0.5") - sm)) * (mp.jtheta(3, 0, mp.exp(-mp.pi * t)) ** 3 - 1), [1, 2, 5, 15, 50])
                zm = (-1 / sm - 1 / (mp.mpf("1.5") - sm) + Im) * mp.power(mp.pi, sm) / mp.gamma(sm)
                print(f"  mpmath zeta_{{Z^3}}(1.51)  = {mp.nstr(zm, 14)} < M_DEC=632.14354365: {zm < mp.mpf('632.14354365')}", flush=True)

    # 3. Check all discs |s - c| <= R0 = 0.04 on left edge sigma = 1.55 and all 20 boxes
    R0 = Fr(1, 25)
    BOX = Fr(1, 100)
    print(f"  Left boundary sigma=1.55: Re(s) >= 1.55 - 0.04 = {float(Fr('1.55') - R0):.4f} == 1.5100 (exact boundary!)", flush=True)
    # Parse Stage-X zeros from X/x_output.txt
    import re
    zs = {"cscl": [], "zns": []}
    cur = None
    for line in open(os.path.join(WT, "experiments/F45_alignement_cscl_zns/X/x_output.txt")):
        m = re.match(r"== (cscl|zns) ", line)
        if m:
            cur = m.group(1)
        m = re.match(r"\s+zero ([0-9.]+) \+ ([0-9.]+)i", line)
        if m and cur:
            zs[cur].append((Fr(m.group(1)), Fr(m.group(2))))
    for kind in ("zns", "cscl"):
        min_re = min(s0 - BOX - R0 for s0, _ in zs[kind])
        print(f"  {kind:4s} ({len(zs[kind]):2d} boxes): min(s0 - BOX - R0) = {float(min_re):.6f} > 1.51 -> PASS", flush=True)
        assert min_re > Fr("1.51")


def part3_timing_bench():
    print("\n=== 1.3 BENCHMARK OF OUR INDEPENDENT EVALUATOR (ZERO TAYLOR DERIVATIVES) ===", flush=True)
    # Measure single evaluation time of Z_X(s) at various heights t and tolerances
    def eval_Z_indep(kind: str, sg: Fr, t_fr: Fr, extra_bits=110, tol_guard=50):
        t_val = float(t_fr)
        prec = int(math.pi * t_val / (2 * math.log(2))) + extra_bits
        old = ctx.prec
        ctx.prec = prec
        try:
            PI = arb.pi()
            LN4 = arb(4).log()
            s = acb(arb(sg.numerator) / arb(sg.denominator), arb(t_fr.numerator) / arb(t_fr.denominator))
            # Independent rigorous cutoffs:
            # Need tail <= 2^(-prec + tol_guard) -> nat_need = (prec - tol_guard)*ln(2) + 10
            nat_need = (prec - tol_guard) * math.log(2) + 15.0
            a1_num = 1.0 if kind == "cscl" else 0.75
            Tc1 = max(12, math.ceil(t_val / 2 + 30), math.ceil(nat_need / (a1_num * math.pi)))
            Tc2 = max(12, math.ceil(t_val / 2 + 30), math.ceil(nat_need / (3.0 * math.pi)))
            tol = arb(2) ** (-(prec - tol_guard))
            a1 = PI if kind == "cscl" else (arb(3) / 4) * PI
            a2 = 3 * PI
            C1 = arb("14.2") if kind == "cscl" else arb("7.3")
            C2 = arb("8.4") if kind == "cscl" else arb("4.3")
            e2 = arb((s.real - 1).upper())

            def f1(v, an):
                if not (v.real > 0):
                    return acb(arb("nan"), arb("nan"))
                lv = v.log(analytic=an)
                q = acb(0).modular_theta(acb(0, 1) * v)
                g1 = q[2] ** 3 - q[3] ** 3 if kind == "cscl" else (q[2] ** 3 + q[1] ** 3 - q[3] ** 3) / 2
                return (lv / 2 - s * (LN4 + lv)).exp() * g1

            def f2(t, an):
                if not (t.real > 0):
                    return acb(arb("nan"), arb("nan"))
                lt = t.log(analytic=an)
                q = acb(0).modular_theta(acb(0, 1) * (4 * t))
                g2 = q[2] ** 3 - q[1] ** 3 - 1 if kind == "cscl" else (q[2] ** 3 + q[3] ** 3 - q[1] ** 3) / 2 - 1
                return ((s - 1) * lt).exp() * g2

            I1 = acb.integral(f1, acb(1) / 4, acb(Tc1), abs_tol=tol, rel_tol=tol)
            I2 = acb.integral(f2, acb(1), acb(Tc2), abs_tol=tol, rel_tol=tol)
            # j = 0 tail bounds (exact, no concavity even needed for tail1; for tail2, t^e <= Tc2^e * exp((e/Tc2)*(t-Tc2)))
            t1 = C1 * (-a1 * Tc1).exp() / (8 * a1)
            b2 = e2 / Tc2
            assert a2 - b2 > 1
            t2 = C2 * (arb(Tc2) ** e2) * (-a2 * Tc2).exp() / (a2 - b2)
            rad = (t1 + t2).upper()
            lam = -1 / s + I1 + I2 + acb(arb(0, rad), arb(0, rad))
            return lam * (acb(PI) ** s) * s.rgamma(), prec, Tc1, Tc2
        finally:
            ctx.prec = old

    for kind, sg, t_s in [("zns", "1.55", "200"), ("zns", "1.55", "280"), ("zns", "1.55", "360"),
                          ("cscl", "1.55", "200"), ("cscl", "1.55", "350"), ("cscl", "1.55", "500")]:
        t0 = time.time()
        z, prec, tc1, tc2 = eval_Z_indep(kind, Fr(sg), Fr(t_s))
        dt = time.time() - t0
        print(f"  eval_Z_indep({kind:4s}, {sg}+{t_s:>3s}i): {dt:.3f}s prec={prec} Tc=({tc1},{tc2}) |Z|={abs(z).str(8)}", flush=True)


if __name__ == "__main__":
    print(f"UTC_START={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)
    part1_rederive_tail_bounds()
    part1_mutants()
    part2_cauchy_majorant()
    part3_timing_bench()
    print(f"UTC_END={datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}", flush=True)
