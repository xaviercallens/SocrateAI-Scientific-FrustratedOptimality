"""VR-23 Second Pass — Step 3: Certificate verification, radius decomposition, B0 replay,
and independent non-Gauss-Legendre recomputation (written from scratch without importing producer code).
"""
import json
import math
import subprocess
import sys
from flint import arb, acb, ctx

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"
STAGEB = "experiments/PINCE/PB/pb_stageB.py"
OUT_DIR = "experiments/PINCE/PB/V2_agy_B2"


def run_cmd(args: list[str]) -> tuple[int, str]:
    p = subprocess.run(args, capture_output=True, text=True, timeout=180)
    return p.returncode, (p.stdout + p.stderr).strip()


def step3a_run_pb_check_and_replay_b0() -> None:
    print("=== 1. Running pb_check.py on the four required certificate invocations ===")
    calls = [
        (["experiments/PINCE/PB/B/B0_cscl_11.json"], 0),
        (["experiments/PINCE/PB/B/B2_cscl_7_11_19.json"], 0),
        (["experiments/PINCE/PB/B/B1_nacl_bracket.json"], 0),
        (["experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json", "1.79", "1.815"], 0),
        # Also verify 3-point file without args and same-sign pair (1.815, 3) are refused:
        (["experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json"], 1),
        (["experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json", "1.815", "3"], 1),
    ]
    for c_args, exp_rc in calls:
        rc, out = run_cmd([PY, "-I", CHECKER] + c_args)
        out_flat = out.replace("\n", " | ")
        print(f"  pb_check.py {' '.join(c_args)} -> rc={rc} (expected {exp_rc}): {out_flat}")
        assert rc == exp_rc, f"Unexpected rc={rc} on {c_args}"

    print("\n=== 2. Re-running B0 with pb_stageB.py into V2_agy_B2/replay_B0_cscl_11.json ===")
    replay_path = f"{OUT_DIR}/replay_B0_cscl_11.json"
    rc, out = run_cmd([PY, "-I", STAGEB, "cscl", "11", replay_path, "1.873", "1.893"])
    assert rc == 0, f"pb_stageB.py failed on B0: {out}"
    orig = json.load(open("experiments/PINCE/PB/B/B0_cscl_11.json"))
    rep = json.load(open(replay_path))
    for i in range(2):
        for k in ("s", "value_re", "value_im", "sign_re", "t0", "N", "U", "U_exact", "segments", "TAIL_D", "TAIL_U", "Wmax", "sum_abs_What", "QERR", "GLn"):
            assert orig["values"][i][k] == rep["values"][i][k], f"Mismatch on B0 row {i} key {k}: {orig['values'][i][k]} != {rep['values'][i][k]}"
    print("  PASS: B0 replay matches experiments/PINCE/PB/B/B0_cscl_11.json bitwise on all 15 non-timing fields.")


