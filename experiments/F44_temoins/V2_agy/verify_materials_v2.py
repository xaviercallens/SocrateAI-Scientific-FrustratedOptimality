"""Independent V2 crystallographic & theta-series verification of the 7 materials added in commit b51f3d6:
cs, fcc, bcc (F46) and cuprite, perovA, perovB, perovO (F47).

Constructs every crystal directly from its published fractional Wyckoff coordinates + Bravais translations
(without reusing the producer's modulo/parity rules), verifies:
  1. Unit-cell charge neutrality and site injectivity into Z^3 (at most one site per Z^3 point, max|q| = q_max).
  2. Exact shell agreement a_basis(n) == a_producer(n) for ALL 1 <= n <= 20000 across all 7 materials,
     plus symmetry equivalence of the 2 oxygen sites of cuprite (2a) and the 3 oxygen sites of perovskite (3c).
  3. Exact algebraic cross-identities against already-verified F44 series:
       a_nacl(n) == 2*a_fcc(n) - a_cs(n),
       a_cscl(n) + a_bcc(n) == (2*a_cs(n//4) if n % 4 == 0 else 0),
       and perovskite sublattice relation across A, B, O origins.
  4. Independent Jacobi theta identities in 256-bit Arb ball arithmetic (python-flint) at tau in {0.25, 0.35, 0.60}
     for all 7 materials, plus direct replay of F47 theta_check.py formulas.
  5. Sharpness of |a(n)| <= q_max * r_3(n) and true-tail vs majorant-tail comparison (showing perovA/B/O have
     asymptotic mean |q| = 1.5 > 1 per Z^3 point, so q_max=1 is strictly UNSOUND against the true tail!).
  6. Independent Arb dominance thresholds (exact sum to N=20000 + scaled Z^3 tail bound, zero EpsteinLib).

Run: /mnt/data/xdev-cache/venv-arb/bin/python3 -I experiments/F44_temoins/V2_agy/verify_materials_v2.py
"""
from fractions import Fraction
import math
import sys
from flint import arb, acb, ctx

ctx.prec = 256

# ---------------------------------------------------------------------------
# 1. Crystallographic unit-cell definitions (fractional coords in [0, 1)^3)
# ---------------------------------------------------------------------------
# Sources:
#   - International Tables for Crystallography, Vol. A (5th ed., Theo Hahn ed., Springer):
#       * Space Group No. 221 (Pm-3m): 1a (0,0,0); 1b (1/2,1/2,1/2); 3c (0,1/2,1/2), (1/2,0,1/2), (1/2,1/2,0).
#       * Space Group No. 225 (Fm-3m): 4a (0,0,0), (0,1/2,1/2), (1/2,0,1/2), (1/2,1/2,0).
#       * Space Group No. 229 (Im-3m): 2a (0,0,0), (1/2,1/2,1/2).
#       * Space Group No. 224 (Pn-3m, Origin Choice 1 at -43m):
#           2a: (0,0,0), (1/2,1/2,1/2)  [O in Cu2O]
#           4b: (1/4,1/4,1/4), (3/4,3/4,1/4), (3/4,1/4,3/4), (1/4,3/4,3/4)  [Cu in Cu2O]
#   - R. W. G. Wyckoff, Crystal Structures, 2nd ed., Vol. 1 (1963) & Vol. 2 (1964), Interscience:
#       cuprite C3 (Cu2O, Pn-3m) and ideal cubic perovskite E2_1 (ABO3, Pm-3m).

F = Fraction

