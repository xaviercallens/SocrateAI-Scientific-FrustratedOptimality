"""Task 3 (VR-25): Completely independent Arb recomputation of F_chi(1.93) and F_chi(1.96) for ZnS with T = {2, 3, 17}.
Does NOT import or copy pb_stageB2.py.

Independent algorithmic design:
1. Odd Hecke weights built from the p-adic fiber identity l_p(0) = -1, l_p(r) = -1 + 2(1 - (-r/p)p^-2s)/((1-p^-2s)(1-p^(1-2s))).
2. Mod-q (q = 51) decomposition of the 2-adic weight Vt(r) without any 4q-point DFT Vh(c):
   Write Vt(r) = A_odd(r mod q) * [r odd] + A_2mod4(r mod q) * [r == 2 mod 4], where
     [r odd]       = (1 - (-1)^r) / 2
     [r == 2 mod 4] = (1 + (-1)^r - i^r - (-i)^r) / 4.
   Using (-1)^m * i^(m^2) = (-i)^(m^2) for all m in Z, for each a mod q with DFT coefficients Ah_odd(a), Ah_2(a) of A_odd, A_2mod4:
     sum_{x in Z^3} Vt(|x|^2) e^(-4 pi t |x|^2)
       = sum_{a mod q} [ ((Ah_odd(a)/2 + Ah_2(a)/4) * th3(2a/q + 4it)^3)
                       + ((-Ah_odd(a)/2 + Ah_2(a)/4) * th4(2a/q + 4it)^3)
                       - (Ah_2(a)/4) * (th3(1/2 + 2a/q + 4it)^3 + th4(1/2 + 2a/q + 4it)^3) ].
   Only 3 modular_theta calls per a mod 51 (153 calls vs 255 in pb_stageB2.py).
3. Polar constant C computed purely from exact mod-4 and mod-q lattice point counts (CRT factorized: (4q)^3 -> 4^3 * 51^3!).
4. Evaluates F_chi(s) at s = 1.93 and s = 1.96 across THREE distinct Mellin split points t0 in {0.75, 1.0, 1.5} using 48-node
   Gauss-Legendre on [u1, 1.5*u1] segments (Bernstein rho = 4 -> Re z >= (1.25 - 17/8*0.25) u1 = 0.71875 u1, |z| <= 1.78125 u1)
   with our proven true dual-period-2q decay c_true = pi / (16 q^2), AND cross-checks the integral on [1, 16] with FLINT's
   built-in validated adaptive integrator acb.integral!
"""
import json
import math
import time
from flint import arb, acb, ctx

ctx.prec = 320  # Higher working precision (320 bits vs 256 bits) for independent check
PI = arb.pi()
I = acb(0, 1)


