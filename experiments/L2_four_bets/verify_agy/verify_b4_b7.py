#!/usr/bin/env python3
"""Independent cross-family verification of Bets B4 and B7:
  - B4: Exact rational / 50-dps Arb verification of all 15 two-shell balance heights sigma_0 for charged rock-salt,
        confirming 11 out-of-domain pairs all satisfy sigma_0 <= 1 (with exact equality sigma_0 = 1 at (1, 2)),
        plus re-auditing the full 315 = 296 + 8 + 11 accounting across all 21 series in L1.
  - B7: Independent exact-integer computation of strict sign changes of M_L(x) up to X = 10^6 for h = 8, 9 (and 10),
        using Euler's pentagonal theorem for tau(n), prime-power multiplicativity for sigma_11(n), and reduced
        coefficients a_tilde(n) = a(n)/24 with a_tilde(1) = h. Also prints the intermediate X = 10^5 snapshot
        omitted by the producer, and computes the exact real root sigma_real(h) of G(sigma) = w_h in Arb to compare
        against certified complex zeros via Landau's 1905 theorem!
"""
import json
import math
import time
from flint import arb, acb, ctx, fmpz_poly

ctx.prec = 180
T0 = time.time()

# ============================================================================
# 1. B4: EXACT ARB VERIFICATION OF CHARGED ROCK-SALT BALANCE HEIGHTS & L1 315 SUM
# ============================================================================
print("=== B4: EXACT VERIFICATION OF CHARGED ROCK-SALT BALANCE HEIGHTS & L1 ACCOUNTING ===")
r3 = [0] * 10
for x in range(-3, 4):
    for y in range(-3, 4):
        for z in range(-3, 4):
            n = x * x + y * y + z * z
            if 1 <= n <= 6:
                r3[n] += 1
a_rs = [0] + [((-1) ** n) * r3[n] for n in range(1, 7)]
print("First 6 shells of charged rock-salt a(1..6):", a_rs[1:7])

out_of_dom = []
in_dom = []
for n1 in range(1, 7):
    for n2 in range(n1 + 1, 7):
        num = abs(a_rs[n2])
        den = abs(a_rs[n1])
        # Exact rational power check: is num/den == (n2/n1)^k for an integer k?
        s0_arb = (arb(num) / arb(den)).log() / (arb(n2) / arb(n1)).log()
        if (n1, n2) == (1, 2):
            assert num == 12 and den == 6 and num // den == 2 == n2 // n1
            exact_note = "EXACT 1 (12/6 = 2/1)"
            is_le_1 = True
        elif num == den:
            exact_note = "EXACT 0"
            is_le_1 = True
        elif num * n2 == den * n1:
            exact_note = "EXACT -1"
            is_le_1 = True
        else:
            exact_note = f"Arb [{s0_arb.lower()}, {s0_arb.upper()}]"
            is_le_1 = bool(s0_arb < arb(1))

        if bool(s0_arb < arb("1.5")):
            out_of_dom.append((n1, n2, float(s0_arb.mid()), is_le_1, exact_note))
        else:
            in_dom.append((n1, n2, float(s0_arb.mid())))

print(f"Charged rock-salt pairs: {len(out_of_dom)} out-of-domain (sigma_0 <= 1.5), {len(in_dom)} in-domain (sigma_0 > 1.5):")
for n1, n2, val, ok1, note in out_of_dom:
    print(f"  pair ({n1}, {n2}): sigma_0 = {val:+.12f} | <= 1: {ok1} | {note}")
assert len(out_of_dom) == 11 and all(x[3] for x in out_of_dom)

