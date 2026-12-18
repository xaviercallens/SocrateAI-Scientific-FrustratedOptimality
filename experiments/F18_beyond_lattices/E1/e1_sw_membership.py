"""F18 E1: exact Saias-Weingartner membership test for 1D periodic configurations.

P = qZ + R, R subset of Z/q.  a(n) = (2/k) delta_R(n mod q).  F_a = sum a(n) n^-s.
For every primitive character psi of conductor f | q we test whether
    a in span_{Q(zeta_e)} { n -> psi(n/d) [d | n] : d | q/f }        (e = order of psi)
by exact Q-linear algebra on coordinates in the power basis of Q(zeta_e) (python-flint fmpq_mat rank).

Implementation (fast path, all q): a is rational. a lies in the K-span V_psi iff a lies in
W_psi = V_psi intersect Q^q (Q-subspace).  W_psi is computed once per (q, psi) from the Q-matrix M of V_psi:
left null space of the columns with power-basis index j >= 1, applied to the columns j = 0.  W_psi only depends
on the Galois orbit of psi (a rational vector is fixed by Gal(Q(zeta_e)/Q)), so it is computed once per orbit.
Direct path (q <= DIRECT_QMAX): literal test rank([M; a]) == rank(M) for every psi, no orbit reduction.
The two paths are compared; any difference is printed as a disagreement.

Sets tested: H0 (1D controls), H1 (q = 2..200, R = {0, r}, every r prime to q), H2 (q <= 16, every R with 0 in R,
|R| >= 2, up to translation and reflection), H3 (three difference sets).
"""
import sys, json, time
from math import gcd
import flint
from flint import fmpq_mat, fmpz_mat, fmpq, fmpz_poly

H1_QMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 200
H2_QMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 16
OUT = sys.argv[3] if len(sys.argv) > 3 else "e1_results.json"
DIRECT_QMAX = 30
T0 = time.time()


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def delta(R, q):
    d = [0] * q
    for i in R:
        for j in R:
            d[(j - i) % q] += 1
    return d


def pi1(R, q):
    dl = delta(R, q)
    val = {}
    for n in range(q):
        g = gcd(n, q)
        if g in val and val[g] != dl[n]:
            return False
        val[g] = dl[n]
    return True


# ---------- characters ----------
CHAR_CACHE = {}


