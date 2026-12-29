"""PB2, stage B (Arb). Certified zero of the NaCl series twisted by a complex completely multiplicative character,
F_phi(s) = sum_n b(n) chi(n) n^-s, chi(p) = e^{i phi_p} for p in T (odd primes), chi(p) = 1 elsewhere, at a real s = sigma0 > 3/2.
Protocol frozen in ADDENDUM_PB2_B_2026-12-29.md (tag prereg/PINCE-PB2-B). Builds on pb_stageB.py (real case, V2-accepted).

Weight (ADDENDUM_PB2_B 2).  With x = p^-2s, z = e^{i phi_p}, D_z = (1 - z^2 x)(1 - p z^2 x):
  l_p(0) = z (1 - x)(1 - p x) / D_z,   l_p(r) = (1 - eps z^2 x - z x (p + 1 - eps - p x)) / D_z,  eps = (-r/p)   (r != 0 mod p),
  from the Hecke relation r3(p^2 n) = (p + 1 - (-n/p)) r3(n) - p r3(n/p^2) summed along the chains p^j m (PB/HECKE.md).
  For z = -1 this is the real weight of pb_stageB.py.  dl/dphi = i z dl/dz.
Small-t side.  Psi_a = sum_nodes w_k Phi_a(t_k), Phi_a(t) = th3(1 + 2a/q + i t)^3, cached once for sigma0 (independent of phi);
  Psi_{q-a} = conj(Psi_a) for real s (theta_3(-conj tau) = conj theta_3(tau), period 2), so only a <= (q-1)/2 is computed.
Usage:
  python -I pb2_stageB.py controls <out.json>                          C-chain, C-fourier, C-direct, C-mut, C-conj, C-t0, C-pos, C-false
  python -I pb2_stageB.py table <T> <sigma0> <dir> [--jobs=k] [--t0=..] [--gl=..] [--lo=a --hi=b]   Psi table in chunks (resumable)
  python -I pb2_stageB.py cert <T> <sigma0> <dir> <start.json> <out.json>   Newton polish + 2D Krawczyk (and winding cross-check)
Options --prec (default 128).
"""
import sys, os, json, time, math
from flint import arb, acb, ctx

ctx.prec = int(next((a.split("=")[1] for a in sys.argv if a.startswith("--prec=")), 128))
OPT = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
ARGV = [a for a in sys.argv[1:] if not a.startswith("--")]
PI = arb.pi(); I = acb(0, 1)
MUTANT = os.environ.get("PB2_MUTANT", "")   # "realD" (D without z^2) or "conj" (z -> conj z): both must fail C-direct


