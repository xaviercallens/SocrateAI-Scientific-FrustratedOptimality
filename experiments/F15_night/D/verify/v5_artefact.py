"""V5 [X]: my free ascent (v4) started at the producer's two D5-cone end-points (it11 claim: artefacts)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np
from v1_cone_cert import forms5, minvecs
from v4_free_search import ascend, m_and_active, lll
G = forms5()["D5"]   # my D5 basis differs from Cartan D5 of common.py; use common's vectors instead
sys.path.insert(0, "..")
from common import perfect_forms, min_vectors
_, S = min_vectors(perfect_forms(5)["D5"])
for f in sys.argv[1:]:
    lam = np.load(f); assert len(lam) == len(S), (len(lam), len(S))
    P = sum(l * np.outer(v, v) for l, v in zip(lam, S)); Q = np.linalg.inv(P)
    B = np.linalg.cholesky(Q); B, _ = lll(B)
    m0 = m_and_active(B, 0.0)[0]
    B2, m = ascend(B)
    _, nv, nw, *_ , vs, ws = m_and_active(B2, 1e-6)
    print(f"{f}: start m = {m0:.9f} -> free ascent m = {m:.12f}, active {len(vs)}+{len(ws)}")
