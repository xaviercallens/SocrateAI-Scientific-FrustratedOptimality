"""Positive controls for T1 / Lemma B: certified zeros (Arb argument principle) of
    D(s) = A_k zeta(s) zeta(s-k+1) + c L(g, s)      in Re s > k,
where theta = E_k + c g, g the normalized Hecke eigenform spanning S_k (k = 12: Delta;
k = 16: Delta*E_4).  D(s) = sum N_{2n} n^{-s} = 2^s Z_L(s).
Run:  taskset -c 2,3 /mnt/data/xdev-cache/venv-arb/bin/python -I certify_zeros.py

Case 1 (Leech, k = 12, c = -65520/691): re-certify the first zeros listed in
  ../../F1_leech_zeros/zeros_1000.json with code written independently of F1.
Case 2 (k = 16, N_2 = 0, i.e. theta = E_16 - A_16 Delta E_4): this is the theta series of any
  extremal even unimodular lattice of rank 32 (dim M_16 = 2 fixes theta from N_0 = 1, N_2 = 0).
  Existence of such lattices is asserted in the literature (not verified here).  Zeros are
  located by a floating-point scan [Tier X] and then certified [Tier B].
Case 3 (negative control for the certifier): a box placed where there is no zero must give
  winding 0 (or fail), never 1.

Rigour: zeta by Arb's acb.zeta; L(g,s) = sum_{n<=N} a(n) n^-s + tail ball, with Deligne
|a(n)| <= d(n) n^{(k-1)/2} <= 2 n^{k/2} (d(n) <= 2 sqrt n), so for Re s >= sm > k/2+1:
|tail| <= 2 N^{k/2+1-sm}/(sm-k/2-1).  Argument principle: each boundary segment is covered by
a ball; if the Arb enclosure of D on the ball excludes 0, the argument changes by less than pi
on it, so the principal Arg of D(b)/D(a) is the true change.
"""
import sys, os, json
from flint import arb, acb, ctx, fmpq

HERE = os.path.dirname(os.path.abspath(__file__))
ctx.prec = 200
NMAX = 400

def qexp_delta(N):
    # Delta = q prod (1-q^n)^24 ; coefficients a[1..N]
    P = [0] * (N + 1); P[0] = 1
    for n in range(1, N + 1):
        for _ in range(24):
            for m in range(N, n - 1, -1):
                P[m] -= P[m - n]
    return [0] + P[:N]          # shift by q

def qexp_e4(N):
    def s3(n): return sum(d ** 3 for d in range(1, n + 1) if n % d == 0)
    return [1] + [240 * s3(n) for n in range(1, N + 1)]

def mul(a, b, N):
    return [sum(a[i] * b[n - i] for i in range(n + 1)) for n in range(N + 1)]

DELTA = qexp_delta(NMAX)
assert DELTA[1:6] == [1, -24, 252, -1472, 4830]
DE4 = mul(DELTA, qexp_e4(NMAX), NMAX)
assert DE4[1] == 1

class Model:
    def __init__(self, k, c, coeffs, N):
        self.k, self.N, self.coeffs = k, N, coeffs
        B = fmpq.bernoulli(k); A = fmpq(-2 * k) / B
        self.A = arb(A.p) / arb(A.q); self.c = arb(c.p) / arb(c.q)
    def D(self, s, sm):
        k, N = self.k, self.N
        e = arb(k) / 2 + 1
        assert bool(sm > e)
        tail = 2 * arb(N) ** (e - sm) / (sm - e)
        L = sum((self.coeffs[n] * acb(n) ** (-s) for n in range(1, N + 1)), acb(0))
        L += acb(arb(0, tail), arb(0, tail))
        return self.A * s.zeta() * (s - (k - 1)).zeta() + self.c * L

def ball(z, rad):
    return acb(arb(z.real, rad), arb(z.imag, rad))

def winding(M, s0, h, K):
    sm = arb(s0.real - 1.1 * h)
    assert s0.real - 1.1 * h > M.k
    cs = [s0 + complex(-h, -h), s0 + complex(h, -h), s0 + complex(h, h), s0 + complex(-h, h)]
    tot = arb(0)
    for j in range(4):
        p, q = cs[j], cs[(j + 1) % 4]
        for i in range(K):
            a = p + (q - p) * i / K; b = p + (q - p) * (i + 1) / K
            if M.D(ball((a + b) / 2, abs(b - a) / 2 * 1.001), sm).contains(0):
                return None
            tot += (M.D(acb(b.real, b.imag), sm) / M.D(acb(a.real, a.imag), sm)).arg()
    return tot / (2 * arb.pi())

