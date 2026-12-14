"""Iteration 6 [Tier X]: support-function (convex hull) equation for all h, floats only.
D_sigma(phi) = H_sigma(phi) - Re(e^{-i phi} w),  H_sigma(phi) = sum_p max_theta Re(e^{-i phi} l_p(p^-sigma e^{i theta})).
w outside the convex hull of the torus image  <=>  min_phi D < 0.  sigma_hull(h) := root of min_phi D_sigma(phi) = 0.
Primes < PCUT (default 60; first run used 200, see it6_hullX_run1_partial.txt): 1-D maximisation; primes >= PCUT: m_p - (1 + cos phi) c_{p,2} p^{-2 sigma} (second order), summed to 20000.
"""
import json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1lib import *
PCUT = int(os.environ.get('H1_PCUT', '60'))
PX = [p for p in PRIMES if p < PCUT]
PT = [p for p in PRIMES if p >= PCUT]
GR = (math.sqrt(5) - 1) / 2

def golden_max(f, a, b, it=26):
    c = b - GR * (b - a); d = a + GR * (b - a); fc, fd = f(c), f(d)
    for _ in range(it):
        if fc > fd: b, d, fd = d, c, fc; c = b - GR * (b - a); fc = f(c)
        else: a, c, fc = c, d, fd; d = a + GR * (b - a); fd = f(d)
    x = 0.5 * (a + b); return x, f(x)

def Hp_float(p, sf, phi):
    e = cmath.exp(-1j * phi)
    f = lambda th: (e * lf(p, sf, th)).real
    n = 24; best = max(range(n), key=lambda i: f(2 * math.pi * i / n))
    t0 = 2 * math.pi * best / n
    return golden_max(f, t0 - 2 * math.pi / n, t0 + 2 * math.pi / n)

def prep(sf):
    S = S_float(sf)
    mp = sum(float(m_p(p, sf).mid()) for p in PX)
    T2 = 0.0
    for p in PT:
        tp = TAU[p]; c2 = (1 + float(p) ** 22 - (tp * tp - 2 * float(p) ** 11)) / 2
        T2 += c2 * float(p) ** (-2 * sf)
    return S - mp, T2

def D_float(sf, phi, w, pre):
    T, T2 = pre
    H = sum(Hp_float(p, sf, phi)[1] for p in PX) + T - (1 + math.cos(phi)) * T2
    return H - (cmath.exp(-1j * phi) * w).real

def minD(sf, w, phi_hint=None):
    pre = prep(sf)
    f = lambda ph: -D_float(sf, ph, w, pre)
    if phi_hint is None:
        a0 = cmath.phase(w) if w != 0 else 0.0
        n = 12; cand = [a0 - 0.6 + 1.2 * i / n for i in range(n + 1)]
        phi_hint = max(cand, key=f); wdt = 0.1
    else: wdt = 0.05
    ph, v = golden_max(f, phi_hint - wdt, phi_hint + wdt, it=22)
    return -v, ph

def hull_root(h, c=None, hi0=None):
    c = c_of(h) if c is None else c
    w = complex(-math.log(abs(c)), 0.0 if c < 0 else math.pi)
    lo, hi = 12.0008, (13.5 if hi0 is None else hi0)
    d0, ph = minD(hi, w)
    assert d0 < 0
    dlo, phl = minD(lo, w)
    if dlo < 0: return None, None, w
    hint = None
    for i in range(30):
        m = 0.5 * (lo + hi)
        d, ph = minD(m, w, hint if (hi - lo) < 0.02 else None)
        if (hi - lo) < 0.02: hint = ph
        if d > 0: lo = m
        else: hi = m
    return 0.5 * (lo + hi), ph, w

if __name__ == "__main__":
    t0 = time.time(); rows = []
    DISK = {r["h"]: float(r["sigma_disk_up"]) for r in json.load(open("it2_disk.json"))["rows"]}
    if PCUT == 60:
        rows += [dict(h=2, c=float(c_of(2)), w=[-math.log(674/1365), 0.0], sigma_hull_X=12.569074759, phi_opt=0.0),
                 dict(h=3, c=float(c_of(3)), w=[-math.log(219/910), 0.0], sigma_hull_X=12.194126804, phi_opt=0.0)]
    for h in HVALS:
        if h == 0:
            # control: w = 0 is never outside the hull by this criterion (D >= 0 since H >= 0): the argument must NOT exclude Leech
            d, ph = minD(12.8, 0j); d2, _ = minD(13.4, 0j)
            print(f"h=0 control: min_phi D at 12.8 = {d:.6f}, at 13.4 = {d2:.6f} (>0: hull criterion does not exclude Leech, as required)")
            assert d > 0 and d2 > 0
            continue
        if h in (2, 3) and PCUT == 60:
            continue      # computed in run 1 (PCUT = 200): 12.569074759 and 12.194126804; merged below
        s, ph, w = hull_root(h, hi0=DISK[h] + 1e-3)
        rows.append(dict(h=h, c=float(c_of(h)), w=[w.real, w.imag], sigma_hull_X=s, phi_opt=ph))
        print(f"h={h:2d} c={float(c_of(h)):+9.5f} sigma_hull [X] = {s:.9f}  phi* = {ph:+.6f} (arg w = {cmath.phase(w):+.6f})  [{time.time()-t0:.0f}s]", flush=True)
    json.dump(rows, open("it6_hullX.json", "w"), indent=1)
    big = [r for r in rows if r["h"] >= 4]
    print("ordering among h>=4 (decreasing sigma_hull):", [r["h"] for r in sorted(big, key=lambda r: -r["sigma_hull_X"])])
    print("min over h>=4 at h =", min(big, key=lambda r: r["sigma_hull_X"])["h"], "; max at h =", max(big, key=lambda r: r["sigma_hull_X"])["h"])
    print("overall least frustrated (smallest sigma_hull) at h =", min(rows, key=lambda r: r["sigma_hull_X"])["h"])
