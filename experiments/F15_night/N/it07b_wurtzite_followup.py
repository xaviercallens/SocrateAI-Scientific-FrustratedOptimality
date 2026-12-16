"""It07b: the wurtzite-derived k = 4 configuration of it07 at a = 16 (gap 0.0135, offsets 1.2e-7) is an unconverged approach to mcc: longer polishing reaches mcc (gap -6e-15). Tier X."""
import json, numpy as np
from nlib import *
from search2 import polish, descriptor
from classify import is_lattice
r = json.load(open("it07_named.json"))["wurtzite (k=4)"]["16.0"]
B = np.array(r["B"]); P = np.array(r["P"]); q = r["q"]; d = np.array(r["d"])
s = P / q + d
print("P/q", P, q); print("d", d); print("Gram", np.round(B @ B.T, 5))
for tol in (1e-7, 1e-5, 1e-3, 1e-2): print("lattice at tol", tol, is_lattice(s, tol))
a = 16.0; mm = m_norm(LAT["mcc"], np.zeros((1, 3)), a)
for rep in range(4):
    B, P, q, d, val = polish(B, s, a, cycles=6, maxiter=4000)
    s = P / q + d
    print(rep, "gap", np.exp(val) / mm - 1, "dmax", np.abs(d).max(), descriptor(B, s, a), "lattice", is_lattice(s))
