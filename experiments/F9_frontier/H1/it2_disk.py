"""Iterations 2-3: S(12.8) in Arb; |w_h| for the 23 root lattices; kill check (a); certified disk upper bounds.
Lemma D [C]: a zero of Z_L at sigma+it (sigma>12) gives Lambda in T-image with exp(Lambda) = -1/c, so Lambda = w_k and
|w_k| <= S(sigma). S is non-increasing. Hence S(sigma_1) < min_k |w_k|  =>  no zero with Re s >= sigma_1."""
import json, time, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1lib import *
t0 = time.time()
S128 = S_of(arb("12.8"))
print("S(12.8) = sum_p m_p(12.8) =", S128.str(30), " [F8 value 0.6357958272]")
assert abs(S128 - arb("0.6357958272")) < arb("1e-9"), "positive control (F8 value) failed"
SIGLEECH = arb("12.926341700473371443327716103128143")
rows = []; minw = None
for h in HVALS:
    re, im = w_target(h)
    aw = (re * re + im * im).sqrt()
    if h == 0:
        print(f"h=0 (Leech): |w| = {aw.str(8)}  S(12.8) < |w| ? {bool(S128 < aw)}  (negative control: must be False)")
        assert not (S128 < aw)
        continue
    ok = bool(S128 < aw)
    minw = aw if minw is None or aw < minw else minw
    # float root of S = |w| then one Arb check slightly above
    awf = float(aw.mid())
    sx = bisect(lambda s: S_float(s) - awf, 12.0005, 12.9)
    sup = arb(sx) + arb("1e-7")
    Sup = S_of(sup, 60000)
    cert = bool(Sup < aw) and bool(sup < SIGLEECH)
    rows.append(dict(h=h, c=str(c_of(h)), w_re=float(re.mid()), w_im=float(im.mid()), absw=aw.str(20, radius=False),
                     excluded_at_12p8=ok, sigma_disk_up=sup.str(12, radius=False), certified=cert))
    print(f"h={h:2d} c={float(c_of(h)):+9.5f} w={float(re.mid()):+.6f}{'+i pi' if c_of(h)>0 else '     '} |w|={aw.str(12,radius=False)} "
          f"S(12.8)<|w|: {ok}   disk bound: sigma* < {sup.str(10, radius=False)} certified={cert}", flush=True)
print("min |w| over h>=2 =", minw.str(20), "; S(12.8) < min|w| :", bool(S128 < minw), " margin", (minw - S128).str(8))
nl = sum(1 for s, h, c in TABLE if h > 0 and next(r for r in rows if r["h"] == h)["excluded_at_12p8"])
print("METRIC: Niemeier lattices certified with sigma* < 12.8 < sigma_low(Leech):", nl, "of 24")
json.dump(dict(S128=S128.str(30), min_w=minw.str(20), metric=nl, rows=rows), open("it2_disk.json", "w"), indent=1)
print(f"[{time.time()-t0:.0f}s]")
