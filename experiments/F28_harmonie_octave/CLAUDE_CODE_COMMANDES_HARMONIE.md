# Commandes pour Claude Code — reproduire et ranger « Harmonie 1 » (dépôt FO)

```bash
# 0. Branche
git checkout -b research/harmonie-octave-crystal-zeros
mkdir -p experiments/F28_harmonie_octave rust/zetascan   # vérifier que F28 est libre, sinon le suivant
# 1. Copier : PREREG_HARMONIE.md (NE PAS MODIFIER), RESULT_HARMONIE.md, analyse.py, h_*.txt ; le crate zetascan
# 2. Rejouer (deux cœurs ; environ 25 min au total)
cd rust/zetascan && cargo build --release
B=target/release/zetascan
$B nacl 2000 coef                                              # contrôle : -6 12 -8 6 -24 24 12 -30
$B nacl 400000 eval 1.75209738616538 9.41645709877172          # contrôle : |Z| ~ 1e-7 (zéro certifié du sel)
$B zeta 200000 eval 1.3 7                                      # contrôle : 1.0260072 + 0.2576557i (Z/2 = zeta)
$B nacl 300000   scan 1.55 2.30 0.025 400 0.02 200 > h_nacl.txt
$B cscl 1200000  scan 1.55 2.30 0.025 400 0.02 200 > h_cscl.txt
$B zns  4800000  scan 1.55 2.30 0.025 400 0.02 200 > h_zns.txt
python3 ../../experiments/F28_harmonie_octave/analyse.py       # adapter les chemins
# 3. Vérification par un AUTRE modèle (agy ou Gemini) : rejouer, comparer les fichiers h_*.txt, recompter les tests
# 4. Commit : "F28 Harmonie 1: crystal rebel zeros cluster at t = 2πk/log 2 (out-of-sample, tier X) — no tier promoted"
```

Pas de promotion de palier. Pas de « nouveau » tant que la recherche bibliographique du point 4 de la suite n'est
pas faite.