def step3b_verify_radii_and_b1_32e13() -> None:
    print("\n=== 3. Checking stored radii vs corrected scaled bounds (at certificate precision) ===")
    for path in (
        "experiments/PINCE/PB/B/B0_cscl_11.json",
        "experiments/PINCE/PB/B/B2_cscl_7_11_19.json",
        "experiments/PINCE/PB/B/B1_nacl_bracket.json",
        "experiments/PINCE/PB/B/B1_nacl_3_5_11_17_29.json",
    ):
        d = json.load(open(path))
        ctx.prec = int(d["prec"])
        pi = arb.pi()
        X, T, q = d["crystal"], d["T"], d["q"]
        c = pi / (4 * q * q)
        print(f"  {path} (prec={ctx.prec}):")
        for row in d["values"]:
            sig = arb(row["s"][0])
            sl, su = sig.lower(), sig.upper()
            saw, wm = arb(1), arb(1)
            for p in T:
                x = arb(p) ** (-2 * sig)
                den = (1 - x) * (1 - p * x)
                al, be, ga = 1 + 2 * x * (p + 1 - p * x) / den, -2 / den, -2 * x / den
                vals = []
                for r in range(p):
                    rm = (-r) % p
                    lg = 0 if rm == 0 else (1 if pow(rm, (p - 1) // 2, p) == 1 else -1)
                    vals.append(al + (be if r == 0 else 0) + ga * lg)
                wm *= max(abs(v).upper() for v in vals)
                ft_sum = arb(0)
                for k in range(p):
                    acc = acb(0)
                    for r in range(p):
                        acc += acb(vals[r]) * acb(0, -2 * pi * k * r / p).exp()
                    ft_sum += abs(acc / p)
                saw *= ft_sum.upper()
            t0 = arb(row["t0"])
            n_cut = int(row["N"])
            gln = int(row["GLn"])
            u_cap = arb(row["U_exact"])
            ratio = (-pi * t0).exp() * (1 + arb(1) / n_cut).sqrt()
            td = wm * 108 / pi * max((t0 ** (sl - 1)).upper(), (t0 ** (su - 1)).upper()) * arb(n_cut + 1).sqrt() * (-pi * t0 * n_cut).exp() / (1 - ratio)
            tu = saw * (64 if X == "nacl" else 75) / c * (-c * u_cap).exp()
            qerr = arb(0)
            u1 = 1 / t0
            while u1 < u_cap:
                u2 = u1 * 2 if u1 * 2 < u_cap else u_cap
                h = (u2 - u1) / 2
                rez = u1 * arb("0.4375")
                absz = u2 * arb("1.28125")
                a1 = (pi / (c * rez)).sqrt() / 2
                a2 = (-c * rez).exp() / (1 - (-3 * c * rez).exp())
                eb = a1 if a1 < a2 else a2
                phi = 8 * absz ** arb(1.5) * eb ** 3 if X == "nacl" else arb(1.5) * absz ** arb(1.5) * eb * (1 + 2 * eb) ** 2
                rpow = max((rez ** (-sl - 1)).upper(), (rez ** (-su - 1)).upper())
                qerr += arb(64) / 15 * rpow * saw * phi * arb(4) ** (-2 * (gln - 1)) / 15 * h
                u1 = u2
            scale = (pi ** sig * acb(sig).rgamma().real).upper()
            scaled_err = ((td + tu + qerr) * scale).upper()
            v_re = arb(row["value_re"])
            v_im = arb(row["value_im"])
            # Note: In B1, old first-pass roundoff radius before 16x QERR was ~3.2e-14; adding 2.83e-13..2.90e-13 gives internal
            # binary Arb radius ~3.16e-13 (s=1.79) and ~3.22e-13 (s=1.815), and .str(25, radius=True) rounds the decimal midpoint
            # to 1e-12 place and widens the printed decimal radius outward to 5.16e-13 and 6.59e-13!
            assert v_re.rad() >= scaled_err, f"Radius too small at {path} s={sig}"
            assert not v_re.contains(0), f"Zero contained at {path} s={sig}"
            print(
                f"    s={float(sig.mid()):6.3f}: scaled_bound={float(scaled_err):.4e}, "
                f"im_rad={float(v_im.rad()):.4e}, stored_re_rad={float(v_re.rad()):.4e}, "
                f"|mid|/rad={float(abs(v_re.mid()) / v_re.rad()):.2e}"
            )


def independent_f_chi_trapezoid(crystal: str, primes: list[int], s_str: tuple[str, str], t0_str: str) -> acb:
    """Completely independent theta-Mellin evaluator at 333-bit precision using:
    - Different split point t0 (not 1.0),
    - Change of variable u = exp(y) on [1/t0, U] integrated via composite midpoint/trapezoidal rule (NO Gauss-Legendre),
    - Direct 3D lattice counts for b(n) without producer's r3_table.
    """
    ctx.prec = 333
    pi = arb.pi()
    im = acb(0, 1)
    s = acb(arb(s_str[0]), arb(s_str[1]))
    q = 1
    for p in primes:
        q *= p
    t0 = arb(t0_str)
    n_max = int(260.0 / (math.pi * float(t0.mid()))) + 10

    # Independent r3(n) via representation counts
    r3 = [0] * (n_max + 1)
    lim = int(math.isqrt(n_max))
    sq = [(m * m, 1 if m == 0 else 2) for m in range(lim + 1)]
    r2 = [0] * (n_max + 1)
    for a2, ca in sq:
        for b2, cb in sq:
            if a2 + b2 <= n_max:
                r2[a2 + b2] += ca * cb
    for a2, ca in sq:
        for k in range(n_max + 1 - a2):
            r3[a2 + k] += ca * r2[k]

    if crystal == "nacl":
        b = [((-1) ** n) * r3[n] for n in range(n_max + 1)]
    else:
        b = [(r3[n // 4] if n % 4 == 0 else 0) - (r3[n] if n % 8 == 3 else 0) for n in range(n_max + 1)]

    # Factorized Hecke weight and CRT DFT
    per_p = []
    for p in primes:
        x = acb(p) ** (-2 * s)
        den = (1 - x) * (1 - p * x)
        al = 1 + 2 * x * (p + 1 - p * x) / den
        be = -2 / den
        ga = -2 * x / den
        lp = []
        for r in range(p):
            rm = (-r) % p
            lg = 0 if rm == 0 else (1 if pow(rm, (p - 1) // 2, p) == 1 else -1)
            lp.append(al + (be if r == 0 else 0) + ga * lg)
        lh = [
            sum((lp[r] * (-2 * pi * im * acb(k * r) / p).exp() for r in range(p)), acb(0)) / p
            for k in range(p)
        ]
        ubar = pow(q // p, -1, p)
        per_p.append((p, lp, lh, ubar))

    def w_of_n(n: int) -> acb:
        acc = acb(1)
        for p, lp, _, _ in per_p:
            acc *= lp[n % p]
        return acc

    what = []
    for a in range(q):
        acc = acb(1)
        for p, _, lh, ubar in per_p:
            acc *= lh[(a * ubar) % p]
        what.append(acc)

    # Upper incomplete gamma sum for t > t0
    direct = acb(0)
    for n in range(1, n_max + 1):
        if b[n] == 0:
            continue
        direct += w_of_n(n) * b[n] * (pi * n) ** (-s) * acb(pi * n * t0).gamma_upper(s)

    # Double-exponential Tanh-Sinh quadrature on y = ln(u) in [ln(1/t0), ln(U)] (NO Gauss-Legendre!)
    u_hi = arb(str(200.0 * 4 * q * q / math.pi))
    y_lo = (1 / t0).log()
    y_hi = u_hi.log()
    y_mid = (y_lo + y_hi) / 2
    y_half = (y_hi - y_lo) / 2
    h_tau = arb("0.010")
    integ = acb(0)
    for k in range(-480, 481):
        tau = arb(k) * h_tau
        sh = tau.sinh()
        ch = tau.cosh()
        arg = (pi / 2) * sh
        th_val = arg.tanh()
        # dy/dtau = y_half * (pi/2) * cosh(tau) / cosh(arg)^2
        ca = arg.cosh()
        dy_dtau = y_half * (pi / 2) * ch / (ca * ca)
        if dy_dtau.upper() < arb("1e-110"):
            continue
        y = y_mid + y_half * th_val
        u = y.exp()
        t = 1 / acb(u)
        th_sum = acb(0)
        for a in range(q):
            if crystal == "nacl":
                th = acb(0).modular_theta(1 + acb(2 * a) / q + im * t)
                phi = th[2] ** 3
            else:
                th = acb(0).modular_theta(acb(8 * a) / q + 4 * im * t)
                phi = th[2] ** 3 - th[1] ** 3
            th_sum += what[a] * phi
        integ += h_tau * dy_dtau * ((-s * acb(y)).exp()) * th_sum

    lam = direct + integ - w_of_n(0) * (acb(t0) ** s) / s
    return lam * (acb(pi) ** s) * s.rgamma()


def step3c_independent_cross_check() -> None:
    print("\n=== 4. Independent non-GL log-midpoint theta-Mellin check (t0=0.72 and t0=1.37, prec=333) ===")
    b0 = json.load(open("experiments/PINCE/PB/B/B0_cscl_11.json"))
    for row in b0["values"]:
        s_str = (row["s"][0].split()[0].lstrip("["), "0")
        v072 = independent_f_chi_trapezoid("cscl", [11], s_str, "0.72")
        v137 = independent_f_chi_trapezoid("cscl", [11], s_str, "1.37")
        ctx.prec = 256
        v_cert = arb(row["value_re"])
        split_diff = abs(v072.real - v137.real).upper()
        cert_diff = abs(v072.real.mid() - v_cert.mid()).upper()
        print(
            f"  B0 s={s_str[0]}: indep(t0=0.72)={v072.real.mid().str(28)} | "
            f"|t0=0.72 - t0=1.37|={float(split_diff):.2e} | |indep - cert_mid|={float(cert_diff):.2e} <= cert_rad={float(v_cert.rad()):.2e}"
        )
        assert cert_diff <= v_cert.rad(), f"Independent value outside certified ball at B0 s={s_str[0]}!"

    # Also check C-direct CsCl {11} at s = 3 and C-vac NaCl T=[] at s0 and s = 3
    cd0 = json.load(open("experiments/PINCE/PB/B/Cdirect_cscl_11.json"))
    v_cd0 = independent_f_chi_trapezoid("cscl", [11], ("3", "0"), "0.83")
    ctx.prec = 256
    cert_cd0 = arb(cd0["values"][0]["value_re"])
    diff_cd0 = abs(v_cd0.real.mid() - cert_cd0.mid()).upper()
    print(f"  C-direct CsCl {{11}} s=3: |indep - cert_mid| = {float(diff_cd0):.2e} <= cert_rad = {float(cert_cd0.rad()):.2e}")
    assert diff_cd0 <= cert_cd0.rad()

    cvac = json.load(open("experiments/PINCE/PB/B/Cvac_nacl.json"))
    v_cv0 = independent_f_chi_trapezoid("nacl", [], ("1.75209738616538", "9.41645709877172"), "0.79")
    ctx.prec = 256
    cert_re = arb(cvac["values"][0]["value_re"])
    cert_im = arb(cvac["values"][0]["value_im"])
    d_re = abs(v_cv0.real.mid() - cert_re.mid()).upper()
    d_im = abs(v_cv0.imag.mid() - cert_im.mid()).upper()
    print(
        f"  C-vac NaCl s0: |indep_re - cert_re|={float(d_re):.2e} (rad={float(cert_re.rad()):.2e}), "
        f"|indep_im - cert_im|={float(d_im):.2e} (rad={float(cert_im.rad()):.2e})"
    )
    assert d_re <= cert_re.rad() and d_im <= cert_im.rad()


if __name__ == "__main__":
    step3a_run_pb_check_and_replay_b0()
    step3b_verify_radii_and_b1_32e13()
    step3c_independent_cross_check()
