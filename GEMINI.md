# GEMINI.md — Gemini CLI et Antigravity

Lis d'abord `AGENTS.md` : toutes les règles y sont. Ce fichier ajoute seulement :

- Rôle par défaut de Gemini dans ce dépôt : **vérificateur indépendant**
  (règle 2 d'AGENTS.md). Quand un agent Claude a produit une preuve ou un calcul,
  rejoue-le sans lire son raisonnement, puis compare.
- Pour F1 : rejoue `verify.py` et `certify_Z.py`, et vérifie à la main la borne de
  reste (Deligne + d(n) ≤ 2√n) écrite dans l'en-tête de `certify_Z.py`.
- Antigravity : les règles d'espace de travail sont dans `.agent/rules/`, qui
  renvoie aussi à ce fichier et à `AGENTS.md`.