def primitive_chars(f):
    """list of (label, e, exps) with exps[n] = k such that psi(n) = zeta_e^k, or None if gcd(n,f) > 1."""
    if f in CHAR_CACHE:
        return CHAR_CACHE[f]
    out = []
    if f == 1:
        out.append((1, 1, [0]))
    else:
        E = int(flint.dirichlet_group(f).exponent())
        for m in range(1, f + 1):
            if gcd(m, f) != 1:
                continue
            c = flint.dirichlet_char(f, m)
            if not c.is_primitive():
                continue
            e = int(c.order())
            exps = []
            for n in range(f):
                k = c.chi_exponent(n)
                if k is None:
                    exps.append(None)
                else:
                    kk = int(k) * e
                    assert kk % E == 0
                    exps.append((kk // E) % e)
            out.append((m, e, exps))
    CHAR_CACHE[f] = out
    return out


def galois_orbits(f):
    chars = primitive_chars(f)
    bylabel = {c[0]: c for c in chars}
    seen = set()
    orbits = []
    for (m, e, exps) in chars:
        if m in seen:
            continue
        orb = sorted({pow(m, a, f) if f > 1 else 1 for a in range(1, e + 1) if gcd(a, e) == 1})
        for x in orb:
            assert x in bylabel
            seen.add(x)
        orbits.append((m, e, exps, orb))
    return orbits


POW_CACHE = {}


def power_basis(e):
    """pw[t] = coefficient list (length phi(e)) of x^t mod Phi_e, t = 0 .. 2e-1."""
    if e in POW_CACHE:
        return POW_CACHE[e]
    if e <= 2:
        # Q(zeta_1) = Q(zeta_2) = Q, zeta_2 = -1
        pw = [[(-1) ** t if e == 2 else 1] for t in range(2 * e)]
        POW_CACHE[e] = (1, pw)
        return POW_CACHE[e]
    Phi = fmpz_poly.cyclotomic(e)
    ph = Phi.degree()
    pw = []
    for t in range(2 * e):
        r = fmpz_poly([0] * t + [1]) % Phi
        co = [int(x) for x in r.coeffs()] + [0] * ph
        pw.append(co[:ph])
    POW_CACHE[e] = (ph, pw)
    return POW_CACHE[e]


def build_M(q, f, e, exps):
    """integer matrix rows (d, j0), cols (n, j); n index 0..q-1 stands for residue n, representative n or q."""
    ph, pw = power_basis(e)
    ds = divisors(q // f)
    rows = []
    for d in ds:
        for j0 in range(ph):
            row = [0] * (q * ph)
            for idx in range(q):
                n = idx if idx > 0 else q
                if n % d:
                    continue
                k = exps[(n // d) % f]
                if k is None:
                    continue
                co = pw[j0 + k]
                for j in range(ph):
                    row[idx * ph + j] = co[j]
            rows.append(row)
    return ds, ph, rows


def W_space(q, f, e, exps):
    ds, ph, rows = build_M(q, f, e, exps)
    if ph == 1:
        W = rows
    else:
        rest_T = [[rows[r][idx * ph + j] for r in range(len(rows))] for idx in range(q) for j in range(1, ph)]
        N, nullity = fmpz_mat(rest_T).nullspace()
        nullity = int(nullity)
        if nullity == 0:
            return [], 0
        Nl = N.tolist()
        W = []
        for c in range(nullity):
            vec = [sum(int(Nl[r][c]) * rows[r][idx * ph] for r in range(len(rows))) for idx in range(q)]
            W.append(vec)
    rk = fmpq_mat(W).rank() if W else 0
    return W, rk


def in_space(W, rk, a):
    if rk == 0:
        return all(x == 0 for x in a)
    return fmpq_mat(W + [a]).rank() == rk


def direct_membership(q, a):
    """literal test, every primitive psi separately: rank([M; a_emb]) == rank(M)."""
    hits = []
    for f in divisors(q):
        for (m, e, exps) in primitive_chars(f):
            ds, ph, rows = build_M(q, f, e, exps)
            aemb = [0] * (q * ph)
            for idx in range(q):
                aemb[idx * ph] = a[idx]
            r0 = fmpq_mat(rows).rank()
            r1 = fmpq_mat(rows + [aemb]).rank()
            if r0 == r1:
                hits.append((f, m))
    return hits


Q_SPACES = {}


def spaces_for(q):
    if q in Q_SPACES:
        return Q_SPACES[q]
    sp = []
    for f in divisors(q):
        for (m, e, exps, orb) in galois_orbits(f):
            W, rk = W_space(q, f, e, exps)
            sp.append({"f": f, "label": m, "order": e, "orbit": orb, "W": W, "rk": rk})
    Q_SPACES[q] = sp
    return sp


def D_coeffs(q, a):
    """alpha_d with a(n) = sum_{d|q} alpha_d [d|n]; exact solve on n = divisors; returns None if not consistent."""
    ds = divisors(q)
    B = fmpq_mat([[1 if (n % d == 0) else 0 for n in ds] for d in ds])  # rows d, cols n
    av = fmpq_mat([[a[n % q] for n in ds]])
    alpha = av * B.inv()
    al = [alpha[0, i] for i in range(len(ds))]
    for idx in range(q):
        n = idx if idx > 0 else q
        if sum(al[i] for i, d in enumerate(ds) if n % d == 0) != a[idx]:
            return None
    return {str(d): str(al[i]) for i, d in enumerate(ds) if al[i] != 0}


def flags(R, q):
    g = q
    for r in R:
        g = gcd(g, r)
    Rs = set(R)
    lattice = all(((x + y) % q) in Rs for x in R for y in R)
    return {"proper_subgroup_gcd": g if g > 1 else None, "lattice": lattice}


def classify(R, q, direct=False):
    k = len(R)
    dl = delta(R, q)
    a = [fmpq(2 * dl[i], k) for i in range(q)]
    a_int = [2 * dl[i] for i in range(q)]  # same Q-span membership as a
    hits = []
    for sp in spaces_for(q):
        if in_space(sp["W"], sp["rk"], a_int):
            hits.append({"f": sp["f"], "psi_label": sp["label"], "order": sp["order"], "orbit": sp["orbit"]})
    res = {"q": q, "R": list(R), "k": k, "delta": dl, "pi1": pi1(R, q), "euler": len(hits) > 0, "hits": hits,
           "flags": flags(R, q)}
    if len(hits) > 1:
        res["note"] = "member of more than one E_{q,psi} orbit"
    if any(h["f"] == 1 for h in hits):
        res["D"] = D_coeffs(q, a)
    if direct:
        dh = direct_membership(q, a_int)
        res["direct_hits"] = dh
        fast = sorted((h["f"], x) for h in hits for x in h["orbit"])
        res["direct_agrees"] = (sorted(dh) == fast)
    return res


def canon(R, q):
    best = None
    for sgn in (1, -1):
        S = [(sgn * x) % q for x in R]
        for t in S:
            T = tuple(sorted((x - t) % q for x in S))
            if best is None or T < best:
                best = T
    return best


out = {"H0": [], "H1": [], "H2": [], "H3": [], "disagreements": [], "coverage": {}}
dis = out["disagreements"]

# ---------- H0 controls (1D) ----------
ctrl = {3: {"1": "1", "3": "1"}, 4: {"1": "1", "2": "-1", "4": "2"}, 6: {"1": "1", "2": "-1", "3": "-1", "6": "3"}}
for q, Dexp in ctrl.items():
    r = classify((0, 1), q, direct=True)
    ok = r["euler"] and r.get("D") == Dexp and r["direct_agrees"]
    out["H0"].append({"q": q, "R": [0, 1], "D": r.get("D"), "expected": Dexp, "ok": ok})
# q = 5: a(n) = 1/2([1|n] + 3[5|n]) + 1/2 chi_5(n), chi_5 = (./5)
r5 = classify((0, 1), 5, direct=True)
dl = delta((0, 1), 5)
leg = {0: 0, 1: 1, 4: 1, 2: -1, 3: -1}
ok5 = True
for n in range(1, 6):
    lhs = fmpq(2 * dl[n % 5], 2)
    rhs = fmpq(1, 2) * (1 + (3 if n % 5 == 0 else 0)) + fmpq(leg[n % 5], 2)
    ok5 = ok5 and (lhs == rhs)
# and the old (review) formula 1/2(1 + 5^-s) zeta + 1/2 L must fail at n = 5
old_ok = all(fmpq(2 * dl[n % 5], 2) == fmpq(1, 2) * (1 + (1 if n % 5 == 0 else 0)) + fmpq(leg[n % 5], 2)
             for n in range(1, 6))
out["H0"].append({"q": 5, "R": [0, 1], "corrected_formula_holds_n_1_to_5": ok5, "review_formula_holds": old_ok,
                  "euler": r5["euler"], "ok": ok5 and (not old_ok) and (not r5["euler"]) and r5["direct_agrees"]})
h0ok = all(x["ok"] for x in out["H0"])
print("H0 1D controls:", "PASS" if h0ok else "FAIL", out["H0"], flush=True)
if not h0ok:
    json.dump(out, open(OUT, "w"), indent=1)
    sys.exit(2)

# ---------- H3 ----------
H3 = [(7, (0, 1, 3), 1), (13, (0, 1, 3, 9), 1), (21, (0, 1, 4, 14, 16), 1)]
for q, R, lam in H3:
    k = len(R)
    r = classify(R, q, direct=(q <= DIRECT_QMAX))
    dl = r["delta"]
    is_ds = dl[0] == k and all(dl[n] == lam for n in range(1, q))
    pred = {"1": str(fmpq(2 * lam, k)), str(q): str(fmpq(2 * (k - lam), k))}
    conf = r["euler"] and all(h["f"] == 1 for h in r["hits"]) and r.get("D") == pred
    out["H3"].append({"q": q, "R": list(R), "difference_set": is_ds, "euler": r["euler"], "hits": r["hits"],
                      "D": r.get("D"), "predicted_D": pred, "confirmed": conf, "pi1": r["pi1"],
                      "direct_agrees": r.get("direct_agrees")})
    print("H3", q, R, "diffset", is_ds, "euler", r["euler"], "D", r.get("D"), "pred", pred, "confirmed", conf,
          flush=True)

# ---------- H1 ----------
CRYST = {2, 3, 4, 6}
h1_done = 0
for q in range(2, H1_QMAX + 1):
    tq = time.time()
    for r in range(1, q):
        if gcd(r, q) != 1:
            continue
        res = classify((0, r), q, direct=(q <= DIRECT_QMAX))
        pred = q in CRYST
        e1 = {"q": q, "r": r, "euler": res["euler"], "pi1": res["pi1"], "hits": res["hits"], "D": res.get("D")}
        if res.get("direct_agrees") is False:
            dis.append({"set": "H1", "kind": "fast_vs_direct", "q": q, "r": r})
        if res["euler"] != pred:
            dis.append({"set": "H1", "kind": "SW_vs_list", "q": q, "r": r, "euler": res["euler"]})
        if res["euler"] != res["pi1"]:
            dis.append({"set": "H1", "kind": "SW_vs_pi1", "q": q, "r": r})
        if res["euler"] and any(h["f"] != 1 for h in res["hits"]):
            dis.append({"set": "H1", "kind": "psi_not_1", "q": q, "r": r})
        out["H1"].append(e1)
    h1_done = q
    if q % 20 == 0:
        print(f"H1 q={q} done, elapsed {time.time() - T0:.1f}s (q took {time.time() - tq:.2f}s)", flush=True)
out["coverage"]["H1_qmax_completed"] = h1_done
print("H1 Euler-type (q, r):", [(x["q"], x["r"]) for x in out["H1"] if x["euler"]], flush=True)

# ---------- H2 ----------
h2_done = 0
for q in range(2, H2_QMAX + 1):
    seen = set()
    for mask in range(1 << (q - 1)):
        R = [0] + [i + 1 for i in range(q - 1) if mask >> i & 1]
        if len(R) < 2:
            continue
        c = canon(R, q)
        if c in seen:
            continue
        seen.add(c)
        res = classify(c, q, direct=(q <= 12))
        e2 = {"q": q, "R": list(c), "euler": res["euler"], "pi1": res["pi1"], "hits": res["hits"], "D": res.get("D"),
              "flags": res["flags"]}
        if res.get("direct_agrees") is False:
            dis.append({"set": "H2", "kind": "fast_vs_direct", "q": q, "R": list(c)})
        if res["euler"] != res["pi1"]:
            dis.append({"set": "H2", "kind": "SW_vs_pi1", "q": q, "R": list(c), "euler": res["euler"],
                        "pi1": res["pi1"]})
        if res["euler"] and any(h["f"] != 1 for h in res["hits"]):
            dis.append({"set": "H2", "kind": "psi_not_1", "q": q, "R": list(c)})
        out["H2"].append(e2)
    h2_done = q
    ne = sum(1 for x in out["H2"] if x["q"] == q and x["euler"])
    print(f"H2 q={q}: {len(seen)} classes, {ne} Euler type, elapsed {time.time() - T0:.1f}s", flush=True)
out["coverage"]["H2_qmax_completed"] = h2_done
out["coverage"]["direct_check_qmax"] = {"H1": DIRECT_QMAX, "H2": 12}
out["elapsed_s"] = time.time() - T0
json.dump(out, open(OUT, "w"), indent=0)
print("disagreements:", len(dis), dis[:50], flush=True)
print("H3 confirmed:", sum(1 for x in out["H3"] if x["confirmed"]), "/ 3", flush=True)
print(f"total elapsed {time.time() - T0:.1f}s", flush=True)
