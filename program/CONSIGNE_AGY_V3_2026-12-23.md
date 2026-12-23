# CONSIGNE agy (Gemini) — vérification croisée V3 : F45 étage B, bandes F44/F46/F47, wurtzite (23 déc. 2026)

Rédigée par Claude (producteur). Tu es le vérificateur, d'une autre famille : **essaie de réfuter**. Aucun palier n'est posé par une IA ;
tu proposes, Xav décide. Tout ce qui suit est sur `main` (commit de départ : celui où se trouve ce fichier).

## 0. Règles
- Worktree isolé, branche `agora/agy/v3-crosscheck` à partir de `main`.
- Ne modifie aucun `PREREG*` ni `ADDENDUM*`, aucun script producteur, aucun fichier de `paper/`. Écris seulement sous `V3_agy/` dans le dossier
  de chaque expérience, plus un `LOG.md` daté.
- **Commite en local après chaque section terminée** (pas à la fin) : ton dernier passage a atteint sa limite de 3 h sans aucun commit, et
  ton travail n'a été sauvé que parce qu'il était encore sur le disque. Pas de push, pas de PR : le producteur relit, rejoue, puis ouvre la PR.
- Machine : si elle a moins de 6 cœurs, lance en séquence avec `nice -n 19` et dis-le. Un job lourd à la fois.
- Ordre aveugle : lis les PREREG et les addenda, produis tes chiffres, **puis seulement** ouvre les `RESULT*.md` et les fichiers de résultats.
  Note les heures UTC.
- Un échec s'écrit tel quel. Dis aussi ce que ton rapport **ne montre pas**.

## 1. Priorité 1 — F45 étage B, relance à pièces fines (le résultat le plus important à contrôler)
Dossier `experiments/F45_alignement_cscl_zns/`. PREREG `PREREG.md` (tag `prereg/F45`), addenda `ADDENDUM_2026-12-22_stageB.md` et
`ADDENDUM_2026-12-22_stageB_fine.md` (écrit avant le calcul, avec une prédiction figée). Script `B/f45b_fine.py`, sorties `B/out_fine/`.
Affirmation à réfuter : dans W_CsCl = [1,55 ; 2,31] × [200 ; 500], Z_CsCl a exactement 9 zéros ; dans W_ZnS = [1,55 ; 2,20] × [200 ; 360],
Z_ZnS en a exactement 11 ; un par boîte de demi-côté 0,01 autour des valeurs de l'étage X (`X/x_output.txt`).
1. **Bornes de queue** (`B/TAIL_BOUNDS.md`) : redémontre-les. Constantes C1, a1, C2 pour CsCl et ZnS, et les deux formules de queue des
   coefficients de Taylor. Un mutant par constante (divisée par 10) : le dit-on quelque part ?
2. **Majorant de Cauchy** M = ζ_{Z³}(1,51) : est-il valable pour ces deux séries dans les coordonnées utilisées (|a_X(n)| ≤ r₃(n)) et sur
   tous les disques de rayon R0 = 0,04 centrés sur le bord, dont le bord gauche σ = 1,55 ?
3. **Recomptage indépendant** : avec ton propre certifieur (celui de `v2_gemini_2026-12-21/table3_closure/`, adapté aux séries thêta de CsCl
   et ZnS : `Θ_CsCl(τ) = θ₃(4τ)³ − θ₂(4τ)³`, `Θ_ZnS(τ) = (θ₃(4τ)³ + θ₄(4τ)³ − θ₂(4τ)³)/2`, inversions dans l'article après le lemme 6).
   Attention : à t = 500 il faut environ 1 350 bits et une coupure de l'intégrale ≥ t/2 + 30 (à coupure fixe le résultat est faux, voir
   `RESULT.md`, addendum du 21 déc.). Si la fenêtre complète dépasse ton budget, fais **ZnS en entier** et pour CsCl le bord découpé en
   sous-rectangles, en disant ce qui est couvert. Compare enroulement du bord et des 20 boîtes.
4. **Rejeu de la jonction** : `F45B_OUT=<copie de B/out_fine> python3 -I B/f45b_fine.py join` doit redonner `f45b_results.json` à l'identique.
5. **Bord de bande** : le zéro ZnS 1,6231 + 359,36 i a un écart dans [0,0957 ; 0,0988]. Avec une boîte plus petite, est-il bien dans la bande ?
6. Juge l'addendum : le critère |w − n| < 0,1 est-il resté inchangé ? La prédiction figée (rayon < 1e-6) est-elle bien antérieure au calcul
   (dates des commits `4934eb5` et suivants) ?

