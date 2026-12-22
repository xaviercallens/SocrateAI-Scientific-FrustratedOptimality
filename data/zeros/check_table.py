"""Standalone verifier of the certified zero table (P3). python-flint (Arb) only; it reads data/zeros/*.json and
re-derives every Rouche certificate from the crystal's theta series alone. It never imports or runs the search code.

For each entry it recomputes, at 300 bits:
  Lambda(s) = int_1^T [ t^(s-1)(Theta(t)-1) + t^(-s-1) Theta(1/t) ] dt - 1/s   (+ 1/(s-3/2) when Theta is self-dual),
  F(s) = pi^s Lambda(s) / Gamma(s), F'(c) by a central difference of step e with the Cauchy error M e^2/(R1-e)^3,
and checks Rouche on the closed disc |s-c| <= r:   |F(c)| + M r^2/(R1(R1-r)) + err_D r  <  (|F'(c)| - err_D) r,
with M an upper bound of |F| on |s-c| <= R1, taken as the Z^3 Epstein value at Re c - R1 (valid because |a(n)| <= r3(n)
in these coordinates). It also checks that the claimed radius, multiplicity 1, Re(c) - r > 3/2, the file sha256 of
each certificate, and the derived columns (t/T and the offset) are consistent with the centre.
The integral tail beyond T = 200 is bounded by 100 T^3 exp(-3 pi T / 16) (bound of F22c PREREG, reused, not re-derived
here; at T = 200 it is below 1e-42 and no verdict depends on its exact form).

Usage: <python-flint>/python3 -I check_table.py [dir]        exit 0 all certified, 1 a check failed, 2 bad input.
Mutation test: check_table.py --mutants [dir]  builds 10 falsified copies in a temporary directory and requires that
every one of them be rejected."""
import sys, os, json, hashlib, tempfile, shutil
from flint import arb, acb, ctx
ctx.prec = 300

ROOT = os.path.dirname(os.path.abspath(__file__))
T = 200
HALF, H32 = acb(1) / 2, acb(3) / 2

def th(x):
    v = acb(0).modular_theta(acb(0, 1) * x)      # nome exp(-pi x)
    return v[1], v[2], v[3]                      # th2, th3, th4

def Theta(kind, t):
    if kind == "nacl": return th(t)[2] ** 3
    if kind == "diamond": t2, t3, t4 = th(t); return (t3 ** 3 + t4 ** 3 + t2 ** 3) / 2
    t2, t3, t4 = th(4 * t)
    if kind == "cscl": return t3 ** 3 - t2 ** 3
    if kind == "zns": return (t3 ** 3 + t4 ** 3 - t2 ** 3) / 2
    if kind == "z3": return th(t)[1] ** 3
    raise SystemExit("unknown crystal " + kind)

def ThetaInv(kind, t):                            # Theta(1/t) through the Jacobi transformation
    if kind == "nacl": return t ** H32 * th(t)[0] ** 3
    t2, t3, t4 = th(t / 4); f = (t / 4) ** H32
    if kind == "cscl": return f * (t3 ** 3 - t4 ** 3)
    if kind == "zns": return f * (t3 ** 3 + t2 ** 3 - t4 ** 3) / 2
    return None                                   # self-dual kinds use the Theta(t) branch below

SELFDUAL = ("diamond", "z3")

def F(kind, s):
    s = acb(s); PI = arb.pi()
    TAIL = 100 * arb(T) ** 3 * (-3 * PI * T / 16).exp()
    def f(t, analytic):
        lt = t.log(analytic=analytic)
        if kind in SELFDUAL:
            return (((s - 1) * lt).exp() + ((HALF - s) * lt).exp()) * (Theta(kind, t) - 1)
        return ((s - 1) * lt).exp() * (Theta(kind, t) - 1) + ((-s - 1) * lt).exp() * ThetaInv(kind, t)
    I = acb.integral(f, 1, T, rel_tol=arb(2) ** -200, abs_tol=arb(2) ** -260)
    I += acb(arb(0, TAIL.upper()), arb(0, TAIL.upper()))
    lam = I - 1 / s
    if kind in SELFDUAL: lam -= 1 / (H32 - s)
    return lam * (PI ** s) * s.rgamma()

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

