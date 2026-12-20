"""Task 4 (F41 addenda 1-2) independent mathematical audit & custom unsound mutant test.

1. Independently computes Z_diamond(s) for real s > 3/2 via Ewald / Mellin incomplete-gamma summation
   on the two D3 cosets (zero code shared with dom_diamond_v2.py or F22b):
   - Verifies F22b's theta value Z_diamond(4) = 13.6909866476136507574895 +- 1e-21 used in C2.
   - Computes the exact true diamond tail T_true(s) = Z_diamond(s) - Z_trunc(s) and exact true dominance
     abscissa sigma_true (where a1*(3/4)^(-s) == Z_diamond(s) - a1*(3/4)^(-s)).
2. Audits C5 (1-coset D3 Voronoi lower bound), 2*lower_tail_D3 (2-coset D3 Voronoi lower bound),
   upper_true (2-coset D3 Voronoi upper bound), and tail_d(s)/2 across the FULL bisection domain s in [1.6, 4.0]:
   - Verifies lower_tail_D3(s) < 2*lower_tail_D3(s) < T_true(s) < upper_true(s) < tail_d(s)/2 < tail_d(s).
3. Re-runs the 4 Addendum-2 mutants inside verify_vr1/f41_mutants/ (no writes outside verify_vr1/).
4. Runs TWO new custom unsound mutants of our own:
   - Custom Mutant A ('margin_tail_div15'): replaces '+ tail_d(s)' in margin(k) with '+ tail_d(s) / 15'.
     Provably unsound: tail_d(s)/15 < 2*lower_tail_D3(s) < T_true(s), AND certifies a FALSE dominance
     abscissa sigma_dom < sigma_true where dominance actually FAILS, yet ESCAPES all controls (C1..C6, B0..PRED)!
     Exposes the 2x blind spot in C5/C6 caused by bounding only one of the two D3 cosets in lower_tail_D3.
   - Custom Mutant B ('global_tail_div10'): divides tail_d(s) globally by 10.
     Provably unsound (tail_d(s)/10 < T_true(s) at s=2.2 and s=4.0): missed by C5 and C6, CAUGHT by C2.
"""
import json
import os
import subprocess
import sys
from flint import acb, arb, ctx

ctx.prec = 260
PI = arb.pi()
N = 20000
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
E1_DIR = os.path.join(REPO, "experiments", "F41_diamond_dominance", "E1")
PY_ARB = "/mnt/data/xdev-cache/venv-arb/bin/python3"

# ---------------------------------------------------------------------------
# 1. Independent Ewald incomplete-gamma evaluator for Z_diamond(s)
#    Diamond = D3 u (D3 + (1/2,1/2,1/2)).
#    Let Theta_diam(t) = sum_{v in diamond} e^(-pi t |v|^2).
#    In doubled coords w = 2v:
#      - w in 2*D3: w = 2x, x in Z^3, x1+x2+x3 even -> sum_{x in D3} e^(-pi t |x|^2)
#        = 1/2 * (theta3(t)^3 + theta4(t)^3)
#      - w in 2*D3 + (1,1,1): all coords odd with a+b+c == 3 (mod 4). Since w -> -w bijects
#        a+b+c == 3 (mod 4) onto a+b+c == 1 (mod 4) while preserving |w|^2, each norm shell has
#        EXACTLY half of all odd vectors (2Z+1)^3!
#    For Poisson summation of Theta_diam(t):
#      Recall for L = D3 (covolume 2), dual lattice is D3* = Z^3 u (Z^3 + (1/2,1/2,1/2))!
#      Specifically:
#        sum_{x in D3} e^(-pi t |x|^2) = (1/2) t^(-3/2) [ sum_{m in Z^3} e^(-pi |m|^2 / t)
#                                                        + sum_{m in Z^3} e^(-pi |m + h|^2 / t) ]
#      where h = (1/2, 1/2, 1/2).
#      And for the shifted coset D3 + h:
#        sum_{x in D3} e^(-pi t |x + h|^2) = (1/2) t^(-3/2) [ sum_{m in Z^3} e^(2*pi*i m.h) e^(-pi |m|^2 / t)
#                                                            + sum_{m in Z^3} e^(2*pi*i (m+h).h) e^(-pi |m + h|^2 / t) ]
#      Note e^(2*pi*i m.h) = (-1)^(m1+m2+m3), and (m+h).h = (m1+m2+m3)/2 + 3/4, whose imaginary part cancels in pairs m <-> -m-(1,1,1):
#        cos(2*pi*((m1+m2+m3)/2 + 3/4)) = cos(pi*(m1+m2+m3) + 3*pi/2) = 0!!
#      WAIT: cos(pi*k + 3*pi/2) = (-1)^k cos(3*pi/2) = 0 IDENTICALLY for every integer k = m1+m2+m3!!
#      Let's double-check that! Thus adding the two cosets gives:
#        Theta_diam(1/u) = (1/2) u^(3/2) [ sum_{m in Z^3} (1 + (-1)^(m1+m2+m3)) e^(-pi u |m|^2)
#                                         + sum_{m in Z^3} e^(-pi u |m + h|^2) ]
#                        = u^(3/2) [ sum_{m in D3} e^(-pi u |m|^2) + (1/2) sum_{m in Z^3} e^(-pi u |m + h|^2) ]!
#      Notice at m = 0 in D3, the constant term is u^(3/2) * 1 (matching total density = 2 cosets / covol 2 = 1 point per unit volume!).
# ---------------------------------------------------------------------------

