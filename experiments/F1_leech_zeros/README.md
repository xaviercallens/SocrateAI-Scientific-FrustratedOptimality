# F1 — zéros de la zêta d'Epstein de Leech dans Re s > 12

| Script | Rôle | Durée (2 cœurs) |
|---|---|---|
| `leech_zeta.py` | Λ(s) complétée (Hecke) et Z(s) ; contrôles | < 1 s |
| `scan.py` | grille 12,1 ≤ σ ≤ 16,1, 0 < t ≤ 60, minima de |Z|, Newton | ~9 min |
| `verify.py` | 90 chiffres ; second calcul indépendant ζ(s)ζ(s−11) − L(Δ,s) | ~1 min |
| `certify_Z.py` | certificat Arb (principe de l'argument, reste borné par Deligne) | ~1 min |
| `scan_ext.py`, `certify_ext.py` | recherche étendue et certificat (14 zéros) | |
| `certify_1000.py` | certificat Arb des 51 zéros de `zeros_1000.json` (recherche : `rust/leech_scan`) | ~2 min |
| `certify_dominance.py` | certificat Arb : aucun zéro pour Re s ≥ 13,412 | ~1 s |

Tout recalculer sans modifier le dépôt et comparer aux archives : `python3 -I repro/numeric.py` (voir `REPRODUCE.md`).

Sorties : `zeros_re_gt_12.json`, `zeros_re_gt_12_verified.json`, `certificate.json`.

Normalisation : Z(s) = Σ (|x|²/2)^{-s} = 2^s ζ_Λ(s), mêmes zéros que ζ_Λ(s) = Σ |x|^{-2s}.
Recherche limitée à t ≤ 60 et σ ≤ 16,1 : l'absence d'autres zéros hors de cette fenêtre
n'est pas affirmée.
