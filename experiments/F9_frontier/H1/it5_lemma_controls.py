"""Controls for Lemma PM (cover). Negative: the same cover applied to the FALSE claim 'max at theta = pi' at small sigma for p = 2
must fail; and an [X] grid check that the true argmax then is not pi. Positive: [X] grid argmax at the two brackets is pi."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1lib import *
from it4_closed import lemma_cover, Q_encl
for sg in ("12.19", "12.0", "11.8", "11.6", "11.4", "11.2"):
    r, n, wst = lemma_cover(2, arb(sg), K=200, maxn=4000)
    sf = float(sg); g = [(lf(2, sf, 2 * math.pi * i / 20000).real, i) for i in range(20000)]
    mx = max(g); thmax = 2 * math.pi * mx[1] / 20000
    q0 = Q_encl(2, arb(sg), arb(0), 200)
    print(f"p=2 sigma={sg}: cover {'holds' if r else 'FAILS'} ({n} boxes); Q(0) = {q0.str(8)}; [X] grid argmax theta = {thmax:.5f} (pi = {math.pi:.5f}), max - value(pi) = {mx[0]-lf(2,sf,math.pi).real:.3e}")
for p in (2, 3, 5, 7):
    for sf in (12.19412678602763, 12.56907475897405):
        g = max((lf(p, sf, 2 * math.pi * i / 20000).real, i) for i in range(20000))
        print(f"[X] p={p} sigma={sf}: grid argmax index {g[1]} (pi is 10000)")
# Negative control that must fail: the same cover applied to the mirrored curve l_2(-x) (true maximum at theta = 0, so the claim
# 'maximum at theta = pi' is false). For l(-x) the coefficients (-1)^k c_k y^k become +c_k y^k, i.e. Q_flip = sum_k c_k y^k W_k > 0.
sg = arb("12.19412678602763187294651883704046945617"); y = arb(2) ** (-sg); ck = C.ckp(2, -24, 90)
qflip = sum((arb(ck[k]) / k * y ** k * k * k for k in range(1, 91)), arb(0))     # value at phi = 0 (W_k(0) = k^2)
print("negative control (mirrored curve): Q_flip(0) =", qflip.str(10), "> 0, so the cover cannot certify Q < 0:", bool(qflip > 0))
assert qflip > 0
