# N1 — rejeu dans le dépôt (Claude Code, rejoueur, 26 déc. 2026)

Rédigé avec l'assistance d'une IA. Rôle : rejouer, pas corriger les verdicts. Aucun palier. V2 (agy) due.

## Rejeu
`python3 -I n1.py` et `python3 -I n1.py --a1` (python 3, bibliothèque standard) : `RESULT_N1.json` et
`RESULT_N1_a1.json` **identiques octet pour octet** aux fichiers fournis. Premier passage : (i) et (ii) échouent
(table avec |G₂| = 2 pour A₇²D₅²) ; avec l'addendum 1 (|G₂| = 4) : (i) et (ii) tiennent exactement, le mutant échoue.

## Confrontation à Conway–Sloane, table 16.1 : **NON FAITE — le livre n'est pas accessible**
Les numérisations (1988, 1999) sont en accès restreint, l'aperçu de l'éditeur et Google Books ont refusé l'accès.
Aucune édition ni page ne peut être notée. **La table n'est donc pas validée contre sa source**, conformément à la
consigne.

Sources secondaires seulement (lues par un sous-agent) :
- Wikipédia, « Niemeier lattice » (colonnes G₀, G₁, G₂, G∞ ; la page cite le §16.1 du livre pour le collage, pas la
  table) : les 23 couples (|G₁|, |G₂|) du script après addendum **concordent**, y compris A₇²D₅² : (2, 4).
- Mongardi, arXiv:1112.5073, table 1 (donne seulement le quotient O(N)/W(N), d'ordre |G₁|·|G₂|) : les 23 produits
  concordent ; pour A₇²D₅² le groupe est 2³, d'ordre 8 = 2·4, ce qui exclut l'ancienne valeur (ordre 4).
- Interne au calcul : avec ces ordres, la somme des 1/|Aut| égale exactement la masse de Minkowski–Siegel recalculée
  par les nombres de Bernoulli ; une table fausse sur une seule ligne ne peut pas tomber juste par hasard, sauf
  compensation entre deux erreurs.

Ce qui reste dû : la lecture de la table dans le livre, par un humain, avec l'édition et la page.
