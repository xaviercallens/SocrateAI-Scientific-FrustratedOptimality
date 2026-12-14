"""Final table: certified brackets for sigma*(L), all 24 Niemeier lattices; metric; certified ordering checks."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
ctx.prec = 256
from niemeier import TABLE, HVALS, c_of
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext
getcontext().prec = 90
def dn(x, d): return str(Decimal(x).quantize(Decimal(1).scaleb(-d), rounding=ROUND_FLOOR))
def upr(x, d): return str(Decimal(x).quantize(Decimal(1).scaleb(-d), rounding=ROUND_CEILING))
# Stored strings are decimal roundings (15 or 45 digits) of the certified points; the table rounds lower ends DOWN and upper
# ends UP at a coarser digit (10 resp. 33 decimals), which is sound because exclusion/existence are monotone statements.
LEECH_LOW = arb("12.926341700473371443327716103128143"); LEECH_UP = arb("12.926341700473371443327716103128569")
cl = json.load(open("it4_closed.json")); up = {r["h"]: r["sigma_up"] for r in json.load(open("it7_upper_tight.json"))}
up0 = {r["h"]: r["sigma_up"] for r in json.load(open("it7_upper.json"))}
lo = {r["h"]: r["sigma_low"] for r in json.load(open("it8_lower.json"))}
X = {r["h"]: r["sigma_hull_X"] for r in json.load(open("it6_hullX.json"))}
disk = {r["h"]: r["sigma_disk_up"] for r in json.load(open("it2_disk.json"))["rows"]}
B = {0: (LEECH_LOW, LEECH_UP, "F8-A3")}
for h, k in ((2, "h=2"), (3, "h=3")):
    B[h] = (arb(dn(cl[k]["s_neg"], 33)), arb(upr(cl[k]["s_pos"], 33)), "closed form + Lemma PM")
    assert cl[k]["lemma"]["ok"]
    assert arb(lo[h]) < B[h][0] and B[h][1] < arb(up0[h]) and B[h][1] < arb(disk[h])   # consistency of the three methods
for h in HVALS:
    if h >= 4:
        B[h] = (arb(dn(lo[h], 10)), arb(upr(up[h], 10)), "Krawczyk / hull")
        assert B[h][0] < B[h][1] < arb(disk[h]) and float(up[h]) <= float(up0[h]) + 1e-12
print("| root system | h | c(h) | sigma_low [B] | sigma_up [B] | width | method |"); print("|---|---|---|---|---|---|---|")
n = 0
for s, h, c in sorted(TABLE, key=lambda r: r[1]):
    a, b, m = B[h]
    n += int(h > 0 and bool(b < LEECH_LOW))
    d = 35 if h in (0, 2, 3) else 12
    print(f"| {s} | {h} | {float(c):+.6f} | {a.str(d, radius=False)} | {b.str(d, radius=False)} | {float((b-a).upper()):.1e} | {m} |")
print("METRIC (lattices with certified sigma_up < sigma_low(Leech)):", n, "of 24")
order = sorted(HVALS, key=lambda h: -float(B[h][0].mid()))
ok = all(bool(B[order[i]][0] > B[order[i + 1]][1]) for i in range(len(order) - 1))
print("order of distinct theta series by sigma* (decreasing):", order)
print("every consecutive pair separated by certified brackets (sigma_low(next higher) > sigma_up(lower)):", ok)
json.dump(dict(metric=n, order=order, strictly_certified_order=ok,
               brackets={h: [B[h][0].str(40, radius=False), B[h][1].str(40, radius=False)] for h in HVALS}), open("final_table.json", "w"), indent=1)