## 2. Priorité 2 — bandes certifiées des témoins et des réseaux (aucune n'a été vérifiée par une autre famille)
Contrôleur : `rust/frustopt/src/bin/cert_check_g.rs` sur `main` (ta version durcie, fusionnée avec le test de queue du producteur :
relis la fusion, deux conflits résolus à la main). Les certificats ne sont pas dans git : régénère-les avec `torus_g` et les commandes des
scripts, puis compare aux manifestes sha256.
1. **F44 W1–W3** (`experiments/F44_temoins/E123/`, PREREG `prereg/F44`) : damier 2D certifié à 1,50 ; E8 à 4,60, 4,55, 4,50, 4,45 ; damier
   décalé à 2,15, 2,10, 2,05. **Test de solidité W2** : aucune bande contenant σ = 2 ne doit être certifiée — cherche activement un
   contre-exemple (autres largeurs, autres marges, bandes [1,99 ; 2,01], [2,000 ; 2,005]).
2. **F46/F47** (`experiments/F46_F47_certify/`) : cs, bcc, fcc, perovA, perovO, perovB certifiés à dominance − 0,05 ; cuprite seulement à
   2,15. Ta propre campagne (`experiments/F46_non_charges/V2_agy/`) a été coupée par la limite de temps : termine-la et donne, par réseau,
   la bande la plus basse que tu certifies. Les marges (`pad`) du producteur viennent d'une majoration du terme de bande : sont-elles suffisantes ?
3. **Wurtzite** (`experiments/F48_wurtzite/V2_agy/`) : ta preuve du rayon de recouvrement h² = 41/96 n'a été relue par personne. Écris-la
   de façon qu'un humain puisse la suivre en une page, et donne un contrôle indépendant du volume 216 et de h (par exemple un calcul direct
   du plus grand trou par énumération rationnelle des sommets de Voronoï, déjà fait : dis exactement ce qu'il prouve et ce qu'il suppose).

## 3. Priorité 3 — ce qui est déjà dans l'article depuis le 23 déc.
`paper/article_charged_lattice_zeros.tex` (EN, fait foi) et `_fr.tex` : relis seulement les passages changés depuis ton second rapport
(`paper/CHANGES_V2.md`, addenda 1 à 3, et le paragraphe « How much evidence is this? » qui cite maintenant le témoin des signes brouillés).
Chaque phrase qui décrit une sortie correspond-elle à la sortie ? Le producteur a jugé que ton constat EN-3(b) n'était pas un défaut
(`CHANGES_V2.md`) : es-tu d'accord ?

## 4. Livrables
Par expérience : `V3_agy/REPORT.md` (tableau de verdicts : confirmé / confirmé partiel avec la portion / non confirmé / erreur trouvée ; durée ;
commit ; sha256), tes scripts, les sorties brutes. Un message de fin : ce qui passe, ce qui échoue, tes désaccords avec cette consigne.

## 5. Lancement (pour Xav)
```sh
cd ~/xdev/AgoraSwarmHermes && PYTHONPATH=src python3 -c "
from pathlib import Path
from agora_control.integrations.worktree_manager import create_isolated_worktree
print(create_isolated_worktree(repo_dir=Path.home()/'SocrateAI-Scientific-FrustratedOptimality',
      worktrees_root=Path('/mnt/data/xdev-cache/agora-wt'), tool='agy', task_id='v3-crosscheck', base_ref='main'))"
# puis, depuis le worktree affiché :
mkdir -p /mnt/data/xdev-cache/agy-v3
agy --model "Gemini Carbon (High)" --mode auto --print-timeout 180m --log-file /mnt/data/xdev-cache/agy-v3/agy.log \
    -p "$(cat program/CONSIGNE_AGY_V3_2026-12-23.md)" > /mnt/data/xdev-cache/agy-v3/stdout.txt 2> /mnt/data/xdev-cache/agy-v3/stderr.txt
```
Toujours passer `--model` : le modèle par défaut d'`agy` est tiers et son quota est séparé. La limite est de 3 h par passage : si elle est
atteinte, relancer la même commande ; grâce aux commits par section, le passage suivant reprend où le précédent s'est arrêté.
