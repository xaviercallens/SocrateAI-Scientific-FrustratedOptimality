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