def check_entry(kind, z, root):
    out = []
    r = arb(z["radius"]); R1 = arb(z["rouche"]["R1"]); e = arb(z["rouche"]["e"])
    c = acb(arb(z["centre_re"]), arb(z["centre_im"]))
    if z["multiplicity"] != 1: out.append("multiplicity != 1")
    if not bool(r <= arb(10) ** -8 * arb("1.000001")): out.append("radius > 1e-8")
    if not bool(c.real - r > H32.real): out.append("disc not inside Re s > 3/2")
    sig = c.real - R1
    # the Cauchy majorant M = zeta_{Z^3}(sigma) is only valid while the whole disc |s-c| <= R1 stays in the region of
    # absolute convergence; without this guard an inflated R1 would silently produce a meaningless M (mutant 5).
    if not bool(sig > arb("1.51")): out.append("Cauchy disc leaves Re s > 1.51: Re c - R1 = %s" % sig.str(6))
    if not bool(R1 > r): out.append("R1 <= r")
    if out: return out, arb(0), arb(0)
    M = arb(F("z3", acb(sig)).real.upper())
    fc = F(kind, c); D = (F(kind, c + e) - F(kind, c - e)) / (2 * e)
    errD = M * e ** 2 / (R1 - e) ** 3
    lhs = abs(fc) + M * r ** 2 / (R1 * (R1 - r)) + errD * r
    rhs = (abs(D) - errD) * r
    if not bool(lhs < rhs): out.append("Rouche fails: lhs=%s rhs=%s" % (lhs.str(6), rhs.str(6)))
    cert = z["certificate"]
    p = os.path.join(root, "..", "..", cert["file"])
    if not os.path.exists(p) or sha(p) != cert["sha256"]: out.append("certificate sha256 mismatch: " + cert["file"])
    d = z.get("derived", {})
    if "T" in d:
        t = arb(z["centre_im"]) / arb(d["T"]); k = arb(d["t_over_T"])
        if not bool(abs(t - k) < arb("1e-5")): out.append("derived t/T wrong")
        if not bool(abs(t - arb(round(float(t.mid()))) - arb(d["offset_to_nearest_multiple"])) < arb("1e-5")): out.append("derived offset wrong")
    return out, lhs, rhs

def run(d):
    bad = 0; n = 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".json") or fn == "completeness.json": continue
        tab = json.load(open(os.path.join(d, fn))); kind = tab["crystal"]
        for z in tab["zeros"]:
            n += 1
            try: errs, lhs, rhs = check_entry(kind, z, d)
            except Exception as ex: errs, lhs, rhs = ["exception: %s" % ex], None, None
            s = "%s %s + %si" % (kind, z["centre_re"][:16], z["centre_im"][:16])
            if errs: bad += 1; print("REJECT  %-46s %s" % (s, "; ".join(errs)))
            else: print("ACCEPT  %-46s lhs=%s < rhs=%s" % (s, lhs.str(6), rhs.str(6)))
    print("%d entries, %d rejected" % (n, bad))
    return bad

def mutants(d):
    muts = [("centre_re shifted by 1e-6", lambda t: t["zeros"][0].__setitem__("centre_re", str(float(t["zeros"][0]["centre_re"]) + 1e-6))),
            ("centre_im shifted by 1e-6", lambda t: t["zeros"][0].__setitem__("centre_im", str(float(t["zeros"][0]["centre_im"]) + 1e-6))),
            ("radius 1e-4", lambda t: t["zeros"][0].__setitem__("radius", "1e-4")),
            ("multiplicity 2", lambda t: t["zeros"][0].__setitem__("multiplicity", 2)),
            ("R1 enlarged to 2.0", lambda t: t["zeros"][0]["rouche"].__setitem__("R1", "2.0")),
            ("certificate sha256 altered", lambda t: t["zeros"][0]["certificate"].__setitem__("sha256", "0" * 64)),
            ("derived t/T falsified", lambda t: t["zeros"][0].get("derived", {}).__setitem__("t_over_T", "0.000000")),
            ("derived offset falsified", lambda t: t["zeros"][0].get("derived", {}).__setitem__("offset_to_nearest_multiple", "+0.400000")),
            ("centre moved below 3/2", lambda t: t["zeros"][0].__setitem__("centre_re", "1.4")),
            ("crystal relabelled", lambda t: t.__setitem__("crystal", {"nacl": "cscl", "cscl": "zns", "zns": "nacl", "diamond": "nacl"}[t["crystal"]])),
    ]
    files = [f for f in sorted(os.listdir(d)) if f.endswith(".json") and f != "completeness.json"]
    ok = True
    for i, (name, f) in enumerate(muts):
        tmp = tempfile.mkdtemp()
        for fn in files: shutil.copy(os.path.join(d, fn), tmp)
        target = files[i % len(files)]
        t = json.load(open(os.path.join(tmp, target)))
        try: f(t)
        except Exception: pass
        json.dump(t, open(os.path.join(tmp, target), "w"))
        rejected = run_quiet(tmp, target)      # certificate paths stay resolved against the real repository
        print("mutant %2d (%-28s) on %-12s -> %s" % (i + 1, name, target, "rejected" if rejected else "ACCEPTED (BAD)"))
        ok &= rejected
        shutil.rmtree(tmp, ignore_errors=True)
    print("mutation test", "PASS (%d/%d rejected)" % (len(muts), len(muts)) if ok else "FAIL")
    return 0 if ok else 1

def run_quiet(d, fn):
    tab = json.load(open(os.path.join(d, fn)))
    for z in tab["zeros"]:
        try: errs, _, _ = check_entry(tab["crystal"], z, ROOT)
        except Exception: errs = ["exception"]
        if errs: return True
    return False

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    d = args[0] if args else ROOT
    sys.exit(mutants(d) if "--mutants" in sys.argv else (1 if run(d) else 0))