CRYSTALS = {
    "cs": {
        "scale": 1,
        "charged": False,
        "q_max": 1,
        "origin": (F(0), F(0), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), 1),
        ],
    },
    "fcc": {
        "scale": 2,
        "charged": False,
        "q_max": 1,
        "origin": (F(0), F(0), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), 1),
            ((F(0), F(1, 2), F(1, 2)), 1),
            ((F(1, 2), F(0), F(1, 2)), 1),
            ((F(1, 2), F(1, 2), F(0)), 1),
        ],
    },
    "bcc": {
        "scale": 2,
        "charged": False,
        "q_max": 1,
        "origin": (F(0), F(0), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), 1),
            ((F(1, 2), F(1, 2), F(1, 2)), 1),
        ],
    },
    # Cu2O seen from O(2a) with sign convention q_eff = -q_formal so origin site has +2, Cu+ sites have -1:
    "cuprite": {
        "scale": 4,
        "charged": True,
        "q_max": 2,
        "origin": (F(0), F(0), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), +2),
            ((F(1, 2), F(1, 2), F(1, 2)), +2),
            ((F(1, 4), F(1, 4), F(1, 4)), -1),
            ((F(3, 4), F(3, 4), F(1, 4)), -1),
            ((F(3, 4), F(1, 4), F(3, 4)), -1),
            ((F(1, 4), F(3, 4), F(3, 4)), -1),
        ],
    },
    # Ideal cubic A^{2+} B^{4+} O^{2-}_3 (Pm-3m), raw formal ionic charges (+2, +4, -2):
    "perovA": {
        "scale": 2,
        "charged": True,
        "q_max": 4,
        "origin": (F(0), F(0), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), +2),
            ((F(1, 2), F(1, 2), F(1, 2)), +4),
            ((F(0), F(1, 2), F(1, 2)), -2),
            ((F(1, 2), F(0), F(1, 2)), -2),
            ((F(1, 2), F(1, 2), F(0)), -2),
        ],
    },
    "perovB": {
        "scale": 2,
        "charged": True,
        "q_max": 4,
        "origin": (F(1, 2), F(1, 2), F(1, 2)),
        "basis": [
            ((F(0), F(0), F(0)), +2),
            ((F(1, 2), F(1, 2), F(1, 2)), +4),
            ((F(0), F(1, 2), F(1, 2)), -2),
            ((F(1, 2), F(0), F(1, 2)), -2),
            ((F(1, 2), F(1, 2), F(0)), -2),
        ],
    },
    "perovO": {
        "scale": 2,
        "charged": True,
        "q_max": 4,
        "origin": (F(1, 2), F(1, 2), F(0)),
        "basis": [
            ((F(0), F(0), F(0)), +2),
            ((F(1, 2), F(1, 2), F(1, 2)), +4),
            ((F(0), F(1, 2), F(1, 2)), -2),
            ((F(1, 2), F(0), F(1, 2)), -2),
            ((F(1, 2), F(1, 2), F(0)), -2),
        ],
    },
}


def enumerate_from_basis(spec: dict, n_max: int) -> tuple[list[int], dict]:
    """Enumerate integer-norm coefficients directly from Bravais cell translations m in Z^3 + fractional basis."""
    sc = spec["scale"]
    ox, oy, oz = spec["origin"]
    # Convert shifted basis vectors sc * (r_alpha - origin) into exact integers
    int_basis = []
    for (rx, ry, rz), q in spec["basis"]:
        dx, dy, dz = sc * (rx - ox), sc * (ry - oy), sc * (rz - oz)
        assert dx.denominator == 1 and dy.denominator == 1 and dz.denominator == 1
        int_basis.append(((int(dx), int(dy), int(dz)), q))

    # Check injectivity modulo sc^3 (distinct sites in unit cell map to distinct Z^3 cosets mod sc)
    residues = [((bx % sc, by % sc, bz % sc), q) for (bx, by, bz), q in int_basis]
    coords_mod = [c for c, _ in residues]
    assert len(set(coords_mod)) == len(coords_mod), f"collision mod {sc}: {residues}"

    # Required cell range: |sc*m + b| <= sqrt(n_max) => |m_i| <= ceil((sqrt(n_max) + max|b|) / sc)
    max_b = max(max(abs(bx), abs(by), abs(bz)) for (bx, by, bz), _ in int_basis)
    m_lim = (math.isqrt(n_max) + max_b) // sc + 2

    a = [0] * (n_max + 1)
    seen_sites = 0
    for m1 in range(-m_lim, m_lim + 1):
        base1 = sc * m1
        for m2 in range(-m_lim, m_lim + 1):
            base2 = sc * m2
            for m3 in range(-m_lim, m_lim + 1):
                base3 = sc * m3
                for (bx, by, bz), q in int_basis:
                    x = base1 + bx
                    y = base2 + by
                    z = base3 + bz
                    n = x * x + y * y + z * z
                    if 0 < n <= n_max:
                        a[n] += q
                        seen_sites += 1
    meta = {
        "cell_charge_sum": sum(q for _, q in spec["basis"]),
        "max_abs_q": max(abs(q) for _, q in spec["basis"]),
        "mean_abs_q_per_z3": Fraction(sum(abs(q) for _, q in spec["basis"]), sc ** 3),
        "seen_sites": seen_sites,
    }
    return a, meta


