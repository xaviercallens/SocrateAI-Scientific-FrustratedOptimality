"""F29 harmonic scanner (rules A and B: see PREREG.md): zeros of crystal-type Dirichlet series Z(s)=sum_v c(v)|v|^-2s over Z^3, c periodic and neutral.
Producer: Claude (Sonnet 5.5). Tier X (float, heuristic truncation). Usage: python3 harm.py <material> <t0> <t1> <out.json> [N]
Materials (c(v), v=(x,y,z) integers):
  nacl   (-1)^(x+y+z)                      control (octave 2/1 expected)
  col    (-1)^(x+y)                         columnar order
  tri3   cos(2 pi (x+y+z)/3)                three-state order
  pent   cos(2 pi (x+2y+3z)/5)              five-state order
  pent2  cos(2 pi (x+y+2z)/5)               five-state order, other direction
Rule (frozen in PREREG): n1 = smallest n with a(n)!=0; n2 = smallest n>n1 with sign a(n) != sign a(n1); T = 2 pi / log(n2/n1).
"""
import sys, json, numpy as np
MAT = {
 "nacl": lambda x, y, z: (-1.0) ** ((x + y + z) & 1),
 "col": lambda x, y, z: (-1.0) ** ((x + y) & 1),
 "tri3": lambda x, y, z: np.cos(2 * np.pi * ((x + y + z) % 3) / 3),
 "pent": lambda x, y, z: np.cos(2 * np.pi * ((x + 2 * y + 3 * z) % 5) / 5),
 "pent2": lambda x, y, z: np.cos(2 * np.pi * ((x + y + 2 * z) % 5) / 5),
}
def coefs(name, N):
    r = int(N ** 0.5) + 1; a = np.zeros(N + 1)
    ax = np.arange(-r, r + 1)
    X, Y = np.meshgrid(ax, ax, indexing="ij")
    for z in ax:
        n = X * X + Y * Y + z * z; m = (n > 0) & (n <= N)
        np.add.at(a, n[m], MAT[name](X[m], Y[m], z))
    return a
def layers(a):
    nz = [n for n in range(1, len(a)) if abs(a[n]) > 1e-9]
    n1 = nz[0]; n2 = next(n for n in nz if n > n1 and a[n] * a[n1] < 0)
    return n1, n2, float(a[n1]), float(a[n2])
def Z(a_n, ln, s):
    return np.sum(a_n * np.exp(-s * ln))
def Zd(a_n, ln, s):
    e = a_n * np.exp(-s * ln); return np.sum(e), -np.sum(e * ln)
def run(name, t0, t1, Ns=20000, Nr=200000):
    a = coefs(name, Nr); n1, n2, c1, c2 = layers(a)
    idx = np.nonzero(np.abs(a[1:Ns + 1]) > 1e-9)[0] + 1; ln = np.log(idx.astype(float)); an = a[idx]
    idr = np.nonzero(np.abs(a[1:]) > 1e-9)[0] + 1; lnr = np.log(idr.astype(float)); anr = a[idr]
    found = []
    ts = np.arange(max(t0, 0.5), t1, 0.04)  # scan grid
    for sg in np.arange(1.55, 2.26, 0.1):
        v = np.empty(len(ts))
        for i in range(0, len(ts), 400):
            tt = ts[i:i + 400][:, None]
            v[i:i + 400] = np.abs(np.sum(an * idx ** (-sg) * np.exp(-1j * tt * ln), axis=1))
        thr = 0.35 * np.median(v)
        for i in range(1, len(ts) - 1):
            if v[i] < v[i - 1] and v[i] < v[i + 1] and v[i] < thr:
                s = complex(sg, ts[i])
                for _ in range(40):
                    f, d = Zd(anr, lnr, s)
                    if d == 0: break
                    ds = f / d; s -= ds
                    if abs(ds) < 1e-12: break
                f, _ = Zd(anr, lnr, s)
                if abs(f) < 1e-6 and 1.5 < s.real < 2.6 and t0 <= s.imag < t1 and all(abs(s - z) > 1e-5 for z in found):
                    found.append(s)
    found.sort(key=lambda z: z.imag)
    return {"material": name, "n1": n1, "n2": n2, "a1": c1, "a2": c2, "T": float(2 * np.pi / np.log(n2 / n1)),
            "zeros": [[z.real, z.imag] for z in found]}
if __name__ == "__main__":
    r = run(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
    json.dump(r, open(sys.argv[4], "w")); print(r["material"], r["n1"], r["n2"], r["a1"], r["a2"], "T=%.4f" % r["T"], "zeros", len(r["zeros"]))