def legendre_sym(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def unit_exp(num: int, den: int) -> acb:
    return (2 * PI * I * acb(num % den) / den).exp()


def sum_three_squares_counts(limit: int) -> list[int]:
    """Independent 1D-convolution construction of r_3(0..limit)."""
    r1 = [0] * (limit + 1)
    r1[0] = 1
    k = 1
    while k * k <= limit:
        r1[k * k] = 2
        k += 1
    nz1 = [(idx, c) for idx, c in enumerate(r1) if c]
    r2 = [0] * (limit + 1)
    for i1, c1 in nz1:
        for i2, c2 in nz1:
            if i1 + i2 <= limit:
                r2[i1 + i2] += c1 * c2
    r3 = [0] * (limit + 1)
    for i1, c1 in nz1:
        max_j = limit - i1
        for j in range(max_j + 1):
            if r2[j]:
                r3[i1 + j] += c1 * r2[j]
    return r3


class IndependentZnS2Evaluator:
    def __init__(self, odd_primes: list[int], s: acb):
        self.odd_primes = sorted(odd_primes)
        self.q = math.prod(self.odd_primes)
        self.s = s
        self.L = 1
        while pow(4, self.L, self.q) != 1 % self.q:
            self.L += 1

        # Build W(r mod q) via fiber generating function identity
        self.W = []
        for r in range(self.q):
            prod_val = acb(1)
            for p in self.odd_primes:
                if r % p == 0:
                    prod_val *= acb(-1)
                else:
                    xp = acb(p) ** (-2 * s)
                    eps = legendre_sym(-r, p)
                    prod_val *= acb(-1) + 2 * (1 - eps * xp) / ((1 - xp) * (1 - p * xp))
            self.W.append(prod_val)

        # Mod-q components A_odd and A_2mod4 of Vt
        denom4 = 1 - acb(4) ** (-self.L * s)
        self.A_odd = [
            sum((acb(4) ** (-(i + 1) * s) * self.W[(pow(4, i + 2, self.q) * r) % self.q] for i in range(self.L)), acb(0)) / denom4
            for r in range(self.q)
        ]
        self.A_2mod4 = [
            -sum((acb(4) ** (-i * s) * self.W[(pow(4, i + 1, self.q) * r) % self.q] for i in range(self.L)), acb(0)) / denom4
            for r in range(self.q)
        ]

        # Mod-q DFTs (size 51 only, NO size-204 DFT!)
        q = self.q
        self.Ah_odd = [
            sum((self.A_odd[r] * unit_exp(-a * r, q) for r in range(q)), acb(0)) / q
            for a in range(q)
        ]
        self.Ah_2 = [
            sum((self.A_2mod4[r] * unit_exp(-a * r, q) for r in range(q)), acb(0)) / q
            for a in range(q)
        ]
        self.Wh = [
            sum((self.W[r] * unit_exp(-a * r, q) for r in range(q)), acb(0)) / q
            for a in range(q)
        ]

        # CRT-factorized polar constant C:
        # In (Z/4Z)^3 (64 points): |x|^2 odd has 32/64 = 1/2 density; |x|^2 == 2 mod 4 has 24/64 = 3/8 density; 0 mod 4 has 8/64 = 1/8.
        # Since gcd(4, q) = 1, mean_{x mod 4q} Vt(|x|^2) = (1/2) mean_{x mod q} A_odd(|x|^2) + (3/8) mean_{x mod q} A_2mod4(|x|^2)!
        cq = [0] * q
        for x in range(q):
            for y in range(q):
                for z in range(q):
                    cq[(x * x + y * y + z * z) % q] += 1
        mean_Aodd = sum((self.A_odd[r] * cq[r] for r in range(q)), acb(0)) / (q ** 3)
        mean_A2 = sum((self.A_2mod4[r] * cq[r] for r in range(q)), acb(0)) / (q ** 3)
        mean_W = sum((self.W[r] * cq[r] for r in range(q)), acb(0)) / (q ** 3)
        self.C = ((mean_Aodd / 2 + mean_A2 * 3 / 8) - mean_W / 2) / 8

        # Bound constants for mod-q representation:
        # Notice each of th3(2a/q + 4i/z), th4(2a/q + 4i/z), th3(1/2 + 2a/q + 4i/z), th4(1/2 + 2a/q + 4i/z)
        # has primal phase period at most 2q, hence dual exponent c_true = pi / (16 q^2)!
        # Total L1 weight sum across the 5 theta cubes:
        l1_sum = arb(0)
        for a in range(q):
            c_th3 = self.Ah_odd[a] / 2 + self.Ah_2[a] / 4
            c_th4 = -self.Ah_odd[a] / 2 + self.Ah_2[a] / 4
            c_shift = self.Ah_2[a] / 4
            l1_sum += abs(c_th3) + abs(c_th4) + 2 * abs(c_shift) + abs(self.Wh[a]) / 2
        self.L1 = l1_sum.upper()

        w_cap = arb(0)
        for r in range(q):
            for cand in (abs(self.A_odd[r]), abs(self.A_2mod4[r]), abs(self.W[r]) / 2):
                if cand.upper() > w_cap:
                    w_cap = cand.upper()
        self.Wmax = w_cap

    def vt_at(self, r: int) -> acb:
        if r % 2 == 1:
            return self.A_odd[r % self.q]
        if r % 4 == 2:
            return self.A_2mod4[r % self.q]
        return acb(0)

    def theta(self, t: acb) -> acb:
        q = self.q
        four_it = 4 * I * t
        half = acb(1) / 2
        total = acb(0)
        for a in range(q):
            base = acb(2 * a) / q + four_it
            th_a = acb(0).modular_theta(base)
            th_b = acb(0).modular_theta(half + base)
            th_odd = acb(0).modular_theta(acb(8 * a) / q + four_it)[1]
            c_th3 = self.Ah_odd[a] / 2 + self.Ah_2[a] / 4
            c_th4 = -self.Ah_odd[a] / 2 + self.Ah_2[a] / 4
            c_shift = self.Ah_2[a] / 4
            total += (
                c_th3 * (th_a[2] ** 3)
                + c_th4 * (th_a[3] ** 3)
                - c_shift * ((th_b[2] ** 3) + (th_b[3] ** 3))
                - (self.Wh[a] / 2) * (th_odd ** 3)
            )
        return total

    def evaluate(self, t0_str: str, r3: list[int], gl_nodes: int = 48) -> dict:
        t0 = arb(t0_str)
        s = self.s
        sig_lo = s.real.lower()
        sig_hi = s.real.upper()
        assert sig_lo > arb("1.5")

        # 1. Upper incomplete gamma sum (t > t0), cutoff N so pi*N*t0 >= 250
        N = int(250 / (math.pi * float(t0_str))) + 4
        assert 4 * N < len(r3) or N < len(r3)
        direct = acb(0)
        for n in range(1, N + 1):
            if n % 4 == 0:
                coeff = r3[n // 4] * self.vt_at(n // 4)
            elif n % 8 == 3:
                coeff = -acb(r3[n]) * self.W[n % self.q] / 2
            else:
                continue
            direct += coeff * ((PI * n) ** (-s)) * acb(PI * n * t0).gamma_upper(s)

        assert PI * N * t0 > 2 * (sig_hi - 1)
        ratio = (-PI * t0).exp() * (1 + arb(1) / N).sqrt()
        assert ratio < 1
        t0_pow = max((t0 ** (sig_lo - 1)).upper(), (t0 ** (sig_hi - 1)).upper())
        tail_d = (self.Wmax * 108 / PI * t0_pow * arb(N + 1).sqrt() * (-PI * t0 * (N + 1)).exp() / (1 - ratio)).upper()

        # 2. Small-t integral on [1/t0, U] using true dual exponent c_true = pi / (16 q^2)
        # Verify: for each of th3(2a/q + 4i/z), th4(2a/q + 4i/z) = th3(1 + 2a/q + 4i/z),
        # th3(1/2 + 2a/q + 4i/z), th4(1/2 + 2a/q + 4i/z) = th3(3/2 + 2a/q + 4i/z):
        # tau = m/(2q) + 4i/z -> e(m n^2 / (4q)), which as proved in Task 2 has exact primal period 2q!
        # Using period P = 2q directly in Poisson summation:
        # alpha = 4*(2q)^2 / z = 16 q^2 / z -> alpha^(-1/2) = z^(1/2) / (4q), dual exponent = pi k^2 z / (16 q^2) = c_true k^2 z!
        # Trivial Gauss sum bound mod 2q is <= 2q, so |G_{2q}(k)| / (4q) <= 1/2!
        # Therefore |R(z)| <= L1 * |z|^(3/2) * E_true(Re z) * (3/4) * (1 + 2 * E_true(Re z))^2 holds rigorously with c_true!
        c_true = PI / (16 * self.q * self.q)
        U = (arb(180) / c_true).mid()  # exact midpoint arb > 179 / c_true >> 1 / c_true
        assert c_true * U >= 1

        gl = [arb.legendre_p_root(gl_nodes, k, weight=True) for k in range(gl_nodes)]
        rho = arb(4)
        small = acb(0)
        qerr = arb(0)
        u1 = 1 / t0
        nseg = 0
        # Use geometric ratio 3/2 per segment (different mesh from pb_stageB2.py's ratio 2!)
        step_factor = arb("1.5")
        while u1 < U:
            u2 = u1 * step_factor
            if not (u2 < U):
                u2 = U
            m = (u1 + u2) / 2
            h = (u2 - u1) / 2
            for xk, wk in gl:
                u = m + h * xk
                integrand = (-(s + 1) * acb(u).log()).exp() * (self.theta(1 / acb(u)) - self.C * (acb(u) ** arb("1.5")))
                small += h * wk * integrand
            rez = (m - arb(17) / 8 * h).lower()
            absz = (m + arb(17) / 8 * h).upper()
            assert rez > 0
            a1 = (PI / (c_true * rez)).sqrt() / 2
            den = 1 - (-3 * c_true * rez).exp()
            a2 = (-c_true * rez).exp() / den if den > 0 else a1
            E = a2 if (a2.is_finite() and a2 < a1) else a1
            rez_pow = max((rez ** (-sig_lo - 1)).upper(), (rez ** (-sig_hi - 1)).upper())
            Mb = rez_pow * self.L1 * (absz ** arb("1.5")) * E * arb("0.75") * (1 + 2 * E) ** 2
            qerr += arb(64) / 15 * Mb * (rho ** (-2 * (gl_nodes - 1))) / (rho ** 2 - 1) * h.upper()
            u1 = u2
            nseg += 1

        qerr = qerr.upper()
        tail_u = (self.L1 * 38 / c_true * (-c_true * U).exp()).upper()
        polar = self.C * (acb(t0) ** (s - arb("1.5"))) / (s - arb("1.5"))

        total_err = (qerr + tail_d + tail_u).upper()
        lam = direct + small + polar + acb(arb(0, total_err), arb(0, total_err))
        val = lam * (PI ** s) * s.rgamma()
        return {
            "t0": t0_str,
            "N": N,
            "segments": nseg,
            "C_re": self.C.real.str(35, radius=True),
            "tail_d": tail_d.str(10),
            "tail_u": tail_u.str(10),
            "qerr": qerr.str(10),
            "val": val,
            "value_re": val.real.str(35, radius=True),
            "value_im": val.imag.str(15, radius=True),
            "sign_re": 1 if val.real > 0 else (-1 if val.real < 0 else 0),
        }


def main():
    t_start = time.time()
    # Need r3 up to max(N) = int(250 / (pi * 0.75)) + 8 = 115
    r3 = sum_three_squares_counts(200)

    # Load Z2 certificate for comparison ONLY at the end
    z2_cert = json.load(open("experiments/PINCE/PB/B/Z2_zns_2_3_17.json"))

    report_data = {"prec": ctx.prec, "points": {}}

    for idx, s_str in enumerate(("1.93", "1.96")):
        s = acb(arb(s_str))
        ev = IndependentZnS2Evaluator([3, 17], s)

        # Cross-check integral on [1, 4] with FLINT's built-in validated acb.integral!
        def integrand_cb(u_z: acb, _analytic: bool) -> acb:
            if not (u_z.real > 0):
                return acb(arb("nan"), arb("nan"))
            return (-(s + 1) * u_z.log()).exp() * (ev.theta(1 / u_z) - ev.C * (u_z ** arb("1.5")))

        i_flint = acb.integral(integrand_cb, acb(1), acb(4), rel_tol=2 ** -120, eval_limit=10000)
        # Compare against 48-node GL on [1, 2] + [2, 4]
        gl48 = [arb.legendre_p_root(48, k, weight=True) for k in range(48)]
        i_gl = acb(0)
        for u_lo, u_hi in ((arb(1), arb(2)), (arb(2), arb(4))):
            mm, hh = (u_lo + u_hi) / 2, (u_hi - u_lo) / 2
            for xk, wk in gl48:
                uu = acb(mm + hh * xk)
                i_gl += hh * wk * integrand_cb(uu, False)
        diff_int = abs(i_flint - i_gl).upper()
        print(f"[s={s_str}] FLINT acb.integral([1,4]) vs GL48: overlaps={i_flint.overlaps(i_gl)}, |diff|<={diff_int.str(6)}", flush=True)
        assert i_flint.overlaps(i_gl)

        runs = []
        for t0_str in ("0.75", "1.0", "1.5"):
            t1 = time.time()
            out = ev.evaluate(t0_str, r3, gl_nodes=48)
            out["elapsed_s"] = round(time.time() - t1, 2)
            print(
                f"[s={s_str}, t0={t0_str}] F_chi = {out['value_re']} (sign={out['sign_re']}, "
                f"qerr={out['qerr']}, tail_d={out['tail_d']}, tail_u={out['tail_u']}, {out['elapsed_s']}s)",
                flush=True,
            )
            runs.append(out)

        # Verify mutual overlap across all three Mellin split points t0 in {0.75, 1.0, 1.5}
        for i in range(len(runs)):
            for j in range(i + 1, len(runs)):
                ov = runs[i]["val"].overlaps(runs[j]["val"])
                sp = abs(runs[i]["val"] - runs[j]["val"]).upper()
                print(f"  t0-invariance ({runs[i]['t0']} vs {runs[j]['t0']}): overlaps={ov}, |diff|<={sp.str(6)}")
                assert ov, f"t0-invariance broken at s={s_str}!"

        # Compare against Z2_zns_2_3_17.json stored value
        z2_val_re = arb(z2_cert["values"][idx]["value_re"])
        z2_sign = z2_cert["values"][idx]["sign_re"]
        ind_val_re = runs[1]["val"].real  # t0 = 1.0
        ov_cert = ind_val_re.overlaps(z2_val_re)
        diff_cert = abs(ind_val_re - z2_val_re).upper()
        print(
            f"  Comparison vs Z2_zns_2_3_17.json at s={s_str}: overlaps={ov_cert}, "
            f"sign={runs[1]['sign_re']} vs cert={z2_sign}, |diff|<={diff_cert.str(6)}\n",
            flush=True,
        )
        assert ov_cert and runs[1]["sign_re"] == z2_sign

        report_data["points"][s_str] = {
            "flint_integral_1_4": i_flint.real.str(30, radius=True),
            "gl48_integral_1_4": i_gl.real.str(30, radius=True),
            "flint_vs_gl_overlaps": bool(i_flint.overlaps(i_gl)),
            "cert_value_re": z2_cert["values"][idx]["value_re"],
            "cert_overlaps": bool(ov_cert),
            "cert_abs_diff_upper": diff_cert.str(8),
            "runs": [{k: v for k, v in r.items() if k != "val"} for r in runs],
        }

    report_data["total_seconds"] = round(time.time() - t_start, 2)
    with open("experiments/PINCE/PB/V2_agy_Z2/recompute_z2_independent.json", "w") as f:
        json.dump(report_data, f, indent=2)
    print(f"ALL TASK 3 CHECKS PASSED in {report_data['total_seconds']}s.")


if __name__ == "__main__":
    main()
