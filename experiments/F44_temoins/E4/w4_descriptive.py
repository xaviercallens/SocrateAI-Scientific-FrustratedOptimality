"""F44 W4, descriptive only (written after seeing w4_output.txt; not part of the preregistered criterion).
(a) phase split by the sign of a(1)a(2); (b) sensitivity: the zeros dropped by the |Z|<1e-3 filter at N=400000 counted too."""
import re, math
T2 = 2 * math.pi / math.log(2); txt = open("w4_output.txt").read()
sign = {int(m.group(1)): m.group(2) for m in re.finditer(r"naclscr:(\d) a\(1\)=\S+ a\(2\)=\S+ -> (\w+) signs", txt)}
kept = {}; dropped = {}
for m in re.finditer(r"^(naclscr:\d)\s+zeros=.*$", txt, re.M):
    kept[m.group(1)] = [float(x) for x in re.findall(r"\+([0-9.]+)i\(", m.group(0))]
for m in re.finditer(r"^  (naclscr:\d): dropped [0-9.]+\+([0-9.]+)i", txt, re.M):
    dropped.setdefault(m.group(1), []).append(float(m.group(2)))
off = lambda t: t / T2 - round(t / T2)
for grp in ("opposite", "equal"):
    seeds = [s for s in sorted(sign) if sign[s] == grp]
    for label, sets in (("kept", [kept]), ("kept+dropped", [kept, dropped])):
        ts = [t for s in seeds for d in sets for t in d.get("naclscr:%d" % s, [])]
        inb = sum(abs(off(t)) <= 0.1 for t in ts); half = sum(abs(off(t)) >= 0.4 for t in ts)
        print("%-8s signs (seeds %s) %-12s n=%2d  |off|<=0.1: %2d   |off|>=0.4 (near (k+1/2)T2): %2d" % (grp, seeds, label, len(ts), inb, half))
allk = [t for k in kept.values() for t in k]; alld = allk + [t for d in dropped.values() for t in d]
print("pooled kept n=%d in band %d ; pooled kept+dropped n=%d in band %d" % (len(allk), sum(abs(off(t)) <= .1 for t in allk), len(alld), sum(abs(off(t)) <= .1 for t in alld)))
