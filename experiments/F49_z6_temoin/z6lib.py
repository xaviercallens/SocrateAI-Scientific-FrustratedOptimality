"""F49: the alternating lattice sum of Z^6 in Arb (python-flint), shared by E1 and E2.

  F(s) = sum_{0 != v in Z^6} (-1)^(v_1+...+v_6) |v|^(-2s)
       = -16 (1 - 2^(3-s)) L(s, chi_-4) zeta(s-2) + 4 (1 - 2^(1-s)) zeta(s) L(s-2, chi_-4)      (Jacobi's six-square formula)
  Q(s) = (1 - 2^(1-s)) zeta(s) L(s-2) / ((1 - 2^(3-s)) L(s) zeta(s-2)),   F(s) = 0  <=>  Q(s) = 4   for Re s > 3
  M(sigma) = (1-2^(1-sigma)) (1-2^(2-sigma))^2 zeta(sigma-2) L(sigma) / ((1-2^(3-sigma)) (1-2^(-sigma))^2 L(sigma-2) zeta(sigma))
"""
from flint import acb, arb, ctx, dirichlet_char

CHI = dirichlet_char(4, 3)


def F(s: acb) -> acb:
    s = acb(s)
    return (-16 * (1 - acb(2) ** (3 - s)) * s.dirichlet_l(CHI) * (s - 2).zeta()
            + 4 * (1 - acb(2) ** (1 - s)) * s.zeta() * (s - 2).dirichlet_l(CHI))


def Q(s: acb) -> acb:
    s = acb(s)
    return ((1 - acb(2) ** (1 - s)) * s.zeta() * (s - 2).dirichlet_l(CHI)
            / ((1 - acb(2) ** (3 - s)) * s.dirichlet_l(CHI) * (s - 2).zeta()))


def M(sigma: arb, square_power: int = 2) -> arb:
    """The majorant. square_power = 1 gives the mutant of control K3."""
    s = acb(sigma)
    two = acb(2)
    val = ((1 - two ** (1 - s)) * (1 - two ** (2 - s)) ** square_power * (s - 2).zeta() * s.dirichlet_l(CHI)
           / ((1 - two ** (3 - s)) * (1 - two ** (-s)) ** 2 * (s - 2).dirichlet_l(CHI) * s.zeta()))
    return val.real


def r6(n_max: int) -> list[int]:
    """r_6(n) for n <= n_max, by exact convolution of the squares (integers)."""
    r1 = [0] * (n_max + 1)
    x = 0
    while x * x <= n_max:
        r1[x * x] += 1 if x == 0 else 2
        x += 1

    def conv(u: list[int], v: list[int]) -> list[int]:
        w = [0] * (n_max + 1)
        for i, a in enumerate(u):
            if a:
                for j in range(n_max - i + 1):
                    if v[j]:
                        w[i + j] += a * v[j]
        return w
    r2 = conv(r1, r1)
    return conv(conv(r2, r2), r2)


def set_prec(bits: int) -> None:
    ctx.prec = bits
