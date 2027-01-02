"""F50: re-certify every leaf of the F15-W run W3 in Arb / exact rationals.

usage: python -I f50_check.py LEAVES.bin OUT.jsonl [START END] [maxdepth=D] [planted=X] [sball=NUM/DEN] [wrongchart=1] [a=ALO,AHI,A0NEAR]
                                                   [only=KIND]
Closed and infeasible leaves: the F15-H code (../F15_night/H/arbleaf.py, check_leaves.py), unchanged, on
A = [ALO, AHI] of W3. Kind-3 leaves (the dump does not separate them): accepted if every piece of a bisection of the
box passes the H4 near-zone chart test at a0 = 10.744140625 (F15-H near_ok with T0 changed) or the S-ball test below.

S-ball test (new, written from the statement of F15-W RESULT section 2, W3, and H4 Lemmas 1 and 8).
For a unimodular integer U and the basis B (rows) of BCC or FCC of covolume one, B_rep = U B is a basis of the same
lattice. For a Gram matrix G of the box, with C = B_rep^{-1} and K = C G C^T - I: G = B_rep (I + K) B_rep^T. If
k >= ||K||_F and k < 1/2, then S = log(I + K) is symmetric, traceless (det = 1) and
||S||_F <= k + k^2 / (2 (1 - k)); the lattice of G is isometric to L_rep e^{S/2}. The leaf is accepted if that bound
is <= sigma0 = 1/128 for one of the 7 charts. Soundness needs only: U unimodular (checked exactly), B the stated
basis (B B^{-1} = I checked in Arb), upper bounds taken outward. The U are data (from explore/reps.py via certa.rs).
An S-ball leaf proves V_a(L) > V_a(mcc) only for a in (a_c, AHI], through W1 and Lemma W2s (not re-checked here).
"""
import sys
import json
import os
import time
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "F15_night", "H")
sys.path.insert(0, H)
import arbleaf  # noqa
from arbleaf import arb, fq, ab, forms, upper, int_inv3, infeasible_exact, read_leaves, PI  # noqa
import check_leaves as CL  # noqa

ALO = 10.744520942758754   # = 11813725711446 / 2^40 (checked in f50_runlevel.py)
AHI = 10.79296875
arbleaf.T0 = PI * arb(fq(10.744140625))   # near zone of W4 (a0 <= ALO)
CHUNK = 2000

US = [
    ("BCC", [[-1, -1, 1], [-1, 0, 1], [0, -1, 1]]),
    ("FCC", [[-1, -1, 1], [-1, 0, 0], [-1, 0, 1]]),
    ("FCC", [[-1, -1, 1], [-1, 0, 0], [0, -1, 0]]),
    ("FCC", [[-1, -1, 1], [-1, 0, 0], [0, 0, -1]]),
    ("FCC", [[-1, -1, 1], [-1, 0, 0], [0, 0, 1]]),
    ("FCC", [[-1, -1, 1], [0, 0, -1], [-1, 0, 0]]),
    ("FCC", [[-1, -1, 1], [0, 0, -1], [-1, 0, 1]]),
]


def bct(x, y):
    """basis rows (x,0,0), (0,x,0), (x/2,x/2,y/2) and its inverse; checks det = 1 and B Binv = I in Arb."""
    z = arb(0)
    B = [[x, z, z], [z, x, z], [x / 2, x / 2, y / 2]]
    Bi = [[1 / x, z, z], [z, 1 / x, z], [-1 / y, -1 / y, 2 / y]]
    for i in range(3):
        for j in range(3):
            s = sum((B[i][m] * Bi[m][j] for m in range(3)), arb(0))
            assert (s - (1 if i == j else 0)).contains(0) and float(abs(s - (1 if i == j else 0)).upper()) < 1e-30
    d = x * x * y / 2
    assert d.contains(1) and float(abs(d - 1).upper()) < 1e-30
    return B, Bi


def charts(wrong=False):
    c = arb(2).root(3)                 # 2^(1/3)
    out = []
    for name, u in US:
        if wrong:                      # control: the mcc basis BCT(x = 2^(1/4), y = 2^(1/2)), covolume one
            x = arb(2).root(4)
            y = 2 / (x * x)
        elif name == "BCC":
            x, y = c, c
        else:
            x, y = c.sqrt(), c * c     # 2^(1/6), 2^(2/3)
        _, Bi = bct(x, y)
        ui = int_inv3(u)               # asserts |det| = 1 and U^{-1} U = I exactly
        out.append([[sum((Bi[r][m] * ui[m][cc] for m in range(3)), arb(0)) for cc in range(3)] for r in range(3)])
    return out


SIGMA0 = arb(1) / 128
SCHARTS = charts()


