# LOG — NIEMEIER_SUP

- 2026-12-30. Lot produit par Claude (Fable 5.2) dans une session de conversation avec Xav, hors du dépôt.
- **Écart à la règle 5 d'AGENTS.md, déclaré.** Le pré-enregistrement a été gelé par son sha256 (4ba080ef…, fichier
  `.sha256`) avant le calcul certifié, mais le tag git `prereg/NIEMEIER_SUP` n'a été posé qu'ensuite, au moment de
  verser le lot dans le dépôt. L'ordre réel est : `estimate.py` (flottant) → rédaction et gel sha256 → `certify.py`
  → `search_zero.py`. Le gel est celui du producteur ; Xav n'a pas relu le texte avant le calcul.
- **Recherche de l'existant non faite avant le gel** (voir LL-55) : F21 (demi-plans U(h)) et N3 (zéros les plus à
  droite, t ≤ 1000) recoupent ce lot. Le recoupement est fait après coup dans `RESULT_NIEMEIER_SUP.md`.
- Tour non aveugle pour les deux zéros de A₁²⁴ lus dans le dépôt Ramanujan ; aveugle pour U(2), U(3) de F21, que
  le producteur n'avait pas lus avant de calculer.
- 2026-12-30. Le tag `prereg/NIEMEIER_SUP` existe en local sur le commit `7ed1f6b` mais **n'a pas pu être poussé** depuis
  la session du producteur (les tags y sont refusés). La référence du gel est donc le commit `7ed1f6b` et le fichier
  `.sha256`. Xav peut poser le tag : `git tag prereg/NIEMEIER_SUP 7ed1f6b && git push origin prereg/NIEMEIER_SUP`.
- 2026-12-30. Sur ordre de Xav, demandes VR-32 (vérification) et VR-33 (littérature) écrites pour agy : `V2_agy/BRIEF.md`,
  `LIT_agy/BRIEF.md`, enveloppe `V2_agy/amcp_event.json`. L'enveloppe **n'est pas publiée** sur le bus AMCP : la session du
  producteur n'a pas d'accès au broker ; signature et émission à faire sur node1 (`agora-share`).
- 2026-12-30. VR-32 (accept_with_notes) et VR-33 rendues par agy et fusionnées (PR #91, #93). Relecture non aveugle : les résultats avaient été donnés à agy avant la consigne.
- 2026-12-30. Défauts D1–D6 traités (tableau dans `RESULT_NIEMEIER_SUP.md`) : `PREUVE_N1.md`, `temoins.py` et `TEMOINS.json` ajoutés ; `certify.py`, `search_zero.py`
  et `prefiltre/pre.c` corrigés **après** la V2, puis rejoués (mêmes encadrements). La V2 porte sur les versions du commit `f44f7a5`. `RESULT_NIEMEIER_SUP.json` n'a pas changé.
- 2026-12-30. **Doublon trouvé en traitant les défauts** : H1 (`../F9_frontier/H1/`, 14 déc.) donnait déjà la forme close et les deux encadrements. LL-55 n'avait relevé que
  F21 et N3, alors que F21 renvoie lui-même à H1. Voir LL-57.
- Le témoin positif du pré-enregistrement avait été remplacé par −log G(12,8) sans que ce soit dit (D2). Écart déclaré ici. Le PREREG, figé, n'est pas modifié.
- 2026-12-31. Fusion avec `main` après la clôture du projet (v3.22). La relecture de clôture par agy (`program/release_reviews/v3.22.0_agy_REPORT.md`, constat 7) avait relevé de son
  côté le recoupement avec H1. Ces corrections ne sont pas dans la v3.22 publiée ; aucun nouveau calcul de recherche n'est lancé.
