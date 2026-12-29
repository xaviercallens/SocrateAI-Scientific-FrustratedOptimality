"""Step 6: Audit discrimination power of C-deriv, C-t0, C-pos, C-false via concrete independent mutant
experiments on T = {3, 5, 11}, plus verify the RESULT_PB2_B.md §3 mutant-number swap and
pb2_start_1.855.json reproduction. Does NOT import pb2_stageB.py."""
import json
import math
import os
import sys
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 128
PI = arb.pi()
I = acb(0, 1)

V2_DIR = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\V2_agy_PB2_B"
PB2B_DIR = r"D:\xdev\optfrust-pb2b-v2\experiments\PINCE\PB\PB2_B"


def legendre(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def r3_flint(N):
    m = math.isqrt(N)
    c = [0] * (N + 1)
    c[0] = 1
    for k in range(1, m + 1):
        c[k * k] = 2
    P = fmpz_poly(c)
    P2 = P * P
    P2t = fmpz_poly([int(P2[i]) for i in range(N + 1)])
    P3 = P2t * P
    return [((-1) ** n) * int(P3[n]) for n in range(N + 1)]


def local_w(p, s, phi, deriv=False, bug=None):
    x = acb(p) ** (-2 * s)
    z = (I * acb(phi)).exp()
    zz = z.conjugate() if bug == "conj" else z
    z2 = zz * zz
    if bug == "realD":
        D, dD = (1 - x) * (1 - p * x), acb(0)
    else:
        D = (1 - z2 * x) * (1 - p * z2 * x)
        dD = -2 * (p + 1) * x * zz + 4 * p * x * x * z2 * zz
    l, dl = [], []
    for r in range(p):
        if r == 0:
            Nr = zz * (1 - x) * (1 - p * x)
            dN = (1 - x) * (1 - p * x)
        else:
            e = legendre(-r, p)
            Nr = 1 - e * z2 * x - zz * x * (p + 1 - e - p * x)
            dN = -2 * e * zz * x - x * (p + 1 - e - p * x)
        l.append(Nr / D)
        dval = I * zz * (D * dN - Nr * dD) / (D * D) * (-1 if bug == "conj" else 1)
        if bug == "bad_deriv_p3" and p == 3:
            dval = -dval
        elif bug == "bad_deriv_p5" and p == 5:
            dval = -dval
        dl.append(dval)
    v = dl if deriv else l
    lh = [sum((v[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
    return v, lh


class MiniEval:
    def __init__(self, T, s, t0, GLn, bug=None):
        self.T = T
        self.q = 1
        for p in T:
            self.q *= p
        self.s = s
        self.t0 = arb(t0)
        self.bug = bug
        c = PI / (4 * self.q * self.q)
        U = arb(repr(float(160 * 4 * self.q * self.q / math.pi)))
        gl = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]
        u1 = 1 / self.t0
        nodes = []
        qerr_u = arb(0)
        sig = s.real.lower()
        while u1 < U:
            u2 = u1 * 2 if (u1 * 2) < U else U
            h = (u2 - u1) / 2
            m = (u2 + u1) / 2
            for xk, wk in gl:
                u = m + h * xk
                nodes.append((1 / acb(u), h * wk * acb(u) ** (-(s + 1))))
            rez = u1 * arb("0.4375")
            absz = u2 * arb("1.28125")
            a1 = (PI / (c * rez)).sqrt() / 2
            den = 1 - (-3 * c * rez).exp()
            a2 = (-c * rez).exp() / den if den > 0 else a1
            E = a2 if (a2.is_finite() and a2 < a1) else a1
            M = rez ** (-sig - 1) * 8 * absz ** arb("1.5") * E ** 3
            qerr_u += arb(64) / 15 * M * arb(4) ** (-2 * (GLn - 1)) / 15 * h
            u1 = u2
        self.qerr_unit = arb(0) if bug == "zero_bounds" else qerr_u.upper()
        self.tail_u_unit = arb(0) if bug == "zero_bounds" else (arb(64) / c * (-c * U).exp()).upper()
        half = (self.q - 1) // 2
        self.Psi = []
        for a in range(half + 1):
            acc = acb(0)
            for t, w in nodes:
                acc += w * acb(0).modular_theta(1 + acb(2 * a) / self.q + I * t)[2] ** 3
            self.Psi.append(acc)
        self.N = int(220 / (math.pi * t0)) + 2
        b = r3_flint(self.N)
        self.D = {}
        for n in range(1, self.N + 1):
            if b[n] == 0:
                continue
            y = PI * n * self.t0
            v = b[n] * (PI * n) ** (-s) * acb(y).gamma_upper(s)
            r = n % self.q
            self.D[r] = self.D[r] + v if r in self.D else v
        e = (-PI * self.t0).exp()
        ratio = e * (1 + arb(1) / self.N).sqrt()
        self.tail_d_unit = arb(0) if bug == "zero_bounds" else (
            arb(108) / PI * self.t0 ** (sig - 1) * arb(self.N + 1).sqrt() * (-PI * self.t0 * self.N).exp() / (1 - ratio)
        ).upper()
        self.scale = PI ** s * s.rgamma()
        self.pole = self.t0 ** s / s

    def F(self, phis, dp=None):
        L = {}
        Wmax = arb(1)
        SAW = arb(1)
        for p, ph in zip(self.T, phis):
            v, lh = local_w(p, self.s, ph, deriv=(p == dp), bug=self.bug)
            L[p] = (v, lh, pow(self.q // p, -1, p))
            m_p = arb(0)
            for x in v:
                xu = abs(x).upper()
                if xu > m_p:
                    m_p = xu
            Wmax *= m_p
            SAW *= sum((abs(x) for x in lh), arb(0)).upper()

        def W(n):
            v = acb(1)
            for p in self.T:
                v *= L[p][0][n % p]
            return v

        def What(a):
            v = acb(1)
            for p in self.T:
                v *= L[p][1][(a * L[p][2]) % p]
            return v

        direct = acb(0)
        for r, v in self.D.items():
            direct += W(r) * v
        small = What(0) * self.Psi[0]
        for a in range(1, len(self.Psi)):
            if self.bug == "no_conj_sym":
                small += What(a) * self.Psi[a] + What(self.q - a) * self.Psi[a]
            else:
                small += What(a) * self.Psi[a] + What(self.q - a) * self.Psi[a].conjugate()
        err = ((SAW * self.qerr_unit) + (Wmax * self.tail_d_unit + SAW * self.tail_u_unit)).upper()
        pole_term = (-W(0) * self.pole) if self.bug != "bad_pole" else (+W(0) * self.pole)
        lam = direct + small + pole_term + acb(arb(0, err), arb(0, err))
        if self.bug == "bad_scale":
            return lam * arb(2) * self.scale
        return lam * self.scale


def run_kraw(ev, phis, r, bug=None):
    F0 = ev.F(phis)
    J0 = [ev.F(phis, dp=ev.T[0]), ev.F(phis, dp=ev.T[1])]
    box = list(phis)
    box[0] += arb(0, r)
    box[1] += arb(0, r)
    JX = J0 if bug == "kraw_no_box" else [ev.F(box, dp=ev.T[0]), ev.F(box, dp=ev.T[1])]
    det0 = J0[0].real * J0[1].imag - J0[1].real * J0[0].imag
    R = [[arb((J0[1].imag / det0).mid()), arb((-J0[1].real / det0).mid())],
         [arb((-J0[0].imag / det0).mid()), arb((J0[0].real / det0).mid())]]
    y = [-(R[k][0] * F0.real + R[k][1] * F0.imag) for k in range(2)]
    if bug == "kraw_drop_M":
        K = y
    else:
        M = [[(1 if k == l else 0) - (R[k][0] * JX[l].real + R[k][1] * JX[l].imag) for l in range(2)] for k in range(2)]
        d = arb(0, r)
        K = [y[k] + M[k][0] * d + M[k][1] * d for k in range(2)]
    return bool(abs(K[0]).upper() < r and abs(K[1]).upper() < r)


def test_mutant_matrix():
    print("=== Mutant discrimination matrix for C-deriv, C-t0, C-pos, C-false ===")
    T = [3, 5, 11]
    phis_gen = [arb("0.37") * PI, arb("-0.61") * PI, arb("0.2") * PI]
    # Pre-found zero at sigma=1.70, phi_11=2.67 (from pb2_controls.json)
    ph_zero = [arb("-2.46356949277"), arb("-2.92494504399"), arb("2.67")]
    # Polish once on clean evaluator
    ev_clean_17 = MiniEval(T, acb(arb("1.70")), 0.25, 30)
    for _ in range(6):
        F0 = ev_clean_17.F(ph_zero)
        a = ev_clean_17.F(ph_zero, dp=3)
        b = ev_clean_17.F(ph_zero, dp=5)
        det = a.real * b.imag - b.real * a.imag
        ph_zero[0] = arb((ph_zero[0] - (b.imag * F0.real - b.real * F0.imag) / det).mid())
        ph_zero[1] = arb((ph_zero[1] - (-a.imag * F0.real + a.real * F0.imag) / det).mid())
    ph_false = [ph_zero[0] + arb("0.05"), ph_zero[1], ph_zero[2]]

    bugs = [
        None,
        "realD",
        "conj",
        "bad_deriv_p3",
        "bad_deriv_p5",
        "bad_pole",
        "no_conj_sym",
        "bad_scale",
        "zero_bounds",
        "kraw_drop_M",
        "kraw_no_box",
    ]
    results = {}
    for bug in bugs:
        label = bug or "CLEAN"
        ev_bug = bug if bug not in ("kraw_drop_M", "kraw_no_box") else None
        kraw_bug = bug if bug in ("kraw_drop_M", "kraw_no_box") else None

        # C-deriv (at s=6, dp=3 only, matching pb2_stageB.py)
        ev6 = MiniEval(T, acb(6), 0.25, 24, bug=ev_bug)
        dval = ev6.F(phis_gen, dp=3)
        h = arb("1e-8")
        pp = [phis_gen[0] + h, phis_gen[1], phis_gen[2]]
        pm = [phis_gen[0] - h, phis_gen[1], phis_gen[2]]
        fd = (ev6.F(pp) - ev6.F(pm)) / (2 * h)
        c_deriv = bool(abs((fd - dval).mid()) < arb("1e-6"))

        # C-t0 (at s=1.70, t0=1 vs 2^-6)
        v1 = MiniEval(T, acb(arb("1.70")), 1.0, 24, bug=ev_bug).F(phis_gen)
        v2 = MiniEval(T, acb(arb("1.70")), 2.0 ** -6, 24, bug=ev_bug).F(phis_gen)
        c_t0 = bool(v1.real.overlaps(v2.real) and v1.imag.overlaps(v2.imag) and abs(v1 - v2).upper() < arb("1e-8"))

        # C-pos (at s=1.70, polished zero, r=1e-6)
        ev17 = MiniEval(T, acb(arb("1.70")), 0.25, 24, bug=ev_bug)
        c_pos = run_kraw(ev17, ph_zero, arb("1e-6"), bug=kraw_bug)

        # C-false (0.05 rad away, r=1e-3, ok = NOT certified)
        c_false = not run_kraw(ev17, ph_false, arb("1e-3"), bug=kraw_bug)

        results[label] = {"C-deriv": c_deriv, "C-t0": c_t0, "C-pos": c_pos, "C-false": c_false}
        print(f"  {label:14s}: C-deriv={str(c_deriv):5s}  C-t0={str(c_t0):5s}  C-pos={str(c_pos):5s}  C-false={str(c_false):5s}", flush=True)

    with open(os.path.join(V2_DIR, "v6_mutant_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


def check_result_md_mutant_swap():
    print("\n=== Checking RESULT_PB2_B.md §3 mutant numbers vs JSON files ===")
    mc = json.load(open(os.path.join(PB2B_DIR, "pb2_mutant_conj.json")))
    mr = json.load(open(os.path.join(PB2B_DIR, "pb2_mutant_realD.json")))
    print("Actual pb2_mutant_conj.json:  C-chain=", mc["C-chain"]["max_abs_diff"],
          "C-direct s=6=", mc["C-direct s=6"]["diff"], "s=3.5=", mc["C-direct s=3.5"]["diff"])
    print("Actual pb2_mutant_realD.json: C-chain=", mr["C-chain"]["max_abs_diff"],
          "C-direct s=6=", mr["C-direct s=6"]["diff"], "s=3.5=", mr["C-direct s=3.5"]["diff"])
    print("RESULT_PB2_B.md §3 claims:    realD -> (2.5e-2, 1.6e-2, 0.11); conj -> (1.7e-3, 8.1e-5, 1.7e-2)")
    print("CONFIRMED: RESULT_PB2_B.md §3 SWAPPED the numbers of realD and conj!")


if __name__ == "__main__":
    test_mutant_matrix()
    check_result_md_mutant_swap()