def sball_ok(lo, hi):
    pb = [ab(lo[j], hi[j]) for j in range(5)]
    X, d = forms(pb, order2=False)
    if not (d.v > 0):
        return False
    g33 = X[2].v
    G = [[pb[0], pb[2], pb[3]], [pb[2], pb[1], pb[4]], [pb[3], pb[4], g33]]
    for C in SCHARTS:
        k2 = arb(0)
        for i in range(3):
            for j in range(3):
                s = arb(0)
                for a_ in range(3):
                    for b_ in range(3):
                        s += C[i][a_] * C[j][b_] * G[a_][b_]
                k2 += upper(abs(s - (1 if i == j else 0))) ** 2
        kk = upper(k2.sqrt())
        if not (kk < arb("0.5")):
            continue
        if upper(kk + kk * kk / (2 * (1 - kk))) <= SIGMA0:
            return True
    return False


def local_rec(lo, hi, depth, maxdepth, cnt):
    if arbleaf.near_ok(lo, hi):
        cnt["near"] += 1
        return True
    if sball_ok(lo, hi):
        cnt["sball"] += 1
        return True
    if depth >= maxdepth:
        return False
    j = max(range(5), key=lambda k: hi[k] - lo[k])
    b1, b2 = CL.split_box(lo, hi, j)
    return local_rec(b1[0], b1[1], depth + 1, maxdepth, cnt) and local_rec(b2[0], b2[1], depth + 1, maxdepth, cnt)


def main():
    global SIGMA0, SCHARTS, ALO, AHI
    path, out = sys.argv[1], sys.argv[2]
    rest = [a for a in sys.argv[3:] if "=" not in a]
    opts = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
    maxdepth = int(opts.get("maxdepth", 10))
    shift = arb(opts["planted"]) if "planted" in opts else None
    only = int(opts["only"]) if "only" in opts else None
    if "sball" in opts:
        n, d = opts["sball"].split("/")
        SIGMA0 = arb(int(n)) / int(d)
    if "a" in opts:                    # positive control on a T1 run: a=ALO,AHI,A0NEAR
        ALO, AHI, a0 = (float(x) for x in opts["a"].split(","))
        arbleaf.T0 = PI * arb(fq(a0))
    if "wrongchart" in opts:
        SCHARTS = charts(wrong=True)
    leaves = list(read_leaves(path))
    start = int(rest[0]) if rest else 0
    end = int(rest[1]) if len(rest) > 1 else len(leaves)
    done = set()
    if os.path.exists(out):
        for l in open(out):
            done.add(json.loads(l)["chunk"])
    scale = [1.0] * 5
    ctxs = {}
    for c0 in range(start, end, CHUNK):
        if c0 in done:
            continue
        t = time.time()
        st = {"chunk": c0, "n": 0, "closed": 0, "closed_ok": 0, "closed_direct": 0, "infeasible": 0, "infeasible_ok": 0,
              "infeasible_direct": 0, "local": 0, "local_ok": 0, "near_direct": 0, "sball_direct": 0, "local_split": 0,
              "failed_idx": []}
        cst = {"nodes": 0, "minmargin": float("inf")}
        for i, lo, hi, kind in leaves[c0:min(c0 + CHUNK, end)]:
            if only is not None and kind != only:
                continue
            st["n"] += 1
            if kind == 1:
                st["closed"] += 1
                n0 = cst["nodes"]
                if CL.closed_rec(ALO, AHI, lo, hi, 0, maxdepth, ctxs, cst, shift):
                    st["closed_ok"] += 1
                    st["closed_direct"] += cst["nodes"] == n0 + 1
                else:
                    st["failed_idx"].append(i)
            elif kind == 2:
                st["infeasible"] += 1
                if infeasible_exact(lo, hi):
                    st["infeasible_ok"] += 1
                    st["infeasible_direct"] += 1
                elif CL.pred_rec(lambda l, h: infeasible_exact(l, h) is not None, lo, hi, 0, maxdepth, scale):
                    st["infeasible_ok"] += 1
                else:
                    st["failed_idx"].append(i)
            elif kind == 3:
                st["local"] += 1
                cnt = {"near": 0, "sball": 0}
                if local_rec(lo, hi, 0, maxdepth, cnt):
                    st["local_ok"] += 1
                    if cnt["near"] + cnt["sball"] == 1:
                        st["near_direct"] += cnt["near"]
                        st["sball_direct"] += cnt["sball"]
                    else:
                        st["local_split"] += 1
                else:
                    st["failed_idx"].append(i)
            else:
                raise ValueError(kind)
        st.update({k: cst[k] for k in cst})
        st["seconds"] = round(time.time() - t, 1)
        with open(out, "a") as f:
            f.write(json.dumps(st) + "\n")
        print(json.dumps({k: v for k, v in st.items() if k != "failed_idx"}), flush=True)


if __name__ == "__main__":
    main()
