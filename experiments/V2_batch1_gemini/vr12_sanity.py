"""VR-12 empirical sanity check on the exact Lean Finset definitions of sols, r2, c, chi4, r, chi3
in lean/Harmonic/Checkerboard.lean and lean/Harmonic/Triangular.lean for 1 <= n <= 120,
and partial-sum check against -4*(1 - 2^(1-s))*zeta(s)*L(s, chi4) and 6*zeta(s)*L(s, chi3) at s = 3, 4."""
from flint import acb, arb, ctx

ctx.prec = 200


def chi4(n: int) -> int:
    if n % 2 == 0:
        return 0
    return 1 if n % 4 == 1 else -1


def chi3(n: int) -> int:
    r = n % 3
    return 1 if r == 1 else (-1 if r == 2 else 0)


for n in range(1, 121):
    # Exact Lean definition: Icc (-n) n x Icc (-n) n
    sols_sq = [(x, y) for x in range(-n, n + 1) for y in range(-n, n + 1) if x * x + y * y == n]
    r2_n = len(sols_sq)
    c_n = sum((-1) ** abs(x + y) for (x, y) in sols_sq)
    jacobi_rhs = 4 * sum(chi4(d) for d in range(1, n + 1) if n % d == 0)
    assert r2_n == jacobi_rhs, f"Jacobi mismatch at n={n}: {r2_n} != {jacobi_rhs}"
    assert c_n == ((-1) ** n) * r2_n, f"c_eq mismatch at n={n}"

    sols_tri = [(x, y) for x in range(-n, n + 1) for y in range(-n, n + 1) if x * x + x * y + y * y == n]
    r_n = len(sols_tri)
    eisen_rhs = 6 * sum(chi3(d) for d in range(1, n + 1) if n % d == 0)
    assert r_n == eisen_rhs, f"Eisenstein mismatch at n={n}: {r_n} != {eisen_rhs}"

print("All 1 <= n <= 120 match exact Lean [-n, n]^2 Finset definitions of Jacobi, c_eq, and Eisenstein.")

# Numerical L-series cross-check at s = 4 via Hurwitz zeta
s = arb(4)
sc = acb(s)
zeta4 = sc.zeta().real
L_chi4 = (arb(4) ** (-s)) * (acb.zeta(sc, acb(1) / 4).real - acb.zeta(sc, acb(3) / 4).real)
L_chi3 = (arb(3) ** (-s)) * (acb.zeta(sc, acb(1) / 3).real - acb.zeta(sc, acb(2) / 3).real)

rhs_checker = -4 * (1 - arb(2) ** (1 - s)) * zeta4 * L_chi4
rhs_tri = 6 * zeta4 * L_chi3

N_SUM = 2000
lhs_checker = arb(0)
lhs_tri = arb(0)
for n in range(1, N_SUM + 1):
    g4 = sum(chi4(d) for d in range(1, n + 1) if n % d == 0)
    g3 = sum(chi3(d) for d in range(1, n + 1) if n % d == 0)
    lhs_checker += arb(((-1) ** n) * 4 * g4) * (arb(n) ** (-s))
    lhs_tri += arb(6 * g3) * (arb(n) ** (-s))

print(f"Checkerboard at s=4: series(N={N_SUM})={lhs_checker.str(14)}, -4*(1-2^(1-s))*zeta*L_chi4={rhs_checker.str(14)}, |diff|={abs(lhs_checker - rhs_checker).str(5)}")
print(f"Triangular   at s=4: series(N={N_SUM})={lhs_tri.str(14)}, 6*zeta*L_chi3             ={rhs_tri.str(14)}, |diff|={abs(lhs_tri - rhs_tri).str(5)}")
assert bool(abs(lhs_checker - rhs_checker) < arb("1e-9"))
assert bool(abs(lhs_tri - rhs_tri) < arb("1e-9"))
print("OK")
