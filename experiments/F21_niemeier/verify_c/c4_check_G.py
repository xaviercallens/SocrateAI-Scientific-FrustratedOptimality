"""F21c verifier: check the float G of c3_sample.py at its test points against Arb (acb zeta, 100 bits; L(Delta,s) by
its Dirichlet series with the tau of c3 over n <= 400, tail < 2*400^(6-sigma)/(sigma-7) ~ 3e-14).
Usage: python3 -I c4_check_G.py c3.json"""
import sys, json
from flint import acb, arb, ctx
ctx.prec = 100
j = json.load(open(sys.argv[1])); tau = j["tau"]; worst = 0.0
for p in j["test_points"]:
    s = acb(arb(str(p["sigma"])), arb(str(p["t"])))
    L = sum((tau[n - 1] * (acb(n) ** (-s)) for n in range(1, len(tau) + 1)), acb(0))
    G = s.zeta() * (s - 11).zeta() / L
    d = abs(G - acb(p["re"], p["im"])); rel = float((d / abs(G)).mid()); worst = max(worst, rel)
    print(f"s = {p['sigma']} + {p['t']} i   G(arb) = {G.real.str(15)} + {G.imag.str(15)} i   |float - arb|/|G| = {rel:.1e}")
print("worst relative difference:", f"{worst:.1e}")
