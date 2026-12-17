"""F18 E2: independent brute force for 1D configurations P = qZ + R.

No use of delta_R: for each base point r_i of R we count the points p of P with |p - r_i| = n, for n <= NMAX,
by testing membership p mod q in R.  a(n) = (1/k) * total.  Exact rational arithmetic (Fraction).
Then c = a * mu (Dirichlet division by zeta).  Checks:
  Euler-type R (from E1): c(n) = 0 for every n <= NMAX with n not dividing q, and c(d) = alpha_d (E1's D) for d | q.
  Non-Euler R (sample): c(n) != 0 for some n <= NMAX with n not dividing q.
Sample of non-Euler sets: random.Random(18).sample(sorted(H2 set with Pi1 false), 200), H2 set = every R in Z/q,
q <= 16, 0 in R, |R| >= 2, up to translation and reflection (same canonical form as E1), Pi1 recomputed here.
Also: H0 q = 5 corrected formula a = 1/2(1 + 3*5^-s) zeta + 1/2 L(s,(./5)), checked for n <= NMAX.
"""
import sys, json, random, time
from math import gcd
from fractions import Fraction

E1_JSON = sys.argv[1]
OUT = sys.argv[2]
NMAX = 2000
T0 = time.time()


def mobius_list(N):
    mu = [1] * (N + 1)
    mu[0] = 0
    isp = [True] * (N + 1)
    for p in range(2, N + 1):
        if isp[p]:
            for m in range(2 * p, N + 1, p):
                isp[m] = False
            for m in range(p, N + 1, p):
                mu[m] = -mu[m]
            for m in range(p * p, N + 1, p * p):
                mu[m] = 0
    return mu


MU = mobius_list(NMAX)


def brute_a(R, q):
    Rs = set(x % q for x in R)
    k = len(R)
    tot = [0] * (NMAX + 1)
    for ri in R:
        for n in range(1, NMAX + 1):
            if (ri + n) % q in Rs:
                tot[n] += 1
            if (ri - n) % q in Rs:
                tot[n] += 1
    return [Fraction(t, k) for t in tot]


def div_zeta(a):
    c = [Fraction(0)] * (NMAX + 1)
    for d in range(1, NMAX + 1):
        if a[d] == 0:
            continue
        for m in range(1, NMAX // d + 1):
            if MU[m]:
                c[d * m] += a[d] * MU[m]
    return c


def delta_free_pi1(R, q):
    # Pi1 recomputed from the definition (difference counts), independent of E1's code
    cnt = [0] * q
    for i in R:
        for j in R:
            cnt[(j - i) % q] += 1
    val = {}
    for n in range(q):
        g = gcd(n, q)
        if val.setdefault(g, cnt[n]) != cnt[n]:
            return False
    return True


def canon(R, q):
    best = None
    for sgn in (1, -1):
        S = [(sgn * x) % q for x in R]
        for t in S:
            T = tuple(sorted((x - t) % q for x in S))
            if best is None or T < best:
                best = T
    return best


e1 = json.load(open(E1_JSON))
out = {"euler_checked": [], "nonEuler_checked": [], "disagreements": [], "NMAX": NMAX}
dis = out["disagreements"]

# Euler-type R from E1 (H1, H2, H3), deduplicated by (q, canonical R)
eul = {}
for x in e1["H1"]:
    if x["euler"]:
        eul[(x["q"], canon((0, x["r"]), x["q"]))] = x
for x in e1["H2"]:
    if x["euler"]:
        eul[(x["q"], tuple(x["R"]))] = x
for x in e1["H3"]:
    if x["euler"]:
        eul[(x["q"], canon(x["R"], x["q"]))] = x
for (q, R), x in sorted(eul.items()):
    a = brute_a(R, q)
    c = div_zeta(a)
    off = [n for n in range(1, NMAX + 1) if q % n and c[n] != 0]
    D = {int(k): Fraction(v) for k, v in (x.get("D") or {}).items()}
    on_ok = all(c[d] == D.get(d, 0) for d in range(1, q + 1) if q % d == 0)
    ok = (not off) and on_ok and x.get("D") is not None
    out["euler_checked"].append({"q": q, "R": list(R), "ok": ok, "first_offdiv_nonzero": off[:3]})
    if not ok:
        dis.append({"kind": "E1_euler_but_brute_fails", "q": q, "R": list(R), "off": off[:3], "on_ok": on_ok})
print(f"Euler-type sets checked: {len(out['euler_checked'])}, failures: "
      f"{sum(1 for x in out['euler_checked'] if not x['ok'])}, elapsed {time.time() - T0:.1f}s", flush=True)

# sample of Pi1-false sets from the H2 set
H2set = []
for q in range(2, 17):
    seen = set()
    for mask in range(1 << (q - 1)):
        R = [0] + [i + 1 for i in range(q - 1) if mask >> i & 1]
        if len(R) < 2:
            continue
        c = canon(R, q)
        if c not in seen:
            seen.add(c)
            H2set.append((q, c))
pi1_false = sorted(x for x in H2set if not delta_free_pi1(x[1], x[0]))
sample = random.Random(18).sample(pi1_false, 200) if len(pi1_false) > 200 else pi1_false
out["H2_set_size"] = len(H2set)
out["pi1_false_count"] = len(pi1_false)
e1_h2 = {(x["q"], tuple(x["R"])): x for x in e1["H2"]}
for (q, R) in sample:
    a = brute_a(R, q)
    c = div_zeta(a)
    off = [n for n in range(1, NMAX + 1) if q % n and c[n] != 0]
    e1x = e1_h2.get((q, R))
    ok = bool(off) and e1x is not None and not e1x["euler"]
    out["nonEuler_checked"].append({"q": q, "R": list(R), "ok": ok, "first_offdiv_nonzero": off[:3],
                                    "E1_euler": None if e1x is None else e1x["euler"]})
    if not ok:
        dis.append({"kind": "nonEuler_sample_mismatch", "q": q, "R": list(R), "off": off[:3],
                    "E1_euler": None if e1x is None else e1x["euler"]})
print(f"Pi1-false sets: {len(pi1_false)} (H2 set {len(H2set)}), sampled {len(sample)}, failures: "
      f"{sum(1 for x in out['nonEuler_checked'] if not x['ok'])}, elapsed {time.time() - T0:.1f}s", flush=True)

# H0 q = 5 corrected formula, n <= NMAX
a5 = brute_a((0, 1), 5)
leg = {0: 0, 1: 1, 4: 1, 2: -1, 3: -1}
f5 = all(a5[n] == Fraction(1, 2) * (1 + (3 if n % 5 == 0 else 0)) + Fraction(leg[n % 5], 2)
         for n in range(1, NMAX + 1))
out["H0_q5_corrected_formula_n_le_2000"] = f5
print("H0 q=5 corrected formula holds for n <= 2000:", f5, flush=True)
out["elapsed_s"] = time.time() - T0
json.dump(out, open(OUT, "w"), indent=0)
print("disagreements:", len(dis), dis[:20], flush=True)
print(f"total elapsed {time.time() - T0:.1f}s", flush=True)