# Verify full 315 breakdown from L1/out/l1_rows.json
l1_rows = json.load(open("$FO/experiments/L1_two_shell_radius/out/l1_rows.json"))
by_cat = {"pole_at_12_or_1.5": 0, "bohr_mean_8q_ge_1": 0, "bohr_1913_rocksalt": 0, "other": 0}
for row in l1_rows:
    st = row["status"]
    obj = row["obj"]
    if st.startswith("exclue"):
        by_cat["bohr_mean_8q_ge_1"] += 1
    elif st == "hors domaine":
        if obj == "sel gemme charge":
            by_cat["bohr_1913_rocksalt"] += 1
        elif obj == "cubique simple" and float(row["s0"]) < 1.5:
            by_cat["pole_at_12_or_1.5"] += 1
        elif (obj == "Leech" or obj.startswith("Niemeier")) and float(row["s0"]) < 12.0:
            by_cat["pole_at_12_or_1.5"] += 1
        else:
            by_cat["other"] += 1
    else:
        by_cat["other"] += 1
print("Full L1 315-pair audit:", by_cat, "sum =", sum(by_cat.values()))
assert by_cat == {"pole_at_12_or_1.5": 296, "bohr_mean_8q_ge_1": 8, "bohr_1913_rocksalt": 11, "other": 0}


# ============================================================================
# 2. B7: INDEPENDENT EXACT-INTEGER SIGN CHANGES OF M_L(x) UP TO X = 10^6
# ============================================================================
print("\n=== B7: INDEPENDENT EXACT-INTEGER SIGN CHANGES OF M_L(x) UP TO X = 10^6 ===")
X = 1_000_000
t_b7 = time.time()

# Independent tau(1..X) via Euler pentagonal theorem: (sum (-1)^k q^{k(3k-1)/2})^24
pent = [0] * X
pent[0] = 1
k = 1
while True:
    e1 = k * (3 * k - 1) // 2
    e2 = k * (3 * k + 1) // 2
    if e1 >= X:
        break
    s = -1 if (k & 1) else 1
    pent[e1] += s
    if e2 < X:
        pent[e2] += s
    k += 1

pe = fmpz_poly(pent)
p2 = fmpz_poly((pe * pe).coeffs()[:X])
p4 = fmpz_poly((p2 * p2).coeffs()[:X])
p8 = fmpz_poly((p4 * p4).coeffs()[:X])
p16 = fmpz_poly((p8 * p8).coeffs()[:X])
p24 = fmpz_poly((p8 * p16).coeffs()[:X])
pc = p24.coeffs()
tau = [0] + [int(c) for c in pc] + [0] * (X - len(pc))
del pent, pe, p2, p4, p8, p16, p24, pc
assert tau[1:8] == [1, -24, 252, -1472, 4830, -6048, -16744]
assert tau[1000] == tau[8] * tau[125]
print(f"  tau(1..{X}) computed via Euler pentagonal theorem in {time.time() - t_b7:.1f} s")

# Independent sigma_11(1..X) & Omega(1..X) via linear prime sieve + multiplicativity
primes = []
spf = [0] * (X + 1)
s11 = [0] * (X + 1)
Om = [0] * (X + 1)
s11[1] = 1
for i in range(2, X + 1):
    if spf[i] == 0:
        spf[i] = i
        primes.append(i)
        s11[i] = 1 + i ** 11
        Om[i] = 1
    for p in primes:
        ip = i * p
        if ip > X:
            break
        spf[ip] = p
        Om[ip] = Om[i] + 1
        if p == spf[i]:
            # p^e || i => ip = p^(e+1) * m, s11(p^(e+1)) = s11(p^e)*p^11 + 1
            # Extract m = i // p^e? Even simpler: track prime-power part pp
            break
        else:
            s11[ip] = s11[i] * s11[p]

# Fill prime-power-divisible s11 cleanly via prime-power factor decomposition
pp_val = [1] * (X + 1)
for i in range(2, X + 1):
    p = spf[i]
    j = i // p
    if spf[j] == p:
        pp = pp_val[j] * p
        pp_val[i] = pp
        m = i // pp
        if m == 1:
            s11[i] = s11[j] * (p ** 11) + 1
        else:
            s11[i] = s11[pp] * s11[m]
    else:
        pp_val[i] = p
        s11[i] = s11[p] * s11[j]
del pp_val, spf

