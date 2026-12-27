#!/usr/bin/env python3
"""Independent vectorized NumPy fine-grid zero search (step = 0.0025 in sigma and t — 4x finer in each axis,
16x more cells than producer's 0.01 scan!) for h = 4 and h = 5 on the height-100 sub-window t in [1220, 1320]
(covering h=5's winner at t=1267.658) across [11.0, sigma_dom], comparing every zero found against producer's scan!"""
import math
import time
import numpy as np

T0 = time.time()
SCAN_PATH = "$FO/experiments/L2_four_bets/out/b8_scan_1000_2000.txt"

# 1. Independent tau(n) via direct product q * prod_{m=1}^N (1 - q^m)^24 up to N = 700
NT = 700
NE = 650
P = np.zeros(NT, dtype=np.object_)
P[0] = 1
for m in range(1, NT):
    for _ in range(24):
        P[m:] -= P[:-m]
TAU = np.zeros(NT + 1, dtype=np.float64)
for i in range(NT):
    TAU[i + 1] = float(P[i])
assert list(TAU[1:8]) == [1.0, -24.0, 252.0, -1472.0, 4830.0, -6048.0, -16744.0]

KW = 65520.0 / 691.0
B2K = [1.0 / 6.0, -1.0 / 30.0, 1.0 / 42.0, -1.0 / 30.0, 5.0 / 66.0, -691.0 / 2730.0, 7.0 / 6.0, -3617.0 / 510.0]

NZ = 45
ln_z = np.log(np.arange(1, NZ + 1, dtype=np.float64))
ln_t = np.log(np.arange(1, NT + 1, dtype=np.float64))
ln_e = np.log(np.arange(1, NE, dtype=np.float64))
ln_NE = np.log(float(NE))


def eval_G_grid(sigmas, ts):
    """Evaluate G(sigma + i t) on 2D mesh (len(ts), len(sigmas)) via vectorized matrix multiplications!"""
    # zeta(s)
    cis_z = np.exp(-1j * np.outer(ts, ln_z))  # (T, NZ)
    amp_z = np.exp(-np.outer(ln_z, sigmas))   # (NZ, S)
    Z1 = cis_z @ amp_z                        # (T, S)

    # L(Delta, s)
    nz_mask = TAU[1:] != 0
    ln_tnz = ln_t[nz_mask]
    tau_nz = TAU[1:][nz_mask]
    cis_l = np.exp(-1j * np.outer(ts, ln_tnz))
    amp_l = tau_nz[:, None] * np.exp(-np.outer(ln_tnz, sigmas))
    LD = cis_l @ amp_l

    # zeta(s - 11) via Euler-Maclaurin at N = NE
    us = sigmas - 11.0
    cis_e = np.exp(-1j * np.outer(ts, ln_e))
    amp_e = np.exp(-np.outer(ln_e, us))
    Z2 = cis_e @ amp_e

    U = us[None, :] + 1j * ts[:, None]
    NU = np.exp(-1j * ts[:, None] * ln_NE) * np.exp(-us[None, :] * ln_NE)
    Z2 = Z2 + 0.5 * NU + (NE * NU) / (U - 1.0)
    term = U * NU / float(NE)
    fact = 2.0
    inv_ne2 = 1.0 / (float(NE) * float(NE))
    for k_idx, bk in enumerate(B2K, start=1):
        Z2 = Z2 + (bk / fact) * term
        term = term * (U + (2.0 * k_idx - 1.0)) * (U + (2.0 * k_idx)) * inv_ne2
        fact *= (2.0 * k_idx + 1.0) * (2.0 * k_idx + 2.0)

    return (Z1 * Z2) / LD


def eval_G_point(s_c):
    g = eval_G_grid(np.array([s_c.real]), np.array([s_c.imag]))
    return complex(g[0, 0])