def producer_coefs(name: str, n_max: int) -> list[int]:
    """Producer's modulo/parity enumeration in cert_check_g.rs (commit b51f3d6), plus nacl/cscl."""
    a = [0] * (n_max + 1)
    r = math.isqrt(n_max) + 1
    for x in range(-r, r + 1):
        x2 = x * x
        if x2 > n_max:
            continue
        for y in range(-r, r + 1):
            xy = x2 + y * y
            if xy > n_max:
                continue
            for z in range(-r, r + 1):
                n = xy + z * z
                if n <= 0 or n > n_max:
                    continue
                if name == "cs":
                    c = 1
                elif name == "fcc":
                    c = 1 if (x + y + z) % 2 == 0 else 0
                elif name == "bcc":
                    c = 1 if (x % 2 == y % 2 == z % 2) else 0
                elif name == "cuprite":
                    m = (x % 4, y % 4, z % 4)
                    if m in ((0, 0, 0), (2, 2, 2)):
                        c = 2
                    elif m in ((1, 1, 1), (3, 3, 1), (3, 1, 3), (1, 3, 3)):
                        c = -1
                    else:
                        c = 0
                elif name in ("perovA", "perovB", "perovO"):
                    off = {"perovA": (0, 0, 0), "perovB": (1, 1, 1), "perovO": (1, 1, 0)}[name]
                    ps = ((x + off[0]) % 2) + ((y + off[1]) % 2) + ((z + off[2]) % 2)
                    c = {0: 2, 3: 4, 2: -2}.get(ps, 0)
                elif name == "nacl":
                    c = 1 if (x + y + z) % 2 == 0 else -1
                elif name == "cscl":
                    c = 1 if (x % 2 == 0 and y % 2 == 0 and z % 2 == 0) else (-1 if (x % 2 == 1 and y % 2 == 1 and z % 2 == 1) else 0)
                else:
                    raise ValueError(name)
                a[n] += c
    return a


def r3_table(n_max: int) -> list[int]:
    return producer_coefs("cs", n_max)


# ---------------------------------------------------------------------------
# 2. Jacobi theta functions in 256-bit Arb ball arithmetic
# ---------------------------------------------------------------------------
def jacobi_thetas_zero(tau: arb) -> tuple[arb, arb, arb]:
    """Compute theta_2(0, q), theta_3(0, q), theta_4(0, q) for q = exp(-pi * tau) in Arb."""
    # acb.modular_theta(z, tau_complex) with tau_complex = i * tau gives (th1, th2, th3, th4)
    t1, t2, t3, t4 = acb(0).modular_theta(acb(0, tau))
    return t2.real, t3.real, t4.real


