# F45 — point de reprise pour une nouvelle session (21 déc. 2026)

Consigne : axe P2 de « CONSIGNE Claude Code — aller plus loin : la famille cubique ». Rien n'est figé, rien n'est calculé
dans la fenêtre de test. Branche `agora/claude/f45-alignement-cscl-zns` (depuis `main`).

## Déjà connu (à déclarer dans le PREREG)
- Scans flottants F22c, t ≤ 200 (`experiments/F22c_crystals_why/scan_cscl.txt`, `scan_zns.txt`) : lus par le producteur.
  Fractions dans ±0,1·T déjà calculées : CsCl 4/7, ZnS 11/13.
- Aucune donnée CsCl/ZnS au-dessus de t = 200 dans le dépôt (vérifié par recherche de fichiers).
- F44 W4 (PR #13) : le brouillage des signes ne supprime pas l'alignement ; la phase suit le signe de a(1)a(2)
  (opposés ⇒ kT, égaux ⇒ (k+½)T). Le témoin négatif « charges brouillées » n'en est donc plus un.
- Estimation grossière, dans l'échantillon : `rough_threeshell.py` / `rough_threeshell_output.txt` — modèle à trois couches,
  Spearman 0,76 sur 15 zéros (4 échecs de Newton).

## Propositions de paramètres (à décider dans le PREREG)
- CsCl : σ ∈ [1,55 ; 2,31] (au-dessus, sans zéro par F42), t ∈ [200 ; 500], T = 2π/ln(4/3) ; environ 10 zéros attendus.
- ZnS : σ ∈ [1,55 ; 2,20] (idem), t ∈ [200 ; 360], T = 2π/ln(8/3) ; environ 10 zéros attendus.
- Critère principal : P(Bin(n, 0,2) ≥ x) < 10⁻³ par cristal ; n < 8 ⇒ non concluant ; distribution des écarts donnée.
- Secondaire : Spearman ≥ 0,5 (p unilatéral < 0,01) entre écart prédit par le modèle à trois couches et écart observé.
- Témoins négatifs : période fausse (2π/ln 2 pour CsCl et ZnS, 2π/ln 3 pour NaCl) ; phase (k+½)T sur graines à signes égaux.
- Étages : X (zetascan, grille 0,025 × 0,02, N = 10⁵, réévaluation à 4·10⁵) puis B (principe de l'argument en Arb ;
  précision ≈ 1 400 bits vers t = 500, coût à mesurer en dry run ; verdict « X provisoire » tant que B n'est pas fait).