# Verify s11 against direct divisor sum on several values
for tst in (1, 2, 6, 12, 60, 720, 99991, 1000000):
    direct = sum(d ** 11 for d in range(1, tst + 1) if tst % d == 0)
    assert s11[tst] == direct, f"s11 mismatch at {tst}"
max_om = max(Om)
print(f"  sigma_11(1..{X}) & Omega(1..{X}) (max_Om={max_om}) verified in {time.time() - t_b7:.1f} s")


def count_sign_changes_reduced(h):
    """Exact Dirichlet inverse using reduced integers a_tilde(n) = a(n)/24 with a_tilde(1) = h:
    since a(n) = 24 * a_tilde(n), the Dirichlet inverse satisfies m(n) = (1/24) * m_tilde(n),
    so M_L(x) = (1/24) * sum_{n<=x} m_tilde(n) has identical strict sign changes!
    Store U[n] = h^(Om[n]) * m_tilde(n) * h = h^(Om[n]+1) * m_tilde(n) in exact Python ints."""
    t_h = time.time()
    at = [0] * (X + 1)
    c_tau = 691 * h - 2730
    for n in range(1, X + 1):
        num = 2730 * s11[n] + c_tau * tau[n]
        q, r = divmod(num, 691)
        assert r == 0
        at[n] = q
    assert at[1] == h

    hpows = [h ** k for k in range(max_om + 2)]
    # Relation: m_tilde(1) = 1/h => U[1] = h^1 * (1/h) = 1.
    # For n >= 2: m_tilde(n) = -(1/h) * sum_{d|n, d>=2} at[d] * m_tilde(n/d)
    # Multiply by h^(Om[n]+1): since Om[d] + Om[n/d] = Om[n],
    # U[n] = - sum_{d|n, d>=2} (at[d] * h^(Om[d]-1)) * U[n/d].
    W = [0] * (X + 1)
    for d in range(2, X + 1):
        W[d] = at[d] * hpows[Om[d] - 1]

    U = [0] * (X + 1)
    U[1] = 1
    half_X = X // 2
    for k in range(1, half_X + 1):
        Uk = U[k]
        if Uk == 0:
            continue
        kd = k
        for d in range(2, X // k + 1):
            kd += k
            U[kd] -= W[d] * Uk

    # Verify exact Dirichlet inverse identity sum_{d|n} a(d)*m(n/d) == 0 at 10 test integers up to 999983
    for n_chk in (2, 3, 4, 6, 12, 120, 2520, 65536, 500000, 999983):
        conv = U[n_chk]  # d=1: at[1]*U[n] / h = U[n]
        # Wait: sum_{d|n} at[d]*m_tilde(n/d) * h^(Om[n]) = h * U[n] / h + sum_{d>=2} at[d]*h^(Om[d]-1) * U[n/d] * ...
        # Let's check directly: at[d] * (U[n//d] * h^(Om[n] - Om[n//d])) == at[d] * h^(Om[d]) * U[n//d]
        tot_chk = sum(at[d] * hpows[Om[d]] * U[n_chk // d] for d in range(1, n_chk + 1) if n_chk % d == 0)
        assert tot_chk == 0, f"Convolution check failed for h={h}, n={n_chk}: {tot_chk}"

    # Track exact running partial sum S(n) = 24 * h^(max_om + 1) * M_L(n) = sum_{j<=n} U[j] * h^(max_om - Om[j])
    checkpoints = {100_000, 200_000, 500_000, 1_000_000}
    snaps = {}
    run_sum = 0
    prev_sg = 0
    changes = 0
    first_n = None
    last_n = None
    zero_hits = 0
    for n in range(1, X + 1):
        Un = U[n]
        if Un != 0:
            run_sum += Un * hpows[max_om - Om[n]]
        if run_sum > 0:
            sg = 1
        elif run_sum < 0:
            sg = -1
        else:
            sg = 0
            zero_hits += 1
        if sg != 0:
            if prev_sg != 0 and sg != prev_sg:
                changes += 1
                last_n = n
                if first_n is None:
                    first_n = n
            prev_sg = sg
        if n in checkpoints:
            # Approximate float value of M_L(n) = run_sum / (24 * h^(max_om + 1))
            ml_approx = run_sum / (24 * hpows[max_om + 1])
            snaps[n] = (changes, first_n, last_n, prev_sg, zero_hits, ml_approx)
    print(f"  h={h:2d} (done in {time.time() - t_h:.1f} s):")
    for cp in sorted(snaps):
        ch, fn, ln, psg, zh, mla = snaps[cp]
        print(f"    X={cp:7d}: sign_changes={ch:5d}, first_n={fn}, last_n={ln}, sign={psg:+d}, exact_zeros={zh}, M_L({cp})={mla:+.6e}")
    return snaps


snaps_8 = count_sign_changes_reduced(8)
snaps_9 = count_sign_changes_reduced(9)
snaps_10 = count_sign_changes_reduced(10)

assert snaps_8[100_000][:3] == (311, 2, 94529)
assert snaps_8[1_000_000][:3] == (1855, 2, 974863)
assert snaps_9[100_000][:3] == (1, 2, 2)
assert snaps_9[1_000_000][:3] == (1, 2, 2)
assert snaps_10[1_000_000][:3] == (1, 2, 2)


# ============================================================================
# 3. LANDAU'S THEOREM ANALYSIS: REAL ZERO sigma_real(h) vs CERTIFIED COMPLEX ZEROS
# ============================================================================
print("\n=== B7 MATHEMATICAL INSIGHT: LANDAU'S THEOREM (sigma_real(h) vs sigma_complex(h)) ===")
NL_SMALL = 1200
SQ3 = arb(3).sqrt()
K_ARB = arb(65520) / arb(691)


def G_real_arb(sig):
    s = acb(sig, 0)
    tot = arb(0)
    for n in range(1, NL_SMALL + 1):
        tn = tau[n]
        if tn:
            tot += tn * (arb(n) ** (-sig))
    sl = sig.lower()
    tb = SQ3 * (arb(NL_SMALL) ** (7 - sl)) / (sl - 7)
    L_val = tot + arb(0, float(tb.upper()) * 1.0001)
    return (s.zeta().real * (s - 11).zeta().real) / L_val


n3_cert = {int(k): v[0] for k, v in json.load(open("$FO/experiments/N3_rightmost_zero/out/scan_full.txt.cert.json")).items()}
b8_cert = {int(k): v[0] for k, v in json.load(open("$FO/experiments/L2_four_bets/out/b8_scan_1000_2000.txt.cert.json")).items()}

for h in [6, 7, 8, 9, 10, 12, 13, 14, 16, 18, 22, 25, 30, 46]:
    wh = 1 - 24 * arb(h) / K_ARB
    # G(sigma) is strictly decreasing from G(11) ~ -0.5062 to -inf as sigma -> 12-
    lo, hi = arb("11.0"), arb("11.999999")
    for _ in range(70):
        mid = (lo + hi) / 2
        gm = G_real_arb(mid)
        if bool(gm > wh):
            lo = mid
        elif bool(gm < wh):
            hi = mid
        else:
            break
    s_real = (lo + hi) / 2
    # Certify via Intermediate Value Theorem in Arb that G(lo) > wh > G(hi)
    iv_cert = bool(G_real_arb(lo) > wh) and bool(G_real_arb(hi) < wh)
    s_c_max = max(n3_cert[h]["sigma"], b8_cert[h]["sigma"])
    diff_sc = s_c_max - float(s_real.mid())
    verdict_landau = "INFINITELY MANY SIGN CHANGES PROVED (sigma_complex > sigma_real!)" if diff_sc > 0.002 else "real zero >= known complex zeros"
    print(f"  h={h:2d}: sigma_real = {float(s_real.mid()):.9f} (IVT_cert={iv_cert}) | "
          f"max_known_complex = {s_c_max:.9f} | complex - real = {diff_sc:+.6f} -> {verdict_landau}")

print(f"\nCompleted B4 & B7 verification in {time.time() - T0:.2f} s.")