def theta_closed_forms_arb(tau: arb) -> dict[str, arb]:
    """Independent Jacobi-theta expressions for Theta_M(tau) = q(0) + sum_{n>=1} a_M(n) exp(-pi*tau*n)."""
    th2_1, th3_1, th4_1 = jacobi_thetas_zero(tau)            # q = e^{-pi tau}: sum_{k in Z} e^{-pi tau k^2} = th3_1
    th2_4, th3_4, _ = jacobi_thetas_zero(4 * tau)            # even k=2m -> e^{-4 pi tau m^2} (th3_4); odd k=2m+1 -> e^{-pi tau (2m+1)^2} = th2(0, e^{-4 pi tau}) = th2_4
    th2_16, th3_16, _ = jacobi_thetas_zero(16 * tau)         # k = 4m -> th3_16; k = 4m+2 -> th2_16

    # Check 1D splitting identities: th3_1 == th3_4 + th2_4, th4_1 == th3_4 - th2_4, th3_4 == th3_16 + th2_16
    assert (th3_1 - (th3_4 + th2_4)).contains(0)
    assert (th4_1 - (th3_4 - th2_4)).contains(0)
    assert (th3_4 - (th3_16 + th2_16)).contains(0)

    # 1. cs: Z^3 => th3(tau)^3
    f_cs = th3_1 ** 3
    # 2. fcc: D_3 = {x1+x2+x3 even} => 1/2 (th3(tau)^3 + th4(tau)^3) = th3(4tau)^3 + 3 th3(4tau) th2(4tau)^2
    f_fcc = (th3_1 ** 3 + th4_1 ** 3) / 2
    # 3. bcc (coords x2): (2Z)^3 U (2Z+1)^3 => th3(4tau)^3 + th2(4tau)^3
    f_bcc = th3_4 ** 3 + th2_4 ** 3
    # 4. cuprite (coords x4):
    #    O (+2) on (4Z)^3 U (4Z+2)^3 => 2 * (th3_16^3 + th2_16^3).
    #    Cu (-1) on 4 odd cosets with x1*x2*x3 == 1 mod 4. Notice S_1 = sum_{x=1 mod 4} e^{-pi tau x^2}
    #    and S_3 = sum_{x=3 mod 4} e^{-pi tau x^2} satisfy S_1 == S_3 (via x -> -x) and S_1 + S_3 = th2_4,
    #    hence S_1 = S_3 = th2_4 / 2. Four cosets (1,1,1),(3,3,1),(3,1,3),(1,3,3) each contribute (th2_4/2)^3,
    #    so total Cu contribution is -4 * (th2_4 / 2)^3 = -th2_4^3 / 2.
    f_cuprite = 2 * (th3_16 ** 3 + th2_16 ** 3) - (th2_4 ** 3) / 2
    # 5. Perovskite (coords x2), with e = th3_4 (even coord), o = th2_4 (odd coord):
    e, o = th3_4, th2_4
    #    perovA (origin A=(0,0,0)): (0,0,0)->+2 (1 coset: e^3), (1,1,1)->+4 (1 coset: o^3), two-odd->-2 (3 cosets: 3*e*o^2)
    f_perovA = 2 * (e ** 3) + 4 * (o ** 3) - 6 * e * (o ** 2)
    #    perovB (origin B=(1,1,1), swaps e <-> o): (0,0,0)->+4 (e^3), (1,1,1)->+2 (o^3), one-odd->-2 (3*e^2*o)
    f_perovB = 4 * (e ** 3) + 2 * (o ** 3) - 6 * (e ** 2) * o
    #    perovO (origin O=(1,1,0)):
    #      x+(1,1,0) mod 2:
    #        A (+2) at x=(1,1,0): o^2 * e
    #        B (+4) at x=(0,0,1): e^2 * o
    #        O (-2) at x in {(0,0,0), (1,0,1), (0,1,1)}: e^3 + 2 * e * o^2
    #      Total = 2 e o^2 + 4 e^2 o - 2 e^3 - 4 e o^2 = -2 e^3 + 4 e^2 o - 2 e o^2 = -2 e (e - o)^2.
    f_perovO = -2 * e * ((e - o) ** 2)

    return {
        "cs": f_cs,
        "fcc": f_fcc,
        "bcc": f_bcc,
        "cuprite": f_cuprite,
        "perovA": f_perovA,
        "perovB": f_perovB,
        "perovO": f_perovO,
    }


def tail_z3_arb(sig: arb, n_cut: int) -> arb:
    r = arb(n_cut).sqrt()
    h = arb(3).sqrt() / 2
    return ((r / (r - h)) ** (2 * sig)) * 4 * arb.pi() * ((r - h) ** (3 - 2 * sig)) / (2 * sig - 3)


def find_dominance_arb(a: list[int], q_max: int) -> tuple[arb, int]:
    """Find dominance threshold sigma_dom where |a(n1)| n1^{-sigma} = sum_{n>n1} |a(n)| n^{-sigma} (using exact N=20000 + q_max*tail_Z3)."""
    n_max = len(a) - 1
    n1 = next(n for n in range(1, n_max + 1) if a[n] != 0)
    a1 = arb(abs(a[n1]))
    nz = [(n, arb(abs(v))) for n, v in enumerate(a) if n > n1 and v != 0]

    def margin(sig: arb) -> arb:
        first = a1 * (arb(n1) ** (-sig))
        rest = sum((av * (arb(n) ** (-sig)) for n, av in nz), arb(0)) + arb(q_max) * tail_z3_arb(sig, n_max)
        return first - rest

    # Bisect with rigorous sign checks at endpoints
    lo = arb("1.55")
    hi = arb("4.00")
    assert margin(lo) < 0 and margin(hi) > 0
    for _ in range(70):
        mid = arb(((lo + hi) / 2).mid())
        v = margin(mid)
        if v > 0:
            hi = mid
        elif v < 0:
            lo = mid
        else:
            break
    # Verify rigorous bracket: margin(lo) < 0 < margin(hi)
    assert margin(lo).upper() < 0 and margin(hi).lower() > 0
    return lo.union(hi), n1


