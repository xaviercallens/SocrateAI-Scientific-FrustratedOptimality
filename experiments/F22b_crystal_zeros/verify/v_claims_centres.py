"""F22b VERIFIER: the other session's claim (CLAIMS.psv B-006) gives the two diamond centres with 11 decimals
(16.34842021871, 22.21757713108); the producer's script uses 13 decimals (…7122, …0805).  The two discs of radius
1e-8 are not the same sets.  Here the producer's own certify() (unchanged, executed from f22_e1b.py) is applied to
the 11-decimal centres exactly as written in CLAIMS.psv.
Usage: python3 -I v_claims_centres.py <path to f22_e1b.py>"""
import sys, json
src = open(sys.argv[1]).read()
code = src[:src.index("# ---- C1")] + src[src.index("# ---- Rouche certification"):src.index("for kind, re, im in ((")]
sys.argv = ["x", "/dev/null"]; ns = {"__name__": "claims"}
exec(compile(code, "f22_e1b_defs", "exec"), ns)
for kind, re_, im_ in (("diam", "1.73678582972512", "16.34842021871"), ("diam", "1.77530332831049", "22.21757713108")):
    print(json.dumps(ns["certify"](kind, re_, im_)), flush=True)
