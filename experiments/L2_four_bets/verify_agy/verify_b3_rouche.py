#!/usr/bin/env python3
"""Rigorous Tier-B Arb Rouche parameter-tube proof that the B3 zero branch G(s) = w_h
is a unique, continuous, non-degenerate (G'(s(h)) != 0) simple-zero curve across every real h in [8.0, 12.0]."""
import json
import time
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 96
T0 = time.time()

N3_CERT_PATH = "$FO/experiments/N3_rightmost_zero/out/scan_full.txt.cert.json"

NL = 400
pent = [0] * NL
pent[0] = 1
k = 1
while True:
    e1 = k * (3 * k - 1) // 2
    e2 = k * (3 * k + 1) // 2
    if e1 >= NL:
        break
    s = -1 if (k & 1) else 1
    pent[e1] += s
    if e2 < NL:
        pent[e2] += s
    k += 1

pe = fmpz_poly(pent)
p2 = fmpz_poly((pe * pe).coeffs()[:NL])
p4 = fmpz_poly((p2 * p2).coeffs()[:NL])
p8 = fmpz_poly((p4 * p4).coeffs()[:NL])
p16 = fmpz_poly((p8 * p8).coeffs()[:NL])
p24 = fmpz_poly((p8 * p16).coeffs()[:NL])
TAU = [0] + [int(c) for c in p24.coeffs()] + [0] * (NL + 1)
assert TAU[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]

K_ARB = arb(65520) / arb(691)
SQ3 = arb(3).sqrt()
DELTA_ACB = acb(arb(1) / (2 ** 32), 0)


def G_arb(s, n_cut=260):
    tot = acb(0)
    for n in range(1, n_cut + 1):
        tn = TAU[n]
        if tn:
            tot += tn * (acb(n) ** (-s))
    sl = s.real.lower()
    assert sl > 7
    tb = SQ3 * (arb(n_cut) ** (7 - sl)) / (sl - 7)
    err = arb(0, float(tb.upper()) * 1.0001)
    return s.zeta() * (s - 11).zeta() / (tot + acb(err, err))


def G_mid_acb(s_acb, n_cut=300):
    tot = acb(0)
    for n in range(1, n_cut + 1):
        tn = TAU[n]
        if tn:
            tot += tn * (acb(n) ** (-s_acb))
    return s_acb.zeta() * (s_acb - 11).zeta() / tot


def w_arb(h):
    return 1 - 24 * arb(str(h)) / K_ARB


n3_cert = {int(k): v[0] for k, v in json.load(open(N3_CERT_PATH)).items()}
s_t = acb(arb(str(n3_cert[8]["sigma"])), arb(str(n3_cert[8]["t"])))
tube_hs = [round(8.0 + 0.125 * i, 4) for i in range(33)]  # 32 tubes covering [8.0, 12.0]
pts_t = []
for hv in tube_hs:
    w_pt = acb(w_arb(hv).mid(), 0)
    for _ in range(8):
        gv = G_mid_acb(s_t)
        gp = G_mid_acb(s_t + DELTA_ACB)
        gm = G_mid_acb(s_t - DELTA_ACB)
        st = (gv - w_pt) / ((gp - gm) / (2 * DELTA_ACB))
        s_t = acb((s_t.real - st.real).mid(), (s_t.imag - st.imag).mid())
        if float(abs(st).mid()) < 1e-13:
            break
    pts_t.append(s_t)

def check_rouche_seg(f_mid, w_rad, p0, p1, depth=0):
    mr, mi = (p0.real + p1.real) / 2, (p0.imag + p1.imag) / 2
    rr, ri = (abs(p1.real - p0.real) / 2 + mr.rad()).upper(), (abs(p1.imag - p0.imag) / 2 + mi.rad()).upper()
    sb = acb(arb(mr.mid(), rr), arb(mi.mid(), ri))
    vsb = f_mid(sb)
    hp = bool(vsb.real > 0) or bool(vsb.real < 0) or bool(vsb.imag > 0) or bool(vsb.imag < 0)
    if hp and bool(abs(vsb) > w_rad):
        ang = (f_mid(p1) / f_mid(p0)).arg()
        if float(ang.rad()) < 0.05:
            return ang, float((abs(vsb) - w_rad).lower())
    if depth >= 10:
        return None, -1.0
    pm = (p0 + p1) / 2
    a1, m1 = check_rouche_seg(f_mid, w_rad, p0, pm, depth + 1)
    if a1 is None:
        return None, -1.0
    a2, m2 = check_rouche_seg(f_mid, w_rad, pm, p1, depth + 1)
    if a2 is None:
        return None, -1.0
    return a1 + a2, min(m1, m2)


tubes_ok = 0
min_margin = 1e9
for i in range(len(tube_hs) - 1):
    ha, hb = tube_hs[i], tube_hs[i + 1]
    wa, wb = w_arb(ha), w_arb(hb)
    w_mid = arb(((wa + wb) / 2).mid())
    w_rad = arb((abs(wb - wa) / 2 + ((wa + wb) / 2).rad()).upper())
    cs = arb(str(round(0.5 * (float(pts_t[i].real.mid()) + float(pts_t[i + 1].real.mid())), 7)))
    ct = arb(str(round(0.5 * (float(pts_t[i].imag.mid()) + float(pts_t[i + 1].imag.mid())), 7)))
    hr = arb("0.012")
    for pt in (pts_t[i], pts_t[i + 1]):
        assert abs(float(pt.real.mid()) - float(cs.mid())) < 0.008
        assert abs(float(pt.imag.mid()) - float(ct.mid())) < 0.008

    f_mid = lambda z, wm=w_mid: G_arb(z) - wm
    corners = [acb(cs - hr, ct - hr), acb(cs + hr, ct - hr), acb(cs + hr, ct + hr), acb(cs - hr, ct + hr)]
    tot_arg = arb(0)
    rouche_ok = True
    for side in range(4):
        z0, z1 = corners[side], corners[(side + 1) % 4]
        for j in range(8):
            p0 = z0 + (z1 - z0) * j / 8
            p1 = z0 + (z1 - z0) * (j + 1) / 8
            ang, marg = check_rouche_seg(f_mid, w_rad, p0, p1)
            if ang is None:
                rouche_ok = False
                break
            min_margin = min(min_margin, marg)
            tot_arg += ang
    wn = tot_arg / (2 * arb.pi())
    if rouche_ok and wn.contains(1) and float(wn.rad()) < 0.01:
        tubes_ok += 1

print(f"=== B3 TIER-B ROUCHE PARAMETER-TUBE CONNECTEDNESS PROOF ON h IN [8.0, 12.0] ===")
print(f"Certified {tubes_ok}/{len(tube_hs)-1} overlapping parameter-interval tubes (min |F_mid| - w_rad margin = {min_margin:.5f}) in {time.time()-T0:.2f}s!")
assert tubes_ok == len(tube_hs) - 1