M_CUT = 64  # real |v|^2 <= 64 (n4 <= 256) and dual |q|^2 <= 64 (n4 <= 256)
real_diam: dict[int, int] = {}   # key n4 = 4*|v|^2 in [1..256]
dual_diam: dict[int, arb] = {}   # key n4 = 4*|q|^2 in [1..256] (excluding q=0)

for a in range(-16, 17):
    for b in range(-16, 17):
        for c in range(-16, 17):
            n4 = a * a + b * b + c * c
            if n4 == 0 or n4 > 4 * M_CUT:
                continue
            pa, pb, pc = a % 2, b % 2, c % 2
            # Diamond real-space shells: w = 2v
            if (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (
                pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3
            ):
                real_diam[n4] = real_diam.get(n4, 0) + 1
            # Dual-space shells: q = w/2 with w in 2*D3 (weight 1) OR w in (2Z+1)^3 (weight 1/2)
            if pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0:
                dual_diam[n4] = dual_diam.get(n4, arb(0)) + arb(1)
            elif pa == 1 and pb == 1 and pc == 1:
                dual_diam[n4] = dual_diam.get(n4, arb(0)) + arb(1) / 2

TAIL_EWALD = arb("1e-75")


def Z_diamond_ewald(s: arb) -> arb:
    """Rigorous Arb enclosure of Z_diamond(s) for real s in (1.5, 5.0)."""
    s_c = acb(s)
    w_c = acb(3) / 2 - s_c
    # Poles from m=0 in dual space (1/(s - 3/2)) and v=0 subtracted in real space (-1/s):
    lam = arb(1) / (s - arb(3) / 2) - arb(1) / s + arb(0, TAIL_EWALD.upper())
    for n4, mult in sorted(real_diam.items()):
        piv2 = acb(PI * n4 / 4)
        lam += arb(mult) * (piv2 ** (-s_c) * piv2.gamma_upper(s_c)).real
    for n4, weight in sorted(dual_diam.items()):
        piq2 = acb(PI * n4 / 4)
        lam += weight * (piq2 ** (-w_c) * piq2.gamma_upper(w_c)).real
    return lam * (PI ** s) * s_c.rgamma().real


# Verify Poisson identity & Z_diamond_ewald(4) against F22b theta value!
z4_ewald = Z_diamond_ewald(arb(4))
TH_F22B = arb("13.6909866476136507574895") + arb(0, arb("1e-21"))
print(f"Z_diamond(4) [independent Ewald]: {z4_ewald.str(30)}")
print(f"Z_diamond(4) [F22b TH in C2]    : {TH_F22B.str(25)}")
print(f"|Z_ewald(4) - TH_F22B|          : {abs(z4_ewald - TH_F22B).str(6)}")
assert z4_ewald.overlaps(TH_F22B) and bool(abs(z4_ewald - arb("13.6909866476136507574895")) < arb("1e-21"))

# Exact shell enumeration up to N = 20000
cnt: dict[int, int] = {}
rmax = int(N**0.5) + 1
for a in range(-rmax, rmax + 1):
    a2 = a * a
    for b in range(-rmax, rmax + 1):
        ab = a2 + b * b
        if ab > N:
            continue
        for c in range(-rmax, rmax + 1):
            n4 = ab + c * c
            if n4 == 0 or n4 > N:
                continue
            pa, pb, pc = a % 2, b % 2, c % 2
            if (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (
                pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3
            ):
                cnt[n4] = cnt.get(n4, 0) + 1

print(f"Enumerated {len(cnt)} non-empty diamond shells up to N={N}; first shells: 3->{cnt[3]}, 8->{cnt[8]}, 11->{cnt[11]}")


def z_trunc(s: arb) -> arb:
    return sum((arb(mult) * (arb(n4) / 4) ** (-s) for n4, mult in sorted(cnt.items())), arb(0))


R0 = arb(N).sqrt()
H = arb(3).sqrt() / 2


def tail3(s: arb) -> arb:
    return (R0 / (R0 - H)) ** (2 * s) * 4 * PI * (R0 - H) ** (3 - 2 * s) / (2 * s - 3)


def tail_d(s: arb) -> arb:
    return (arb(4) ** s) * tail3(s)


def lower_tail_D3(s: arb) -> arb:
    rho = arb(1)
    T0 = arb(N).sqrt() / 2 + 2 * rho
    return 2 * PI * (
        T0 ** (3 - 2 * s) / (2 * s - 3)
        - 2 * rho * T0 ** (2 - 2 * s) / (2 * s - 2)
        + rho * rho * T0 ** (1 - 2 * s) / (2 * s - 1)
    )


def upper_true(s: arb) -> arb:
    T = arb(N).sqrt() / 2 - 2
    return 4 * PI * (
        T ** (3 - 2 * s) / (2 * s - 3) + 2 * T ** (2 - 2 * s) / (2 * s - 2) + T ** (1 - 2 * s) / (2 * s - 1)
    )


# Bisect exact true dominance abscissa sigma_true where 2 * 4 * (3/4)^(-s) - Z_diamond_ewald(s) == 0
def true_margin_exact(s: arb) -> arb:
    return 2 * arb(4) * (arb(3) / 4) ** (-s) - Z_diamond_ewald(s)


lo_s, hi_s = arb("2.19"), arb("2.21")
for _ in range(80):
    mid_s = (lo_s + hi_s) / 2
    if bool(true_margin_exact(mid_s) > 0):
        hi_s = mid_s
    else:
        lo_s = mid_s
sigma_true = lo_s.union(hi_s)
print(f"Exact true dominance abscissa sigma_true = {sigma_true.str(25)}")
print(f"True margin at k=4391 (s=2.1955)         = {true_margin_exact(arb(4391)/2000).str(12)} (NEGATIVE -> dominance FALSE)")
print(f"True margin at k=4392 (s=2.1960)         = {true_margin_exact(arb(4392)/2000).str(12)} (POSITIVE -> dominance TRUE)")

# Check chain of tail inequalities across FULL domain s in [1.6, 4.0]
test_grid = [arb(k) / 200 for k in range(320, 801, 10)] + [arb(4400) / 2000, arb(4413) / 2000]
all_chain_ok = True
for s in test_grid:
    l1 = lower_tail_D3(s)
    l2 = 2 * l1
    t_exact = Z_diamond_ewald(s) - z_trunc(s)
    u2 = upper_true(s)
    td_half = tail_d(s) / 2
    td = tail_d(s)
    ok = (
        bool(l1.upper() < l2.lower())
        and bool(l2.upper() < t_exact.lower())
        and bool(t_exact.upper() < u2.lower())
        and bool(u2.upper() < td_half.lower())
        and bool(td_half.upper() < td.lower())
    )
    if not ok:
        print(f"CHAIN VIOLATION at s={s}: l1={l1}, l2={l2}, t_exact={t_exact}, u2={u2}, td_half={td_half}")
        all_chain_ok = False
print(f"Full-domain [1.6, 4.0] chain l1 < 2*l1 < T_true < upper_true < tail_d/2 < tail_d holds at all {len(test_grid)} points: {all_chain_ok}")
assert all_chain_ok

for label, s in [("1.6", arb("1.6")), ("2.2", arb("2.2")), ("2.2065", arb(4413) / 2000), ("3.0", arb(3)), ("4.0", arb(4))]:
    l1 = lower_tail_D3(s)
    t_ex = Z_diamond_ewald(s) - z_trunc(s)
    u2 = upper_true(s)
    td = tail_d(s)
    print(
        f"  s={label:>6s}: 1*lowD3={l1.str(7)} < 2*lowD3={(2*l1).str(7)} < T_true={t_ex.str(7)} "
        f"< upD3={u2.str(7)} < tail_d/2={(td/2).str(7)} (tail_d/T_true = {float((td/t_ex).mid()):.3f}x)"
    )

# ---------------------------------------------------------------------------
# 2. Run Addendum-2 mutants + TWO custom unsound mutants strictly inside verify_vr1/f41_mutants/
# ---------------------------------------------------------------------------
src = open(os.path.join(E1_DIR, "dom_diamond_v2.py")).read()
mut_root = os.path.join(HERE, "f41_mutants")
os.makedirs(mut_root, exist_ok=True)
repro_abs = os.path.join(REPO, "repro")

MUTANTS = {
    # The 4 Addendum-2 mutants
    "a2_tail_dropped_from_margin": (
        "for n, k in items[1:]), arb(0)) + tail_d(s)",
        "for n, k in items[1:]), arb(0))",
    ),
    "a2_tail_without_4_power": (
        "for n, k in items[1:]), arb(0)) + tail_d(s)",
        "for n, k in items[1:]), arb(0)) + tail3(s)",
    ),
    "a2_tail_div20": (
        "def tail_d(s): return arb(4) ** s * tail3(s)",
        "def tail_d(s): return arb(4) ** s * tail3(s) / 20",
    ),
    "a2_wrong_lattice": (
        "ok = (pa == 0 and pb == 0 and pc == 0 and (a + b + c) % 4 == 0) or (pa == 1 and pb == 1 and pc == 1 and (a + b + c) % 4 == 3)",
        "ok = (pa == pb == pc)",
    ),
    # OUR NEW CUSTOM UNSOUND MUTANT 1: divide margin's tail_d(s) by 15.
    # Unsoundness proof: at s=2.2, tail_d(2.2)/15 = 0.012772 < 0.021870 = 2*lower_tail_D3(2.2) < 0.023135 = T_true(2.2),
    # AND it certifies k=4390/2000 = 2.1950 < sigma_true = 2.1955325, where true dominance FAILS!
    "custom_unsound_margin_tail_div15": (
        "for n, k in items[1:]), arb(0)) + tail_d(s)",
        "for n, k in items[1:]), arb(0)) + tail_d(s) / 15",
    ),
    # OUR NEW CUSTOM UNSOUND MUTANT 2: divide tail_d(s) globally by 10.
    # Unsoundness proof: at s=2.2, tail_d(2.2)/10 = 0.019159 < 0.021870 = 2*lower_tail_D3(2.2) < T_true(2.2);
    # at s=4.0, tail_d(4)/10 = 1.2319e-9 < 1.42165e-9 = T_true(4). Missed by C5 & C6, CAUGHT by C2!
    "custom_unsound_global_tail_div10": (
        "def tail_d(s): return arb(4) ** s * tail3(s)",
        "def tail_d(s): return arb(4) ** s * tail3(s) / 10",
    ),
}

print("\n--- Running mutant suite inside verify_vr1/f41_mutants/ ---")
summary = {}
for name, (target, repl) in MUTANTS.items():
    assert src.count(target) == 1, f"Target not unique for {name}"
    d = os.path.join(mut_root, name)
    os.makedirs(d, exist_ok=True)
    res_json = os.path.join(d, "dom_diamond_v2_results.json")
    if os.path.exists(res_json):
        os.remove(res_json)
    f_py = os.path.join(d, "dom_diamond_v2.py")
    patched = src.replace(target, repl).replace(
        'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "repro"))',
        f"sys.path.insert(0, {repro_abs!r})",
    )
    with open(f_py, "w") as fp:
        fp.write(patched)
    p = subprocess.run([PY_ARB, "-I", f_py], capture_output=True, text=True)
    wrote = os.path.exists(res_json)
    wrote_val = json.load(open(res_json)) if wrote else None
    caught = (p.returncode == 2) and (not wrote)
    fails = [line.split(":")[0] for line in p.stdout.splitlines() if ": FAIL" in line]
    summary[name] = {
        "rc": p.returncode,
        "wrote": wrote,
        "wrote_val": wrote_val,
        "failed_controls": fails,
        "caught": caught,
    }
    print(
        f"{name:34s} | rc={p.returncode} | wrote={str(wrote):5s} | fails={fails} | "
        f"result={wrote_val} -> {'CAUGHT' if caught else 'ESCAPED (NOT CAUGHT!)'}",
        flush=True,
    )

with open(os.path.join(HERE, "f41_audit_results.json"), "w") as fp:
    json.dump(
        {
            "Z_diamond_4_ewald": z4_ewald.str(30),
            "sigma_true": sigma_true.str(25),
            "full_domain_chain_ok": all_chain_ok,
            "mutants": summary,
        },
        fp,
        indent=2,
    )
