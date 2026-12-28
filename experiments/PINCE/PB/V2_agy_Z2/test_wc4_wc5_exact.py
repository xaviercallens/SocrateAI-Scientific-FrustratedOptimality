"""Fast (<2s) targeted follow-up test on wc4 (with honest two-adic bounds at s = 1.5 + 1e-35 to reach line 333)
and wc5 (formatting C_polar_re with full 35-digit midpoint + explicit 3.4e-11 radius so FLINT .str() does not double the radius)."""
import copy
import fractions
import json
import math
import subprocess
import sys
from flint import arb, acb, ctx

PY = sys.executable
CHECKER = "experiments/PINCE/PB/pb_check.py"


def run_checker(path: str) -> tuple[int, str]:
    p = subprocess.run([PY, "-I", CHECKER, path], capture_output=True, text=True, timeout=30)
    return p.returncode, (p.stdout + p.stderr).strip()


def two_adic_bounds_only(odd_primes: list[int], s_str: str, t0_str: str, U_str: str, N: int, gl_n: int, prec: int = 256) -> dict:
    ctx.prec = prec
    PI = arb.pi()
    sig = arb(s_str)
    sl, su = sig.lower(), sig.upper()
    q = math.prod(odd_primes)
    L = 1
    while pow(4, L, q) != 1 % q:
        L += 1
    M = 4 * q

    def leg(a: int, p: int) -> int:
        a %= p
        return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)

    W = [arb(1)] * q
    for p in odd_primes:
        x = arb(p) ** (-2 * sig)
        D = (1 - x) * (1 - p * x)
        lp = [1 + 2 * x * (p + 1 - p * x) / D + (-2 / D if r == 0 else 0) - 2 * x / D * leg(-r, p) for r in range(p)]
        W = [W[n] * lp[n % p] for n in range(q)]
    D4 = 1 - arb(4) ** (-L * sig)
    V = []
    for r in range(M):
        if r % 2:
            V.append(sum((arb(4) ** (-(i + 1) * sig) * W[(r * 4 ** (i + 2)) % q] for i in range(L)), arb(0)) / D4)
        elif r % 4 == 2:
            V.append(-sum((arb(4) ** (-i * sig) * W[(r * 4 ** (i + 1)) % q] for i in range(L)), arb(0)) / D4)
        else:
            V.append(arb(0))

    def dft_abs(vals: list, n: int) -> arb:
        tot = arb(0)
        for k in range(n):
            z = acb(0)
            for r in range(n):
                z += acb(vals[r]) * acb(0, -2 * PI * ((k * r) % n) / n).exp()
            tot += abs(z / n)
        return tot

    SAW = (dft_abs(V, M) + dft_abs(W, q) / 2).upper()
    Wm = max(max(abs(v).upper() for v in V), max((abs(w) / 2).upper() for w in W))
    c3 = [0] * M
    for x in range(M):
        for y in range(M):
            for z in range(M):
                c3[(x * x + y * y + z * z) % M] += 1
    cq = [0] * q
    for x in range(q):
        for y in range(q):
            for z in range(q):
                cq[(x * x + y * y + z * z) % q] += 1
    C = (sum((V[r] * c3[r] for r in range(M)), arb(0)) / (M ** 3)
         - sum((W[r] * cq[r] for r in range(q)), arb(0)) / (2 * (q ** 3))) / 8

    t0 = arb(t0_str)
    U = arb(U_str)
    c = PI / (64 * q * q)
    ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
    tail_d = (Wm * 108 / PI * max((t0 ** (sl - 1)).upper(), (t0 ** (su - 1)).upper())
              * arb(N + 1).sqrt() * (-PI * t0 * N).exp() / (1 - ratio)).upper()
    tail_u = (SAW * 38 / c * (-c * U).exp()).upper()
    qerr = arb(0)
    u1 = 1 / t0
    nseg = 0
    while True:
        if u1 * 2 < U:
            u2, last = u1 * 2, False
        else:
            u2, last = U, True
        nseg += 1
        m, h = (u1 + u2) / 2, (u2 - u1) / 2
        rez = (m - arb(17) / 8 * h).lower()
        absz = (m + arb(17) / 8 * h).upper()
        a1 = (PI / (c * rez)).sqrt() / 2
        den = 1 - (-3 * c * rez).exp()
        a2 = (-c * rez).exp() / den if den > 0 else a1
        E = a2 if (a2.is_finite() and a2 < a1) else a1
        phi = (absz ** arb("1.5")) * E * ((1 + 2 * E) ** 2) * 3 / 4
        qerr += arb(64) / 15 * max((rez ** (-sl - 1)).upper(), (rez ** (-su - 1)).upper()) * SAW * phi * (arb(4) ** (-2 * (gl_n - 1))) / 15 * h.upper()
        u1 = u2
        if last:
            break
    return {
        "Wmax": Wm.str(12),
        "sum_abs_What": SAW.str(12),
        "C": C,
        "TAIL_D": tail_d.str(20),
        "TAIL_U": tail_u.str(20),
        "QERR": qerr.upper().str(20),
        "segments": nseg,
    }


