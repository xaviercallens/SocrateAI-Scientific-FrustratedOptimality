"""F21 verifier, rigour detail of the producer's winding(): (a) is the polygon closed in floating point (last point of a side
== first point of the next)?  (b) the run-1 failure: Arb enclosure of Z over one boundary segment for (hs, Kseg) = (1e-3, 16)
vs (1e-3, 64), at the control C1.  Own code except tau (verifier's table).
Usage: python3 -I v5_contour_closure.py <tau.json> <e1b_results.json>"""
import sys, json
from flint import arb, acb, ctx
TAU = json.load(open(sys.argv[1])); P = json.load(open(sys.argv[2]))
sq = [P["controls"]["C1"]] + P["HA1"] + P["zeros"]["0"]["certified"] + P["zeros"]["2"]["certified"]
gaps = []
for z in sq:
    s0 = complex(z["re"], z["im"]); hs = z["half_side"]
    cs = [s0 + complex(-hs, -hs), s0 + complex(hs, -hs), s0 + complex(hs, hs), s0 + complex(-hs, hs)]
    for Kseg in (64, 256):
        for c in range(4):
            p, q = cs[c], cs[(c + 1) % 4]
            end = p + (q - p) * Kseg / Kseg
            gaps.append(abs(end - q))
print("corner gaps |p + (q-p) - q| over all certified squares: max =", max(gaps), " number non-zero:", sum(g > 0 for g in gaps), "of", len(gaps))
print("overlap of each segment ball beyond its endpoints: 0.001 * half segment length >=", 0.001 * 1e-3 / 256)
ctx.prec = 200
N = 500
def Zh(s, h, sig_min):
    K = arb(65520) / 691
    tail = 2 * arb(N) ** (7 - sig_min) / (sig_min - 7)
    ld = sum((TAU[n] * acb(n) ** (-s) for n in range(1, N + 1)), acb(0)) + acb(arb(0, tail), arb(0, tail))
    return K * s.zeta() * (s - 11).zeta() + (24 * h - K) * ld
z = P["controls"]["C1"]; re, im, hs = z["re"], z["im"], 1e-3
for Kseg in (16, 64):
    rad = (2 * hs / Kseg) / 2 * 1.001
    mid = complex(re - hs + hs / Kseg, im - hs)             # first segment of the bottom side
    b = Zh(acb(arb(mid.real, rad), arb(mid.imag, rad)), 0, arb(re) - arb(hs) * arb("1.1"))
    c = Zh(acb(mid.real, mid.imag), 0, arb(re) - arb(hs) * arb("1.1"))
    print(f"C1, Kseg = {Kseg}: |Z(mid)| = {float(abs(c).mid()):.4g}; enclosure radius of Z over the segment ball: re {float(b.real.rad()):.4g}, im {float(b.imag.rad()):.4g};"
          f" ball contains 0: {b.contains(0)}")
