#!/usr/bin/env python3
"""PISTE2 : matrice des 2-voisins de Kneser en dimension 16, par construction exhaustive (PARI). Exact."""
import cypari2, json, sys, time
pari = cypari2.Pari(); pari.allocatemem(2 * 10**9, silent=True); pari.read("kneser16.gp")
kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 2**16 - 1
pari("GE = matconcat([G8(), 0; 0, G8()]); GD = G16();")
out = {"temoins": {"E8+E8": int(pari("ident(GE)")), "D16+": int(pari("ident(GD)")), "det": [int(pari("matdet(GE)")), int(pari("matdet(GD)"))]}}
print(out, flush=True)
for name, g, split in (("E8+E8", "GE", 1), ("D16+", "GD", 0)):
    t = time.time(); r = pari(f"kn({g}, {kmax}, {split})"); m = [[int(r[j][i]) for j in range(3)] for i in range(4)]
    out[name] = {"par_type": m, "vers_E8E8": sum(x[0] for x in m), "vers_D16": sum(x[1] for x in m), "anomalies": sum(x[2] for x in m), "secondes": round(time.time() - t, 1)}
    print(name, out[name], flush=True)
if kmax == 2**16 - 1:
    a, b, c, d = out["E8+E8"]["vers_E8E8"], out["E8+E8"]["vers_D16"], out["D16+"]["vers_E8E8"], out["D16+"]["vers_D16"]
    tr, det = a + d, a * d - b * c; disc = tr * tr - 4 * det; s = int(round(disc ** .5)); assert s * s == disc
    out["valeurs_propres"] = [(tr + s) // 2, (tr - s) // 2]; out["masses"] = [b * 286, c * 405]
    tau = {2: -24, 3: 252, 5: 4830, 7: -16744}
    out["R6"] = {p: (1 + p**11 - t) % 691 for p, t in tau.items()}; out["R5_formule"] = tau[2] * 15 + 16 + 32 + 64 + 2 * 128 + 256 + 512 + 1024
    out["formule_CL_p2"] = 405 * 15 * (1 + 2**11 + 24) // 691
    json.dump(out, open("RESULT_PISTE2.json", "w"), indent=1); print({k: out[k] for k in ("valeurs_propres", "masses", "R6", "R5_formule", "formule_CL_p2")})