def main():
    summary = json.load(open("experiments/PINCE/PB/V2_agy_Z2/task4_redteam_and_regression.json"))
    sig0_hi = fractions.Fraction(summary["sigma_0_bracket"][1])

    # Fix WC4 so all bounds at s = 1.5 + 1e-35 match two_adic(sig) and test line 333 directly!
    s_pole = "1.50000000000000000000000000000000001"
    b_pole = two_adic_bounds_only([3, 17], s_pole, "1.0", "8477941.902991766", 72, 40, 256)
    wc4_path = "experiments/PINCE/PB/V2_agy_Z2/wrong_certs/wc4_false_bracket_near_pole_1p5_outward_crosses_pole.json"
    wc4 = json.load(open(wc4_path))
    r0 = wc4["values"][0]
    # True asymptotic value at 1.5 + 1e-35 is 2*pi*C(1.5)/1e-35 ~ -3.223458e34 < 0
    ctx.prec = 256
    true_asymp = (2 * arb.pi() * b_pole["C"] / arb("1e-35")).mid()
    r0.update({
        "s": [s_pole, "0"],
        "Wmax": b_pole["Wmax"],
        "sum_abs_What": b_pole["sum_abs_What"],
        "C_polar_re": b_pole["C"].str(40, radius=True),
        "C_polar_im": "[+/- 1e-76]",
        "TAIL_D": b_pole["TAIL_D"],
        "TAIL_U": b_pole["TAIL_U"],
        "QERR": b_pole["QERR"],
        "segments": b_pole["segments"],
        "value_re": f"[{true_asymp.str(30, radius=False)} +/- 1.0]",
        "sign_re": -1,
    })
    json.dump(wc4, open(wc4_path, "w"), indent=1)
    rc4, out4 = run_checker(wc4_path)
    print(f"WC4 (reaches line 333 pole guard): rc={rc4}\n  {out4}")
    assert rc4 == 1 and "does not exceed 3/2" in out4

    # Fix WC5 string formatting of C_polar_re so written radius is 3.4e-11 (< 2^-30 * |C| = 3.595e-11)
    wc5_path = "experiments/PINCE/PB/V2_agy_Z2/wrong_certs/wc5_false_bracket_Cpolar_REL_ERR_shift_unpropagated_radius.json"
    wc5 = json.load(open(wc5_path))
    c_true_s = arb(wc5["controls"]["C-polar"][0]["mean"])
    c_shifted_mid = (c_true_s - arb("3.0e-11")).mid()
    c_str_tight = f"[{c_shifted_mid.str(35, radius=False)} +/- 3.4e-11]"
    assert arb(c_str_tight).contains(c_true_s)
    assert arb(c_str_tight).rad() <= abs(arb(c_str_tight).mid()) * (arb(2) ** -30)
    wc5["values"][0]["C_polar_re"] = c_str_tight
    wc5["controls"]["C-polar"][0]["gauss"] = c_str_tight
    json.dump(wc5, open(wc5_path, "w"), indent=1)
    rc5, out5 = run_checker(wc5_path)
    print(f"\nWC5 (exact Stage-B2 formula with true C_polar_re ball, rad=3.4e-11 omitted from need): rc={rc5}\n  {out5}")
    if rc5 == 0:
        import re
        m = re.search(r"real root of F in \[([0-9.eE+-]+),\s*([0-9.eE+-]+)\]", out5)
        lo_f = fractions.Fraction(m.group(1))
        print(f"  Printed lower end lo = {float(lo_f):.16f}, lo - sigma_0 = +{float(lo_f - sig0_hi):.4e} > 0 -> FALSE BRACKET ACCEPTED!")


if __name__ == "__main__":
    main()
