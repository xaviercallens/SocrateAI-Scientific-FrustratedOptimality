# Z0 (a, b, c) — rejeu dans le dépôt (Claude Code, rejoueur, 26 déc. 2026)

Rédigé avec l'assistance d'une IA. Rôle : rejouer, pas corriger les verdicts. Aucun palier. V2 (agy) due.

## Z0-c : rejeu de `z0c.py`
python-flint 0.9.0, un cœur. **Un écart**, sur un diagnostic et non sur un verdict : dans `RESULT_Z0c.json`,
`evaluator_vs_series_abs_diff` vaut 1,933661922837294e-09 au rejeu contre 1,9336642951861495e-09 dans le fichier
fourni (différence 2,4e-15, flottant 64 bits ; autre machine ou autre bibliothèque mathématique). Toutes les autres
feuilles du JSON sont identiques ; les verdicts Z0-c1, Z0-c2 (non concluant), Z0-c3 sont inchangés.
Durée : 19 min de calcul (36 min d'horloge, machine chargée) contre « 3 minutes » annoncées dans le RESULT.

## Z0-a : énoncés lus à la source
Voir le complément en fin de `literature/Z0_dedekind_vs_epstein.md` (sources lues par un sous-agent de la même
famille que le producteur ; non relu par un humain). Le point laissé ouvert par le lot est tranché : la réserve sur
les « bornes tensorielles générales » concerne la famille 382, pas l'hypothèse de Riemann étendue (famille 384).

## Z0-b : cases « ? » du tableau
Voir le complément en fin de `docs/EULER_PRODUCT_TABLE.md` (fichiers Lean exacts ; rien dans le dépôt pour ℤ² ni E8).

## Remarque de rejoueur sur Z0-c2 (non concluant)
La note de littérature du dépôt voisin (pistes C, D, H) signale un article de Bombieri et Mueller (2008) sur les zéros
des zêtas d'Epstein des formes m² + 5n² et 2m² + 2mn + 3n², **non obtenu, non lu**. Si cet article donne la borne
exacte des parties réelles pour cette forme, la fenêtre de Z0-c2 pourra être jugée contre elle. À lire avant tout
nouveau tour ; rien n'est affirmé ici.