def leg(a, p):
    a %= p
    return 0 if a == 0 else (1 if pow(a, (p - 1) // 2, p) == 1 else -1)


def amax(a, b):
    a, b = a.upper(), b.upper()
    return a if a > b else b


def amax_list(xs):
    m = arb(0)
    for x in xs: m = amax(m, x)
    return m


def prod(xs):
    q = 1
    for p in xs: q *= p
    return q


# ---------- coefficients b(n) = (-1)^n r3(n), exact integers ----------
B_CODE = """
import sys, math, numpy as np
from array import array
N = int(sys.argv[1]); m = math.isqrt(N)
sq = [k * k for k in range(0, m + 1)]
r2 = np.zeros(N + 1, dtype=np.int64)
for i, x in enumerate(sq):
    for j, y in enumerate(sq):
        if x + y > N: break
        r2[x + y] += (1 if i == 0 else 2) * (1 if j == 0 else 2)
r3 = r2.copy()
for x in sq[1:]:
    r3[x:] += 2 * r2[:N + 1 - x]
array("q", r3.tolist()).tofile(open(sys.argv[2], "wb"))
"""


def b_table(N):
    """b(n) = (-1)^n r3(n), exact integers by convolution over the squares (int64), as pb_stageB.py's r3_table. The convolution
    runs in a plain python3 with numpy (the Arb venv has none); the integers come back through a binary file."""
    import subprocess, tempfile
    from array import array
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "r3.bin")
        subprocess.run([os.environ.get("NUMPY_PYTHON", "python3"), "-I", "-c", B_CODE, str(N), path], check=True)
        r3 = array("q"); r3.fromfile(open(path, "rb"), N + 1)
    out = [v if n % 2 == 0 else -v for n, v in enumerate(r3)]
    assert out[0] == 1 and out[1] == -6 and out[2] == 12 and out[3] == -8 and out[7] == 0
    return out


# ---------- the complex Hecke weight ----------
def local(p, s, phi, deriv=False):
    """l_p(r) for r mod p (or dl_p/dphi_p if deriv), and its DFT lhat_p(b) = (1/p) sum_r l_p(r) e(-br/p)."""
    x = acb(p) ** (-2 * s)
    z = (I * acb(phi)).exp()
    zz = z.conjugate() if MUTANT == "conj" else z
    z2 = zz * zz
    if MUTANT == "realD":
        D, dD = (1 - x) * (1 - p * x), acb(0)
    else:
        D = (1 - z2 * x) * (1 - p * z2 * x)
        dD = -2 * (p + 1) * x * zz + 4 * p * x * x * z2 * zz
    l, dl = [], []
    for r in range(p):
        if r == 0:
            Nr = zz * (1 - x) * (1 - p * x); dN = (1 - x) * (1 - p * x)
        else:
            e = leg(-r, p)
            Nr = 1 - e * z2 * x - zz * x * (p + 1 - e - p * x)
            dN = -2 * e * zz * x - x * (p + 1 - e - p * x)
        l.append(Nr / D)
        dl.append(I * zz * (D * dN - Nr * dD) / (D * D) * (-1 if MUTANT == "conj" else 1))
    v = dl if deriv else l
    lh = [sum((v[r] * (-2 * PI * I * acb(bb * r) / p).exp() for r in range(p)), acb(0)) / p for bb in range(p)]
    return v, lh


class Weight:
    """W(n) = prod_p l_p(n mod p) (with l_p replaced by dl_p/dphi_p for p = dp), What(a) via CRT, Wmax, SAW."""

    def __init__(self, T, s, phis, dp=None):
        self.T = T; self.q = prod(T)
        self.L = {}
        for p, ph in zip(T, phis):
            v, lh = local(p, s, ph, deriv=(p == dp))
            self.L[p] = (v, lh, pow(self.q // p, -1, p))
        self.Wmax = arb(1); self.SAW = arb(1)
        for p in T:
            self.Wmax *= amax_list([abs(v) for v in self.L[p][0]])
            self.SAW *= sum((abs(v) for v in self.L[p][1]), arb(0)).upper()

    def W(self, n):
        v = acb(1)
        for p in self.T: v *= self.L[p][0][n % p]
        return v

    def What(self, a):
        v = acb(1)
        for p in self.T: v *= self.L[p][1][(a * self.L[p][2]) % p]
        return v


# ---------- quadrature nodes and a-priori bounds (as pb_stageB.py, NaCl) ----------
def setup(q, s, t0, GLn, U=None):
    sig = s.real.lower(); sigU = s.real.upper(); assert sig > arb(1.5)
    c = PI / (4 * q * q)
    U_exact = repr(float(U if U is not None else 160 * 4 * q * q / math.pi)); U = arb(U_exact); assert c * U >= 1
    RHO = arb(4); GL = [arb.legendre_p_root(GLn, k, weight=True) for k in range(GLn)]

    def Ebound(xx):
        a1 = (PI / (c * xx)).sqrt() / 2
        den = 1 - (-3 * c * xx).exp()
        if not den > 0: return a1
        a2 = (-c * xx).exp() / den
        return a2 if (a2.is_finite() and a2 < a1) else a1
    nodes = []; u1 = 1 / arb(t0); qerr_unit = arb(0); nseg = 0
    while u1 < U:
        u2 = min(u1 * 2, U); h = (u2 - u1) / 2; m = (u2 + u1) / 2
        for xk, wk in GL:
            u = m + h * xk
            nodes.append((1 / acb(u), h * wk * (-(s + 1) * acb(u).log()).exp()))
        rez = arb(u1) * arb("0.4375"); absz = arb(u2) * arb("1.28125")
        E = Ebound(rez)
        M = amax(rez ** (-sig - 1), rez ** (-sigU - 1)) * 8 * absz ** arb(1.5) * E ** 3
        qerr_unit += arb(64) / 15 * M * RHO ** (-2 * (GLn - 1)) / (RHO ** 2 - 1) * h
        u1 = u2; nseg += 1
    tail_u_unit = (arb(64) / c * (-c * U).exp()).upper()
    return nodes, qerr_unit.upper(), tail_u_unit, nseg, U_exact


def psi(a, q, nodes):
    acc = acb(0)
    for t, w in nodes:
        th = acb(0).modular_theta(1 + acb(2 * a) / q + I * t)
        acc += w * th[2] ** 3
    return acc


def _chunk(args):
    T, s_str, t0, GLn, lo, hi, path = args
    ctx.prec = int(OPT.get("prec", 128))
    q = prod(T); s = acb(arb(s_str))
    nodes = setup(q, s, t0, GLn)[0]
    t1 = time.time()
    with open(path + ".part", "w") as f:
        for a in range(lo, hi):
            v = psi(a, q, nodes)
            f.write(f"{a} {v.real.str(30, radius=True)} {v.imag.str(30, radius=True)}\n")
    os.replace(path + ".part", path)
    return hi - lo, time.time() - t1


def table(T, s_str, d, jobs, t0, GLn, lo, hi, chunk=20000):
    os.makedirs(d, exist_ok=True)
    q = prod(T); half = (q - 1) // 2
    hi = min(hi, half + 1)
    tasks = []
    for a0 in range(lo, hi, chunk):
        path = os.path.join(d, f"psi_{a0:08d}.txt")
        if not os.path.exists(path): tasks.append((T, s_str, t0, GLn, a0, min(a0 + chunk, hi), path))
    print(f"table: q={q}, a in [{lo},{hi}), {len(tasks)} chunks to do, jobs={jobs}", flush=True)
    import multiprocessing as mp
    # "fork" where available (Linux, as frozen); "spawn" on Windows, which has no fork (portability only, 2026-12-29)
    with mp.get_context("fork" if "fork" in mp.get_all_start_methods() else "spawn").Pool(jobs) as pool:
        for n, sec in pool.imap_unordered(_chunk, tasks):
            print(f"  chunk of {n} a: {sec:.0f}s ({sec / n * 1e3:.1f} ms per a)", flush=True)


def load_table(T, d):
    q = prod(T); half = (q - 1) // 2
    Psi = [None] * (half + 1)
    for fn in sorted(os.listdir(d)):
        if not (fn.startswith("psi_") and fn.endswith(".txt")): continue
        for line in open(os.path.join(d, fn)):
            a, rest = line.split(" ", 1)
            k = rest.index("]") + 1   # format: a [mid +/- rad] [mid +/- rad]
            Psi[int(a)] = acb(arb(rest[:k].strip()), arb(rest[k:].strip()))
    missing = [a for a in range(half + 1) if Psi[a] is None]
    assert not missing, f"table incomplete: {len(missing)} entries missing (first {missing[:3]})"
    return Psi


class Evaluator:
    """F_phi(sigma0) and dF/dphi_p from the cached Psi table; every bound recomputed from the weight at hand."""

    def __init__(self, T, s, t0, GLn, Psi=None, nodes_cache=None):
        self.T = T; self.q = prod(T); self.s = s; self.t0 = arb(t0)
        self.nodes, self.qerr_unit, self.tail_u_unit, self.nseg, self.U = setup(self.q, s, t0, GLn)
        self.Psi = Psi if Psi is not None else [psi(a, self.q, self.nodes) for a in range((self.q - 1) // 2 + 1)]
        sig = s.real.lower(); sigU = s.real.upper()
        self.N = int(220 / (math.pi * t0)) + 2
        b = b_table(self.N)
        self.D = {}   # direct side per residue class r = n mod q (phi-independent)
        for n in range(1, self.N + 1):
            if b[n] == 0: continue
            y = PI * n * self.t0
            v = b[n] * (PI * n) ** (-s) * acb(y).gamma_upper(s)
            r = n % self.q
            self.D[r] = self.D[r] + v if r in self.D else v
        e = (-PI * self.t0).exp(); ratio = e * (1 + arb(1) / self.N).sqrt()
        assert ratio < 1 and PI * self.N * self.t0 > 2 * (sigU - 1)
        self.tail_d_unit = (arb(108) / PI * amax(self.t0 ** (sig - 1), self.t0 ** (sigU - 1)) * arb(self.N + 1).sqrt()
                            * (-PI * self.t0 * self.N).exp() / (1 - ratio)).upper()
        self.scale = PI ** s * s.rgamma(); self.pole = self.t0 ** s / s

    def F(self, phis, dp=None, log=None):
        w = Weight(self.T, self.s, phis, dp)
        direct = acb(0)
        for r, v in self.D.items(): direct += w.W(r) * v
        small = w.What(0) * self.Psi[0]
        for a in range(1, len(self.Psi)):
            small += w.What(a) * self.Psi[a] + w.What(self.q - a) * self.Psi[a].conjugate()
        qerr = (w.SAW * self.qerr_unit).upper()
        tail = (w.Wmax * self.tail_d_unit + w.SAW * self.tail_u_unit).upper()
        lam = direct + small - w.W(0) * self.pole
        lam += acb(arb(0, (qerr + tail).upper()), arb(0, (qerr + tail).upper()))
        if log is not None:
            log.update({"QERR": qerr.str(5), "TAIL": tail.str(5), "Wmax": w.Wmax.str(6), "SAW": w.SAW.str(6)})
        return lam * self.scale


def krawczyk(ev, phis, i, j, r):
    """2D Krawczyk on (phi_i, phi_j) in [x0 - r, x0 + r]^2, others fixed. True = unique zero of F in the box."""
    T = ev.T
    F0 = ev.F(phis)
    J0 = [ev.F(phis, dp=T[i]), ev.F(phis, dp=T[j])]
    box = list(phis); box[i] = phis[i] + arb(0, r); box[j] = phis[j] + arb(0, r)
    JX = [ev.F(box, dp=T[i]), ev.F(box, dp=T[j])]
    det0 = J0[0].real * J0[1].imag - J0[1].real * J0[0].imag
    R = [[arb((J0[1].imag / det0).mid()), arb((-J0[1].real / det0).mid())],
         [arb((-J0[0].imag / det0).mid()), arb((J0[0].real / det0).mid())]]
    y = [-(R[k][0] * F0.real + R[k][1] * F0.imag) for k in range(2)]
    M = [[(1 if k == l else 0) - (R[k][0] * JX[l].real + R[k][1] * JX[l].imag) for l in range(2)] for k in range(2)]
    d = arb(0, r)
    K = [y[k] + M[k][0] * d + M[k][1] * d for k in range(2)]
    detX = JX[0].real * JX[1].imag - JX[1].real * JX[0].imag
    ok = bool(abs(K[0]).upper() < r and abs(K[1]).upper() < r)
    return ok, {"r": str(r), "F0_abs_upper": abs(F0).upper().str(5), "K": [abs(K[0]).upper().str(5), abs(K[1]).upper().str(5)],
                "detJ_box": detX.str(8, radius=True), "detJ_box_excludes_0": not detX.contains(0)}


def newton(ev, phis, i, j, it=8):
    ph = list(phis)
    for _ in range(it):
        F0 = ev.F(ph); a = ev.F(ph, dp=ev.T[i]); b = ev.F(ph, dp=ev.T[j])
        det = a.real * b.imag - b.real * a.imag
        dx = (b.imag * F0.real - b.real * F0.imag) / det
        dy = (-a.imag * F0.real + a.real * F0.imag) / det
        ph[i] = arb((ph[i] - dx).mid()); ph[j] = arb((ph[j] - dy).mid())
        if abs(F0).upper() < arb("1e-11"): break
    return ph


# ---------- controls ----------
def direct_sum(T, s, phis, Ndir):
    """sum_{n <= Ndir} b(n) chi(n) n^-s in Arb, and a rigorous tail bound 54/(sigma - 5/2) Ndir^(5/2 - sigma) (|b(n)| <= 54 n^(3/2))."""
    b = b_table(Ndir); zs = [(I * acb(ph)).exp() for ph in phis]
    acc = acb(0)
    for n in range(1, Ndir + 1):
        if b[n] == 0: continue
        v = acb(b[n]); m = n
        for p, z in zip(T, zs):
            while m % p == 0: v *= z; m //= p
        acc += v * acb(n) ** (-s)
    sig = s.real.lower(); assert sig > arb("2.5")
    return acc, (arb(54) / (sig - arb("2.5")) * arb(Ndir) ** (arb("2.5") - sig)).upper()


def controls(out):
    res = {"prec": ctx.prec, "mutant": MUTANT}
    # C-chain: identity of the local factor on the chains p^j m, from the Hecke relation alone (generating functions), exact
    # check at random complex points: sum_j A_j z^j w^j  ==  l(m) A_0 + l(0) sum_{j >= 1} A_j w^j, truncated at J with A_j from
    # the recursion, for A_0, A_1 = 1, 0 and 0, 1, eps = -1, 0, 1, p = 3, 5, 11.
    worst = arb(0)
    for p in (3, 5, 11):
        for eps in (-1, 1):
            for A0, B0 in ((1, 0), (0, 1)):
                s = acb(arb("3.7"), arb("1.3")); phi = arb("0.83"); z = (I * acb(phi)).exp(); w = acb(p) ** (-s)
                ev = []; od = []
                ev.append(acb(A0)); ev.append((p + 1 - eps) * ev[0]); od.append(acb(B0)); od.append((p + 1) * od[0])
                for k in range(1, 40): ev.append((p + 1) * ev[k] - p * ev[k - 1]); od.append((p + 1) * od[k] - p * od[k - 1])
                lhs = sum((ev[k] * (z * w) ** (2 * k) + od[k] * (z * w) ** (2 * k + 1) for k in range(40)), acb(0))
                r = next(rr for rr in range(1, p) if leg(-rr, p) == eps)   # r = m mod p, p does not divide m
                l, _ = local(p, s, phi)
                rhs = l[r] * ev[0] + l[0] * sum((ev[k] * w ** (2 * k) for k in range(1, 40)), acb(0)) \
                      + l[0] * sum((od[k] * w ** (2 * k + 1) for k in range(40)), acb(0))
                worst = amax(worst, abs(lhs - rhs))
    res["C-chain"] = {"max_abs_diff": worst.str(5), "ok": bool(worst < arb("1e-25"))}
    print("C-chain", res["C-chain"], flush=True)
    # C-fourier: W(n) from the CRT Fourier coefficients equals the direct product (complex angles)
    T = [3, 5, 11]; q = prod(T); s = acb(3); phis = [arb("0.37") * PI, arb("-0.61") * PI, arb("0.2") * PI]
    w = Weight(T, s, phis); worst = arb(0)
    for n in list(range(0, 40)) + [q + 1, 7 * q + 3]:
        v = sum((w.What(a) * (2 * PI * I * acb(a * n) / q).exp() for a in range(q)), acb(0))
        worst = amax(worst, abs(v - w.W(n)))
    res["C-fourier"] = {"max_abs_diff": worst.str(5), "ok": bool(worst < arb(2) ** (30 - ctx.prec))}
    print("C-fourier", res["C-fourier"], flush=True)
    # C-direct at s = 6 and s = 3.5 (T = {3, 5, 11}, generic complex angles), value and derivative in phi_3
    for s_str, Ndir in (("6", 3000), ("3.5", 40000)):
        s = acb(arb(s_str)); ev = Evaluator(T, s, 0.25, 30)
        val = ev.F(phis); dval = ev.F(phis, dp=3)
        ref, tail = direct_sum(T, s, phis, Ndir)
        # C-deriv: the analytic phi-derivative against a centred difference of the evaluator (midpoints; error O(h^2))
        h = arb("1e-8"); pp = list(phis); pm = list(phis); pp[0] += h; pm[0] -= h
        fd = (ev.F(pp) - ev.F(pm)) / (2 * h)
        dv = abs(val - ref).upper(); dd = abs((fd - dval).mid())
        res[f"C-direct s={s_str}"] = {"diff": dv.str(5), "tail": tail.str(5), "ok": bool(dv < tail)}
        res[f"C-deriv s={s_str}"] = {"diff_mid": dd.str(5), "ok": bool(dd < arb("1e-6"))}
        print(f"C-direct s={s_str}", res[f"C-direct s={s_str}"], "C-deriv", res[f"C-deriv s={s_str}"], flush=True)
    # C-t0: the value must not depend on the split point t0 (balls must overlap)
    s = acb(arb("1.70")); v1 = Evaluator(T, s, 1.0, 30).F(phis); v2 = Evaluator(T, s, 2.0 ** -6, 30).F(phis)
    res["C-t0"] = {"v_t0=1": [v1.real.str(12, radius=True), v1.imag.str(12, radius=True)],
                   "v_t0=2^-6": [v2.real.str(12, radius=True), v2.imag.str(12, radius=True)],
                   "ok": bool(v1.real.overlaps(v2.real) and v1.imag.overlaps(v2.imag) and abs(v1 - v2).upper() < arb("1e-8"))}
    print("C-t0", res["C-t0"], flush=True)
    # C-conj: Psi_{q-a} = conj(Psi_a) checked directly for 12 values of a on T* (the symmetry the table relies on)
    Ts = [3, 5, 11, 17, 29, 41]; qs = prod(Ts); nodes = setup(qs, acb(arb("1.855")), 2.0 ** -16, 8)[0][:40]
    worst = arb(0)
    for a in (1, 2, 7, 1000, 12345, 99991, 700001, 1111111, 1500000, 1667571, 1667572, 3):
        worst = amax(worst, abs(psi(qs - a, qs, nodes) - psi(a, qs, nodes).conjugate()))
    res["C-conj"] = {"max_abs_diff": worst.str(5), "ok": bool(worst < arb("1e-20"))}
    print("C-conj", res["C-conj"], flush=True)
    # C-pos: end-to-end certificate on a small case: T = {3, 5, 11}, sigma = 1.70, phi_11 = 2.67 fixed, from a coarse grid
    s = acb(arb("1.70")); ev = Evaluator(T, s, 0.25, 30)
    best = None
    for k3 in range(-6, 7):
        for k5 in range(-6, 7):
            ph = [arb(k3) / 2, arb(k5) / 2, arb("2.67")]
            v = abs(ev.F(ph)).upper()
            if best is None or v < best[0]: best = (v, ph)
    ph = newton(ev, best[1], 0, 1, 14)
    ok, info = krawczyk(ev, ph, 0, 1, arb("1e-6"))
    res["C-pos"] = {"phi": [x.str(12) for x in ph], "ok": ok, **info}
    print("C-pos", res["C-pos"], flush=True)
    # C-false: the same Krawczyk test centred 0.05 rad away from the zero (box of radius 1e-3 that does not contain it) must fail
    phf = list(ph); phf[0] = ph[0] + arb("0.05")
    okf, infof = krawczyk(ev, phf, 0, 1, arb("1e-3"))
    res["C-false"] = {"certified": okf, "ok": not okf, **infof}
    print("C-false", res["C-false"], flush=True)
    json.dump(res, open(out, "w"), indent=1)
    allok = all(v["ok"] for k, v in res.items() if isinstance(v, dict))
    print("ALL CONTROLS OK" if allok else "A CONTROL FAILED", flush=True)
    return allok


def main():
    mode = ARGV[0]
    if mode == "controls":
        sys.exit(0 if controls(ARGV[1]) else 1)
    T = [int(p) for p in ARGV[1].split(",")]; s_str = ARGV[2]; d = ARGV[3]
    t0 = float(eval(OPT.get("t0", "2**-16"), {})); GLn = int(OPT.get("gl", 22))
    if mode == "table":
        table(T, s_str, d, int(OPT.get("jobs", 1)), t0, GLn, int(OPT.get("lo", 0)), int(OPT.get("hi", 10 ** 12)))
        return
    if mode == "cert":
        start = json.load(open(ARGV[4])); out = ARGV[5]
        s = acb(arb(s_str)); t1 = time.time()
        Psi = load_table(T, d)
        ev = Evaluator(T, s, t0, GLn, Psi=Psi)
        print(f"loaded table and direct side in {time.time() - t1:.0f}s; N = {ev.N}, segments = {ev.nseg}", flush=True)
        phis = [arb(x) for x in start["phis"]]; i, j = start["pair"]
        res = {"T": T, "sigma0": s_str, "t0": t0, "GLn": GLn, "U": ev.U, "N": ev.N, "segments": ev.nseg, "pair": [T[i], T[j]],
               "start": start}
        log = {}; F0 = ev.F(phis, log=log)
        res["F_start"] = [F0.real.str(10, radius=True), F0.imag.str(10, radius=True)]; res["bounds_start"] = log
        print("F at start", res["F_start"], log, flush=True)
        ph = newton(ev, phis, i, j)
        res["phis_center"] = [x.str(25) for x in ph]
        res["krawczyk"] = []
        for r in ("1e-6", "1e-5", "1e-4"):
            ok, info = krawczyk(ev, ph, i, j, arb(r)); res["krawczyk"].append({"ok": ok, **info})
            print("Krawczyk", ok, info, flush=True)
            if ok: break
        res["certified"] = any(k["ok"] for k in res["krawczyk"])
        res["seconds"] = round(time.time() - t1)
        json.dump(res, open(out, "w"), indent=1)
        print("CERTIFIED" if res["certified"] else "NOT CERTIFIED", flush=True)


if __name__ == "__main__":
    main()
