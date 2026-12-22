"""F2 : certificat Arb de la borne de dominance. Aucun zéro de Z(s) avec Re s >= SIG0.

Preuve : a(n) = r_Leech(n) >= 0. Pour sigma >= SIG0, sum_{n>=3} a(n) n^-sigma
  = 2^-sigma * sum_{n>=3} a(n) (2/n)^sigma <= 2^-sigma * sum_{n>=3} a(n) (2/n)^SIG0  (car (2/n) < 1)
  = 2^(SIG0-sigma) * R0, avec R0 := sum_{n>=3} a(n) n^-SIG0 = Z(SIG0) - a(2) 2^-SIG0.
Si R0 < a(2) 2^-SIG0, alors pour tout s de partie réelle sigma >= SIG0 :
  |Z(s)| >= a(2) 2^-sigma - 2^(SIG0-sigma) R0 = 2^-sigma (a(2) - 2^SIG0 R0) > 0.
Z(SIG0) est encadré par Arb (zeta rigoureux, L(Delta) tronquée à N avec reste borné par Deligne).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from flint import arb, ctx
import leech_zeta as L
ctx.prec = 200
N = 500
TAU = L.tau_list(N)
C = arb(65520)/691
out = []
for sig0 in ("13.412", "13.42", "13.5"):
    s = arb(sig0)
    tail = 2*arb(N)**(7-s)/(s-7)
    LD = sum((TAU[n]*arb(n)**(-s) for n in range(1, N+1)), arb(0)) + arb(0, tail)
    Z = C*(s.zeta()*(s-11).zeta() - LD)
    a2term = arb(196560)*arb(2)**(-s)
    R0 = Z - a2term
    margin = a2term - R0      # doit être > 0
    ok = margin > 0
    print(f"SIG0 = {sig0}: a(2)2^-s = {a2term.str(8)}  R0 = {R0.str(8)}  marge = {margin.str(5)}  ->", "CERTIFIE" if ok else "non certifié", flush=True)
    out.append({"sigma0": sig0, "certified": bool(ok), "margin": margin.str(8)})
json.dump({"claim": "Z(s) != 0 for Re s >= sigma0", "prec_bits": 200, "N": N, "results": out}, open("certificate_dominance.json", "w"), indent=1)

# The certificate is written either way, as it should be: a failed attempt is evidence too. But the
# exit status used to be 0 even when nothing was certified, so a run that certified nothing looked
# like a run that certified everything. The JSON is byte-for-byte what it was.
import sys
uncertified = [r["sigma0"] for r in out if not r["certified"]]
if uncertified:
    print("FAIL: not certified at sigma0 =", ", ".join(uncertified), file=sys.stderr)
raise SystemExit(1 if uncertified else 0)
