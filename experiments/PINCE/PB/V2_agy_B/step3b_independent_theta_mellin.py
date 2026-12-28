"""Independent Step-3 Method B: High-precision independent Theta-Mellin recomputation of F_chi(sigma)
for B0 (CsCl T={11} at sigma = 1.873, 1.893) and B2 (CsCl T={7,11,19} at sigma = 2.10, 2.13).

Zero imports from pb_stageB.py. Uses two completely non-Gauss-Legendre quadrature families and distinct
Mellin split points t0 (verifying split-point invariance and quadrature independence):
1. Double-Exponential Tanh-Sinh quadrature x(t) = tanh((pi/2)*sinh(t)) at splits t0 = 0.65 and t0 = 1.35.
2. Clenshaw-Curtis quadrature on Chebyshev extrema x_j = cos(j*pi/M) (M = 16 vs M = 24) at split t0 = 0.005
   (N = 3505 direct terms vs N = 72 in pb_stageB.py).
"""
import time
import math
from flint import arb, acb, ctx

ctx.prec = 128
PI = arb.pi()
I = acb(0, 1)
t_start = time.time()

def legendre_sym(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1

def build_cscl_b(N):
    lim = int(math.isqrt(N))
    r2 = [0] * (N + 1)
    for x in range(-lim, lim + 1):
        x2 = x * x
        for y in range(-lim, lim + 1):
            s = x2 + y * y
            if s <= N:
                r2[s] += 1
    r3 = [0] * (N + 1)
    for z in range(-lim, lim + 1):
        z2 = z * z
        for s in range(N + 1 - z2):
            r3[z2 + s] += r2[s]
    return [0] + [(r3[n // 4] if n % 4 == 0 else 0) - (r3[n] if n % 8 == 3 else 0) for n in range(1, N + 1)]

def build_periodic_weight(T, s):
    q = 1
    for p in T:
        q *= p
    per_p = []
    for p in T:
        x = acb(p) ** (-2 * s)
        denom = (1 - x) * (1 - p * x)
        w_p = [1 - (2 / denom) * ((1 if r == 0 else 0) - x * (p + 1 - p * x) + x * legendre_sym(-r, p)) for r in range(p)]
        dft_p = [sum((w_p[r] * (-2 * PI * I * acb(k * r) / p).exp() for r in range(p)), acb(0)) / p for k in range(p)]
        inv_qp = pow(q // p, -1, p)
        per_p.append((p, w_p, dft_p, inv_qp))

    def W_eval(n):
        out = acb(1)
        for p, w_p, _, _ in per_p:
            out *= w_p[n % p]
        return out

    What = []
    for a in range(q):
        out = acb(1)
        for p, _, dft_p, inv_qp in per_p:
            out *= dft_p[(a * inv_qp) % p]
        What.append(out)
    return q, W_eval, What

def tanh_sinh_nodes_weights(h_str="0.1", K=38):
    """Double-exponential tanh-sinh rule on [-1, 1]: x_k = tanh(pi/2 * sinh(k*h))."""
    h = arb(h_str)
    nw = []
    for k in range(-K, K + 1):
        t = k * h
        sh = t.sinh()
        ch = t.cosh()
        arg = (PI / 2) * sh
        xk = arg.tanh()
        wk = h * (PI / 2) * ch / (arg.cosh() ** 2)
        nw.append((xk, wk))
    return nw

def clenshaw_curtis_nodes_weights(M):
    """Exact Arb Clenshaw-Curtis nodes x_j = cos(j*pi/M) and weights w_j on [-1, 1]."""
    assert M % 2 == 0
    nodes = [(PI * j / M).cos() for j in range(M + 1)]
    weights = []
    for j in range(M + 1):
        c_j = arb(1) if (j == 0 or j == M) else arb(2)
        s = arb(0)
        for k in range(1, M // 2 + 1):
            b_k = arb(1) if (2 * k == M) else arb(2)
            s += b_k / (4 * k * k - 1) * (2 * PI * k * j / M).cos()
        weights.append((c_j / M) * (1 - s))
    return list(zip(nodes, weights))

def eval_theta_mellin_cscl(T, sig_str, t0_float, nw_rule, b_tab):
    s = acb(arb(sig_str))
    t0 = arb(str(t0_float))
    q, W_eval, What = build_periodic_weight(T, s)
    N = int(65.0 / (math.pi * t0_float)) + 4
    assert N < len(b_tab)
    direct = acb(0)
    for n in range(1, N + 1):
        bn = b_tab[n]
        if bn != 0:
            direct += W_eval(n) * bn * (PI * n) ** (-s) * acb(PI * n * t0).gamma_upper(s)
    c = math.pi / (4.0 * q * q)
    U = arb(str(math.ceil(65.0 / c)))
    u_nodes = []
    u1 = 1 / t0
    while u1 < U:
        u2 = u1 * 2 if u1 * 2 < U else U
        mid, half = (u1 + u2) / 2, (u2 - u1) / 2
        for xj, wj in nw_rule:
            u = mid + half * xj
            u_nodes.append((1 / acb(u), half * wj * (-(s + 1) * acb(u).log()).exp()))
        u1 = u2
    dual = acb(0)
    for a in range(q):
        s_a = acb(0)
        for t_inv, wt_fac in u_nodes:
            th = acb(0).modular_theta(acb(8 * a) / q + 4 * I * t_inv)
            s_a += wt_fac * (th[2] ** 3 - th[1] ** 3)
        dual += What[a] * s_a
    lam = direct + dual - W_eval(0) * (t0 ** s) / s
    return (lam * (PI ** s) * s.rgamma()).real

print("Building exact CsCl b(n) table up to N = 4500 by direct 3D cube enumeration...", flush=True)
b_tab = build_cscl_b(4500)
print(f"b(n) built in {time.time() - t_start:.2f}s (b[3]={b_tab[3]}, b[4]={b_tab[4]}, b[8]={b_tab[8]}, b[11]={b_tab[11]})", flush=True)
assert b_tab[3] == -8 and b_tab[4] == 6 and b_tab[8] == 12 and b_tab[11] == -24

ts_rule = tanh_sinh_nodes_weights("0.1", 38)
cc16_rule = clenshaw_curtis_nodes_weights(16)
cc24_rule = clenshaw_curtis_nodes_weights(24)

print("\n=== B0: CsCl T={11} via Tanh-Sinh (splits t0=0.65 & t0=1.35) + Clenshaw-Curtis (t0=0.005) ===", flush=True)
for sig_str, cert_str in [("1.873", "0.007659131428756325957018466"), ("1.893", "-0.007586158173433573748234063")]:
    t1 = time.time()
    v_ts_a = eval_theta_mellin_cscl([11], sig_str, 0.65, ts_rule, b_tab)
    v_ts_b = eval_theta_mellin_cscl([11], sig_str, 1.35, ts_rule, b_tab)
    v_cc24 = eval_theta_mellin_cscl([11], sig_str, 0.005, cc24_rule, b_tab)
    cert = arb(cert_str)
    print(f"  sigma = {sig_str} [{time.time() - t1:.2f}s]:", flush=True)
    print(f"    Tanh-Sinh  (t0=0.65) : {v_ts_a.str(25, radius=True)}", flush=True)
    print(f"    Tanh-Sinh  (t0=1.35) : {v_ts_b.str(25, radius=True)}", flush=True)
    print(f"    Clenshaw-C (t0=0.005): {v_cc24.str(25, radius=True)}", flush=True)
    print(f"    Certified reference  : {cert_str}", flush=True)
    print(f"    |Tanh-Sinh - cert|   : {abs(v_ts_a - cert).upper().str(5)}", flush=True)
    print(f"    |split 0.65 - 1.35|  : {abs(v_ts_a - v_ts_b).upper().str(5)}", flush=True)
    print(f"    |CC_24 - cert|       : {abs(v_cc24 - cert).upper().str(5)}", flush=True)
    assert abs(v_ts_a - cert) < arb("1e-22")
    assert abs(v_ts_a - v_ts_b) < arb("1e-22")
    assert abs(v_cc24 - cert) < arb("1e-18")

print("\n=== B2: CsCl T={7,11,19} via Clenshaw-Curtis (M=16 vs M=24) at split t0=0.005 (N=4142) ===", flush=True)
for sig_str, cert_str in [("2.10", "0.01080173806163369331819664"), ("2.13", "-0.01069616842363858876172503")]:
    t1 = time.time()
    v_cc16 = eval_theta_mellin_cscl([7, 11, 19], sig_str, 0.005, cc16_rule, b_tab)
    v_cc24 = eval_theta_mellin_cscl([7, 11, 19], sig_str, 0.005, cc24_rule, b_tab)
    cert = arb(cert_str)
    print(f"  sigma = {sig_str} [{time.time() - t1:.2f}s]:", flush=True)
    print(f"    Clenshaw-C M=16 (t0=0.005): {v_cc16.str(25, radius=True)}", flush=True)
    print(f"    Clenshaw-C M=24 (t0=0.005): {v_cc24.str(25, radius=True)}", flush=True)
    print(f"    Certified reference       : {cert_str}", flush=True)
    print(f"    |CC_24 - cert|            : {abs(v_cc24 - cert).upper().str(5)}", flush=True)
    print(f"    |CC_24 - CC_16|           : {abs(v_cc24 - v_cc16).upper().str(5)}", flush=True)
    assert abs(v_cc24 - cert) < arb("1e-18")

print(f"\nStep 3b completed cleanly in {time.time() - t_start:.1f}s.", flush=True)