def certify(M, s0, label):
    for h, K in ((1e-2, 32), (1e-3, 32), (1e-4, 64)):
        if s0.real - 1.1 * h <= M.k: continue
        w = winding(M, s0, h, K)
        if w is not None:
            one = bool(w > 0.5) and bool(w < 1.5)
            zero = bool(w > -0.5) and bool(w < 0.5)
            print(f"  [{label}] box centre {s0.real:.10f}+{s0.imag:.10f}i half-side {h:g}: winding {w.str(6)}"
                  f" -> {'ONE ZERO, Re s > %.5f' % (s0.real - h) if one else ('no zero' if zero else 'undecided')}", flush=True)
            return {"centre": [s0.real, s0.imag], "half_side": h, "winding": w.str(10),
                    "one_zero": one, "no_zero": zero, "re_lower": s0.real - h}
    print(f"  [{label}] {s0}: certification failed (0 in some segment enclosure)")
    return {"centre": [s0.real, s0.imag], "failed": True}

def fD(M, s, N=150):  # Tier X float evaluation via arb at low precision, returned as complex
    v = M.D(acb(s.real, s.imag), arb(s.real))
    return complex(float(v.real.mid()), float(v.imag.mid()))

def newton(M, s):
    for _ in range(40):
        f = fD(M, s); hh = 1e-7
        df = (fD(M, s + hh) - fD(M, s - hh)) / (2 * hh)
        ds = f / df; s -= ds
        if abs(ds) < 1e-13: break
    return s

out = {}
# ---------- Case 1: Leech
leech = Model(12, fmpq(-65520, 691), DELTA, 300)
zs = json.load(open(os.path.join(HERE, "..", "..", "F1_leech_zeros", "zeros_1000.json")))
print("Case 1: Leech (k = 12), first 4 zeros of zeros_1000.json")
out["leech"] = [certify(leech, complex(float(z["re"]), float(z["im"])), "Leech") for z in zs[:4]]

# ---------- Case 2: k = 16, N_2 = 0
A16 = fmpq(-32) / fmpq.bernoulli(16)
r32 = Model(16, fmpq(0) - A16, DE4, 300)
print("Case 2: theta = E_16 - A_16 Delta E_4 (extremal rank 32), scan [Tier X] then certify")
ctx.prec = 53
best = []
for i in range(1, 25):
    sig = 16.0 + 0.04 * i
    for j in range(1, 241):
        t = 0.25 * j
        best.append((abs(fD(r32, complex(sig, t))), sig, t))
best.sort()
cands = []
for v, sig, t in best[:60]:
    s = newton(r32, complex(sig, t))
    if s.real > 16.02 and 0 < s.imag < 61 and abs(fD(r32, s)) < 1e-8 and all(abs(s - u) > 1e-4 for u in cands):
        cands.append(s)
cands.sort(key=lambda z: z.imag)
print("  Tier X candidate zeros (Re > 16):", [f"{z.real:.8f}+{z.imag:.8f}i" for z in cands])
ctx.prec = 200
out["rank32_extremal"] = [certify(r32, s, "k16,N2=0") for s in cands[:6]]

# ---------- Case 3: negative control for the certifier
print("Case 3: negative control (boxes with no zero)")
neg = [certify(leech, complex(13.5, 30.0), "Leech, sigma=13.5 (beyond the certified upper bound 13.412)"),
       certify(r32, complex(17.5, 10.0), "k16 box at 17.5+10i")]
out["negative"] = neg
okpos = all(b.get("one_zero") for b in out["leech"]) and len(out["rank32_extremal"]) > 0 and all(b.get("one_zero") for b in out["rank32_extremal"])
okneg = all(b.get("no_zero") for b in neg)
print("POSITIVE CONTROL:", "PASS" if okpos else "FAIL", "| NEGATIVE CONTROL:", "PASS" if okneg else "FAIL")
json.dump(out, open(os.path.join(HERE, "certify_zeros.json"), "w"), indent=1)
sys.exit(0 if (okpos and okneg) else 1)
