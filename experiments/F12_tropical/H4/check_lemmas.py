"""float sanity checks (Tier X) of Lemma 3 and Lemma 8 and of the theorem at a few lattices. Not part of the proof."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.linalg import expm, logm
from common import *
rng = np.random.default_rng(5)
ALL = shell_vectors(B0, 30.0, n=7); ALLd = shell_vectors(B0d, 30.0, n=7)
Yall = np.array([y for _, _, y in ALL]); Zall = np.array([y for _, _, y in ALLd])
def V(S, t):
    P = expm(S); Pi = expm(-S)
    return np.exp(-t * np.einsum('ni,ij,nj->n', Yall, P, Yall)).sum() + np.exp(-t * np.einsum('ni,ij,nj->n', Zall, Pi, Zall)).sum()
worst3 = np.inf; worstE = np.inf
for a in (12.0, 20.0, 24.0, 40.0):
    t = math.pi * a
    Tt = 2 * sum(r2 * math.exp(-t * (r2 - N0)) for r2, _, _ in ALL if r2 > N0 + 1e-9)
    for _ in range(300):
        S = S_from(*(rng.normal(size=5) * rng.choice([0.003, 0.02, 0.08])))
        sig = np.abs(np.linalg.eigvalsh(S)).max(); h = math.exp(sig) - 1 - sig; ph = h / sig ** 2
        P = expm(S); Pi = expm(-S)
        E = [N0 - y @ P @ y for y in YP] + [N0 - z @ Pi @ z for z in ZD]
        x = [-(y @ S @ y) for y in YP] + [z @ S @ z for z in ZD]
        lowE = [x[k] - ph * np.sum((S @ yy) ** 2) for k, yy in enumerate(YP + ZD)]
        worstE = min(worstE, min(E[k] - lowE[k] for k in range(8)))
        lhs = (V(S, t) - V(np.zeros((3, 3)), t)) * math.exp(t * N0) / 2
        rhs = sum(math.exp(t * e) for e in E) - 8 - t * h * Tt / 2
        worst3 = min(worst3, (lhs - rhs) / max(abs(lhs), 1e-300))
print("Lemma 3(i): min over samples of E_k - lower bound =", worstE, "(must be >= 0 up to rounding)")
print("Lemma 3(ii): min over samples of (LHS - RHS)/|LHS| =", worst3, "(must be >= 0 up to rounding)")
# Lemma 8
w8 = np.inf
for _ in range(300):
    S = S_from(*(rng.normal(size=5) * 0.05)); lam = math.exp(rng.normal() * 0.1)
    Pm = expm(S) * lam                    # C G C^T * N0 = (I + K), any positive multiple
    K = Pm - np.eye(3); k = np.linalg.norm(K)
    K0 = K - np.trace(K) / 3 * np.eye(3)
    w8 = min(w8, k ** 2 / (2 * (1 - k)) - np.linalg.norm(S - K0))
print("Lemma 8: min of bound - ||S - K0||_F =", w8, "(must be >= 0)")
# theorem at a few lattices (full sums)
def Vlat(B, t):
    Bd = np.linalg.inv(B).T
    return sum(math.exp(-t * r2) for r2, _, _ in shell_vectors(B, 12.0, n=6)) + sum(math.exp(-t * r2) for r2, _, _ in shell_vectors(Bd, 12.0, n=6))
def bct(A, C):
    sa, sc = math.sqrt(A), math.sqrt(C); return np.array([[sa, 0, 0], [0, sa, 0], [sa / 2, sa / 2, sc / 2]])
for a in (20.0, 24.0, 60.0):
    t = math.pi * a; v0 = Vlat(B0, t)
    out = [("FCC", Vlat(bct(2 ** (1 / 3), 2 ** (4 / 3)), t) / v0), ("BCC", Vlat(bct(2 ** (2 / 3), 2 ** (2 / 3)), t) / v0)]
    rmin = min(Vlat(np.linalg.qr(rng.normal(size=(3, 3)))[0] @ expm(S_from(*(rng.normal(size=5) * 0.05))) @ B0.T, t) / v0 for _ in range(200))
    print(f"a={a}: V(FCC)/V(mcc)={out[0][1]:.6f} V(BCC)/V(mcc)={out[1][1]:.6f} min over 200 random near-mcc lattices={rmin:.9f}")