def run_subwindow_scan(T_MIN, T_MAX, STEP=0.0025):
    t_w = time.time()
    prod_zeros = {4: [], 5: []}
    for line in open(SCAN_PATH):
        parts = line.split()
        if parts and parts[0] == "Z":
            h = int(parts[1])
            if h in (4, 5):
                sg, tv = float(parts[2]), float(parts[3])
                if T_MIN <= tv <= T_MAX:
                    prod_zeros[h].append((sg, tv))

    sigmas = np.arange(11.0, 12.7325 + 1e-12, STEP)
    all_ts = np.arange(T_MIN, T_MAX + 1e-12, STEP)

    found_cells = {4: [], 5: []}
    max_phase = {4: 0.0, 5: 0.0}
    ws = {h: 1.0 - 24.0 * h / KW for h in (4, 5)}

    BATCH = 500
    prev_G = None
    t_prev = None
    for start in range(0, len(all_ts), BATCH):
        t_chunk = all_ts[start:start + BATCH]
        G_chunk = eval_G_grid(sigmas, t_chunk)
        if prev_G is not None:
            G_ext = np.vstack([prev_G[None, :], G_chunk])
            t_ext = np.concatenate([[t_prev], t_chunk])
        else:
            G_ext = G_chunk
            t_ext = t_chunk
        prev_G = G_chunk[-1]
        t_prev = t_chunk[-1]

        for h in (4, 5):
            ang = np.angle(G_ext - ws[h])
            d0 = np.angle(np.exp(1j * (ang[:-1, 1:] - ang[:-1, :-1])))
            d1 = np.angle(np.exp(1j * (ang[1:, 1:] - ang[:-1, 1:])))
            d2 = np.angle(np.exp(1j * (ang[1:, :-1] - ang[1:, 1:])))
            d3 = np.angle(np.exp(1j * (ang[:-1, :-1] - ang[1:, :-1])))
            mp_batch = float(max(np.max(np.abs(d0)), np.max(np.abs(d1)), np.max(np.abs(d2)), np.max(np.abs(d3))))
            if mp_batch > max_phase[h]:
                max_phase[h] = mp_batch
            wn = np.rint((d0 + d1 + d2 + d3) / (2.0 * np.pi)).astype(np.int32)
            rs, cs = np.nonzero(wn != 0)
            for r_i, c_i in zip(rs, cs):
                found_cells[h].append((float(sigmas[c_i] + 0.5 * STEP), float(t_ext[r_i] + 0.5 * STEP), int(wn[r_i, c_i])))

    print(f"=== INDEPENDENT 4x-FINER (step={STEP}) NUMPY SCAN ON [11.0, 12.7325] x [{T_MIN}, {T_MAX}] ({time.time()-t_w:.1f}s) ===")
    for h, sdom in [(4, 12.722003), (5, 12.607320)]:
        zeros = []
        wh = ws[h]
        for s0, t0, wn_v in found_cells[h]:
            if s0 > sdom + 0.01:
                continue
            z = complex(s0, t0)
            for _ in range(25):
                fz = eval_G_point(z) - wh
                if abs(fz) < 1e-12:
                    break
                dfz = (eval_G_point(z + 1e-6) - eval_G_point(z - 1e-6)) / 2e-6
                z -= fz / dfz
            if T_MIN <= z.imag <= T_MAX and 11.0 <= z.real <= sdom + 1e-5:
                if not any(abs(z.real - a) < 1e-6 and abs(z.imag - b) < 1e-6 for a, b in zeros):
                    zeros.append((z.real, z.imag))
        zeros.sort(key=lambda x: x[0], reverse=True)
        pz = sorted(prod_zeros[h], key=lambda x: x[0], reverse=True)
        missed_by_prod = [z for z in zeros if not any(abs(z[0] - a) < 1e-5 and abs(z[1] - b) < 1e-5 for a, b in pz)]
        missed_by_us = [z for z in pz if not any(abs(z[0] - a) < 1e-5 and abs(z[1] - b) < 1e-5 for a, b in zeros)]
        max_pos_diff = max(math.hypot(min( pz, key=lambda p: math.hypot(p[0]-z[0], p[1]-z[1]))[0]-z[0],
                                      min( pz, key=lambda p: math.hypot(p[0]-z[0], p[1]-z[1]))[1]-z[1]) for z in zeros)
        print(f"  h={h}: our 0.0025 scan found {len(zeros)} zeros (max_phase_step={max_phase[h]:.4f} rad) vs producer's {len(pz)} zeros (max_pos_diff={max_pos_diff:.2e}):")
        print(f"    Rightmost 3 in [{T_MIN}, {T_MAX}]: {[(round(a, 9), round(b, 9)) for a, b in zeros[:3]]}")
        print(f"    Missed by producer: {missed_by_prod} | Missed by us: {missed_by_us}")
        assert not missed_by_prod and not missed_by_us


run_subwindow_scan(1220.0, 1320.0, STEP=0.0025)

print(f"Completed 4x-finer NumPy sub-window scan in {time.time() - T0:.2f} s.")