def main() -> None:
    N = 20000
    print(f"=== 1. Crystallographic basis enumeration vs producer modulo formulas (N = {N}) ===")
    basis_series = {}
    r3 = r3_table(N)
    for name, spec in CRYSTALS.items():
        ab, meta = enumerate_from_basis(spec, N)
        ap = producer_coefs(name, N)
        diffs = [n for n in range(1, N + 1) if ab[n] != ap[n]]
        assert not diffs, f"MISMATCH on {name} at n={diffs[:10]}"
        if spec["charged"]:
            assert meta["cell_charge_sum"] == 0, f"{name} NOT NEUTRAL: {meta['cell_charge_sum']}"
        else:
            assert all(c >= 0 for c in ab), f"{name} has negative coef"
        assert meta["max_abs_q"] == spec["q_max"]

        # Check |a(n)| <= q_max * r_3(n) and whether equality is attained
        qm = spec["q_max"]
        max_ratio = max(Fraction(abs(ab[n]), r3[n]) for n in range(1, N + 1) if r3[n] > 0)
        assert max_ratio <= qm, f"{name} exceeded q_max*r3: {max_ratio} > {qm}"
        eq_shells = [n for n in range(1, 200) if r3[n] > 0 and abs(ab[n]) == qm * r3[n]]
        first_nz = [(n, ab[n]) for n in range(1, N + 1) if ab[n] != 0][:6]
        basis_series[name] = ab
        print(
            f"{name:8s} | neutral_sum={meta['cell_charge_sum']:+d} | q_max={qm} | mean|q|/Z3={str(meta['mean_abs_q_per_z3']):>4s} "
            f"| max(|a|/r3)={str(max_ratio):>4s} | eq_shells(<200)={eq_shells[:4]} | first_6={first_nz}"
        )

    print("\n=== 2. Symmetry-equivalent origin checks (Cu2O other O(2a); Perovskite all 3 O(3c)) ===")
    cup_o2_spec = dict(CRYSTALS["cuprite"], origin=(F(1, 2), F(1, 2), F(1, 2)))
    cup_o2, _ = enumerate_from_basis(cup_o2_spec, 2000)
    assert cup_o2 == basis_series["cuprite"][:2001], "Cu2O second O(2a) origin differs!"
    print("cuprite O(1/2,1/2,1/2) == O(0,0,0) up to N=2000: PASS")

    for label, orig in [("O_x(0,1/2,1/2)", (F(0), F(1, 2), F(1, 2))), ("O_y(1/2,0,1/2)", (F(1, 2), F(0), F(1, 2)))]:
        po_spec = dict(CRYSTALS["perovO"], origin=orig)
        po, _ = enumerate_from_basis(po_spec, 2000)
        assert po == basis_series["perovO"][:2001], f"perovO {label} differs!"
        print(f"perovO {label} == O_z(1/2,1/2,0) up to N=2000: PASS")

    print("\n=== 3. Exact algebraic cross-identities up to N = 20000 ===")
    nacl = producer_coefs("nacl", N)
    cscl = producer_coefs("cscl", N)
    for n in range(1, N + 1):
        assert nacl[n] == 2 * basis_series["fcc"][n] - basis_series["cs"][n]
        rhs_cscl = 2 * basis_series["cs"][n // 4] if n % 4 == 0 else 0
        assert cscl[n] + basis_series["bcc"][n] == rhs_cscl
    print("a_nacl(n) == 2*a_fcc(n) - a_cs(n) for 1..20000: PASS")
    print("a_cscl(n) + a_bcc(n) == 2*a_cs(n/4) for 1..20000: PASS")
    # Also total Madelung cell-average relation on 2Z^3 periodicity:
    # Sum over the 5 perovskite sites (A + B + 3*O) weighted by 1 (not q_0):
    # At every x != 0 in Z^3, sum_{origin in {A,B,Ox,Oy,Oz}} q(origin + x) = (sum_{site} q(site)) * (#sites at x)... wait:
    # Sum over ALL 8 cosets of Z^3/2Z^3 of q(o + x) is 2 + 4 + 3*(-2) + 3*0 = 0!
    # Check: a_perovA(n) + a_perovB(n) + 3*a_perovO(n) + 3*a_perovEmpty(n) == 0 for all n >= 1!
    perov_empty_specs = [
        dict(CRYSTALS["perovA"], origin=(F(1, 2), F(0), F(0))),
        dict(CRYSTALS["perovA"], origin=(F(0), F(1, 2), F(0))),
        dict(CRYSTALS["perovA"], origin=(F(0), F(0), F(1, 2))),
    ]
    pe0, _ = enumerate_from_basis(perov_empty_specs[0], 2000)
    pe1, _ = enumerate_from_basis(perov_empty_specs[1], 2000)
    pe2, _ = enumerate_from_basis(perov_empty_specs[2], 2000)
    assert pe0 == pe1 == pe2
    for n in range(1, 2001):
        assert basis_series["perovA"][n] + basis_series["perovB"][n] + 3 * basis_series["perovO"][n] + 3 * pe0[n] == 0
    print("a_perovA(n) + a_perovB(n) + 3*a_perovO(n) + 3*a_perov3d(n) == 0 for 1..2000: PASS")

    print("\n=== 4. 256-bit Arb Jacobi theta verification (N_trunc = 1600, tail < 10^{-540} at tau >= 0.25) ===")
    q0_map = {"cs": 1, "fcc": 1, "bcc": 1, "cuprite": 2, "perovA": 2, "perovB": 4, "perovO": -2}
    N_th = 1600
    for tau_s in ("0.25", "0.35", "0.60"):
        tau = arb(tau_s)
        pi_tau = arb.pi() * tau
        closed = theta_closed_forms_arb(tau)
        for name in CRYSTALS:
            a = basis_series[name]
            s = arb(q0_map[name])
            for n in range(1, N_th + 1):
                if a[n] != 0:
                    s += arb(a[n]) * (-pi_tau * arb(n)).exp()
            diff = abs(s - closed[name])
            # Truncation beyond N_th=1600 is <= 4 * tail_Z3, < exp(-pi * 0.25 * 1600) ~ 10^{-545}
            ok = float(diff.upper()) < 1e-65
            assert ok, f"Theta mismatch {name} tau={tau_s}: {diff}"
            print(f"{name:8s} tau={tau_s} | enum={s.str(18)} | theta={closed[name].str(18)} | |diff|<={diff.upper().str(3)} PASS")

    print("\n=== 5. True partial tail vs unscaled Z^3 tail bound (soundness of q_max scaling) ===")
    # Compare sum_{1000 < n <= 20000} |a(n)| n^{-2.2} against unscaled tail_Z3(2.2, 1000) and scaled q_max * tail_Z3(2.2, 1000)
    sig_test = arb("2.2")
    n_cut = 1000
    tz3_unscaled = tail_z3_arb(sig_test, n_cut)
    for name, spec in CRYSTALS.items():
        a = basis_series[name]
        partial_true = sum((arb(abs(a[n])) * (arb(n) ** (-sig_test)) for n in range(n_cut + 1, N + 1) if a[n] != 0), arb(0))
        scaled = arb(spec["q_max"]) * tz3_unscaled
        ratio_unscaled = partial_true / tz3_unscaled
        assert scaled.lower() > partial_true.upper(), f"Scaled tail failed on {name}!"
        print(
            f"{name:8s} | sum_(1000<n<=20000)= {partial_true.str(8)} | unscaled_tail_Z3= {tz3_unscaled.str(8)} "
            f"(true/unscaled={ratio_unscaled.str(5)}) | q_max*tail_Z3= {scaled.str(8)}"
        )

    print("\n=== 6. Independent Arb dominance thresholds (N = 20000 + q_max*tail_Z3, zero EpsteinLib) ===")
    prereg_dom = {
        "cs": "2.2895",
        "fcc": "2.0422",
        "bcc": "2.3615",
        "cuprite": "2.1536",
        "perovA": "2.5009",
        "perovB": "2.0208",
        "perovO": "2.0638",
    }
    for name, spec in CRYSTALS.items():
        dom_iv, n1 = find_dominance_arb(basis_series[name], spec["q_max"])
        print(f"{name:8s} | n1={n1:2d}, a(n1)={basis_series[name][n1]:+4d} | sigma_dom(Arb) = {dom_iv.str(8)} | PREREG = {prereg_dom[name]}")


if __name__ == "__main__":
    main()
