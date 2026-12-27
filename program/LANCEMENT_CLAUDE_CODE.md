# Lancement Claude Code — reprise des lots Z0, N1, N2 puis WENG6 et N3 (26 déc. 2026)

Dépôt : `SocrateAI-Scientific-FrustratedOptimality`, depuis le tag `v3.16.3`.
Pièces : l'archive `Z0_N1_lots.zip` (dossier `Z0/`) et la consigne
`CONSIGNE_CLAUDE_CODE_ARTICLES_2_3_PISTES.md` (sha256 d81a551eea8b31b70ad4…, copie dans l'archive).

Les lots Z0, Z0-d, N1 et N2 ont été **produits par Claude (Fable 5.2) hors du dépôt**, dans une session
mobile. Ton rôle ici est celui du **rejoueur**, pas du producteur : tu ne corriges pas les verdicts,
tu les rejoues et tu signales tout écart. La vérification V2 reste due à agy ensuite.

## Règles (rappel court ; le détail est au §0 de la consigne)

- Identité de commit : adresse GitHub noreply. Une branche par étape. Xav pousse et fusionne.
- Ne modifie aucun `PREREG.md` ; addendum daté seulement. Ne pose aucun palier.
- Un échec se consigne sous l'ancien texte. Pas de relance déguisée.
- Aucun contact extérieur, aucune publication, pas de Zenodo.
- Arrête-toi à la fin de chaque étape et attends Xav.

## Étape 1 — Intégrer et rejouer (branche `agora/claude/Z0-N2-rejeu`)

1. Copier la consigne dans `program/`, et de l'archive :
   `Z0/experiments/*` → `experiments/` ; `Z0/literature/*` → `literature/` ; `Z0/docs/*` → `docs/`.
2. Vérifier les sha256 des quatre `PREREG.md` contre les fichiers `.sha256` fournis, puis créer les tags
   `prereg/Z0`, `prereg/Z0d`, `prereg/N1`, `prereg/N2` sur le commit qui les ajoute (avant tout rejeu).
3. Rejouer, dans cet ordre, et comparer aux JSON fournis :
   `z0c.py` (3 min), `z0d.py` (4 min), `n1.py` puis `n1.py --a1`, `n2.py`, `n2_nonvac.py`.
   Dépendance : `python-flint` 0.9.0. Tout écart, même au dernier chiffre d'un verdict, s'écrit.
4. **N1 : confronter les 24 ordres |Aut| à Conway–Sloane, table 16.1**, entrée par entrée, en notant
   l'édition et la page. Le script contient une table écrite de mémoire, fausse au premier passage
   sur A₇²D₅² et corrigée a posteriori. Si le livre n'est pas accessible : l'écrire, ne pas valider.
5. **N2 : confronter 13,41107 au chiffre exact de F2** (`experiments/F2*/`), qui annonce 13,412.
6. **Z0-d : relire le critère d'enroulement** de `z0d.py` (rayon/|centre| < 0,5 par boule, boules
   voisines recouvrantes) ; le remplacer par l'outil de certification du dépôt si celui-ci existe,
   et dire si les 30 certificats tiennent encore. Affiner les 5 candidats non certifiés.
7. **Z0-a : lire l'énoncé à la source** (dépôt `openai/math`, instantané `0a7d702ba75d`, et la page
   `math.mit.edu/~drew/erh/`) ; compléter `literature/Z0_dedekind_vs_epstein.md`. Énoncé seulement.
8. **Z0-b : compléter les cases « ? »** de `docs/EULER_PRODUCT_TABLE.md` avec les fichiers Lean exacts.
9. Entrées dans `RESULTS_LOG.md` (une par lot, texte proposé dans chaque `RESULT.md`), lignes dans
   `VERIFICATION_REQUESTS.md`. Arrêt.

## Étape 2 — WENG6 (branche `agora/claude/WENG6`)

Suivre `CONSIGNE_CLAUDE_CODE_ARTICLE2_KNESER.md` (archive v9) telle quelle : pré-enregistrement de Xav
(H6), addenda 1 à 3 déjà figés, calcul en Rust. Une seule modification, par addendum : la prédiction
**D3 est retirée** (elle répète D2 ; voir la consigne des pistes). Arrêt.

## Étape 3 — N3 (branche `agora/claude/N3`)

Section N3 de la consigne des pistes, avec **18** valeurs de h ≥ 2. La borne σ_dom de
`experiments/N2_dominance/RESULT.md` fixe la fenêtre en σ pour chaque h. Balayage en Rust (t ≤ 1000),
certification en Arb. Ne jamais écrire « σ* » pour un zéro trouvé. Arrêt.

## Ce qui n'est pas à faire maintenant

N4 (littérature seule, après N3), Z0-e (optionnel), article 3 (C1 à C4) : pas avant l'accord de Xav.
