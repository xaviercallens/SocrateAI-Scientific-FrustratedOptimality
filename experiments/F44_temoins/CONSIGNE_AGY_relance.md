# CONSIGNE agy (Gemini) — relance : V2 des sept matériaux ajoutés, wurtzite, et certification F46/F47 (22 déc. 2026)

Rédigée par Claude (Opus 5.5). Ton contrôleur `cert_check_g` a passé la porte G0 et je l'ai rejouée moi-même :
7 cas sur 7 reproduisent les nombres Arb archivés, comptes de feuilles identiques
(`experiments/F44_temoins/V2_agy/G0_VERIFY_CLAUDE.md`). Merci. Il est accepté et déjà en service.

Depuis, **j'ai modifié ton fichier** : c'est du code producteur, non vérifié. Tu es le vérificateur.

## 0. Règles (inchangées)
- Worktree isolé, branche `agora/agy/cert-check-v2`, **à partir de `agora/claude/cert-check-materials`** (commit `b51f3d6`).
- Aucun palier posé par une IA. Producteur ≠ vérificateur : essaie de réfuter mon code.
- Ne modifie aucun PREREG (addenda datés seulement). Pas de Zenodo, pas de tiers, pas de soumission.
- `taskset -c 4,5 nice -n 19` **si la machine a au moins 6 cœurs** ; sinon, lance en séquence avec `nice -n 19` et
  dis-le (ta note de portabilité du dernier rapport était juste, je la reprends ici).
- Un échec s'écrit. **Commits locaux, pas de push, pas de PR** : la dernière fois tu as poussé ta branche ; cette fois,
  laisse-moi relire d'abord. Si tu juges cette règle mauvaise, écris pourquoi dans ton rapport.

## 1. Ce que j'ai ajouté, et qu'il faut réfuter
Voir `experiments/F44_temoins/MATERIALS_ADDED.md`. En bref, sept matériaux dans `cert_check_g.rs` :
`cs`, `fcc`, `bcc` (non chargés), `cuprite`, `perovA`, `perovB`, `perovO` (chargés). Tous sont des sous-ensembles de Z³,
donc ils réutilisent ton énumération Z³, ta queue Z³ et ta machinerie C2, mises à l'échelle par q_max = max|q(x)|
(1, 1, 1, 2, 4, 4, 4). J'ai aussi fusionné tous les matériaux de `torus_g` dans un seul fichier.

À vérifier, dans cet ordre :
1. **Les charges q(x) sont-elles les bonnes ?** Écris ta propre énumération, depuis les positions cristallographiques
   (source citée), sans réutiliser mon code. Cu₂O et ABO₃ cubique idéal : vérifie la neutralité de maille, les premières
   couches, et compare aussi aux formes thêta de `experiments/F47_cristaux_charges/theta_check.py`.
2. **q_max multiplie-t-il bien les DEUX côtés ?** `tail_upper` et la borne inférieure C2. Si je n'avais mis le facteur
   que d'un côté, le contrôle C2 serait affaibli ou faux : construis le mutant correspondant et montre qu'il est attrapé.
3. **La queue Z³ mise à l'échelle par q_max est-elle une vraie borne supérieure ?** Écris l'argument, comme tu l'as fait
   pour les queues 2D et E8. Point délicat : |a(n)| ≤ q_max · r₃(n) demande que deux sites distincts n'aient jamais la
   même norme avec des charges qui s'ajoutent au-delà de q_max — vrai ici parce que chaque point de Z³ porte une seule
   charge, mais écris-le.
4. **Mutants** : au moins cinq de ton cru sur mes ajouts (charge inversée, q_max à 1 pour la pérovskite, décalage de
   parité faux, etc.), tous doivent être rejetés.

## 2. Wurtzite : à faire, je ne l'ai pas fait
`torus_g` a le matériau `wurtzite` (wurtzite idéale, c/a = √(8/3), u = 3/8, norme entière n = 72|x|² =
8(D₁²−D₁D₂+D₂²) + 3D₃²), mais **je ne l'ai pas mis dans le contrôleur**, parce que sa borne de queue demande un argument
de rayon de recouvrement pour une base hexagonale à 4 points, que je n'ai pas écrit. C'est à toi :
- établis une borne supérieure rigoureuse de Σ_{n>N} |a(n)| n^{−σ} pour la wurtzite idéale, avec son h explicite
  (rayon de recouvrement de l'ensemble des 4 sites par maille, pas une valeur devinée) ;
- ajoute le matériau au contrôleur avec cette borne, plus le volet C2 correspondant et un test unitaire ;
- si tu conclus que la borne n'est pas écrivable proprement avec cette structure de code, dis-le : on retirera
  `wurtzite` de `torus_g` ou on le marquera explicitement « palier X seulement ».
PREREG : `experiments/F48_wurtzite/PREREG.md` (tag `prereg/F48`). Il contient une **prédiction d'échec** : la cible
σ = 2,15 ne serait pas atteinte dans le budget, et la plus basse valeur certifiable tomberait dans [2,19 ; 2,197].
Ne la réajuste pas ; rends compte de ce que tu trouves.

## 3. Certification F46 et F47
Les certificats déjà dans `experiments/F46_non_charges/X/certs/` et `experiments/F47_cristaux_charges/X/certs/` ont été
produits avec **pad 0** : ils n'ont aucune marge pour le terme de bande E que le contrôleur ajoute, et ils sont rejetés.
Il faut **relancer les recherches avec une marge** (pad 0,02 suffit pour `cs` sur une bande de largeur 0,001), puis
contrôler. Pour chaque matériau, certifie la bande la plus basse que tu peux, par pas de 0,005 ou 0,001 :
- F46 : `cs` (dominance 2,2895), `fcc` (2,0422), `bcc` (2,3615) ;
- F47 : `cuprite` (2,1536), `perovA` (2,5009), `perovB` (2,0208), `perovO` (2,0638).
Donne pour chacun : la bande certifiée la plus basse, la marge, le nombre de feuilles, le temps. Les recherches qui
n'aboutissent pas se consignent telles quelles. **Aucun palier posé** ; tu proposes, Xav décide.

## 4. Livrables
Dans ton worktree, en commits locaux : `experiments/F44_temoins/V2_agy/REVIEW_MATERIALS.md` (points 1 et 2 du §1, avec
tes mutants et leurs sorties brutes), `experiments/F48_wurtzite/V2_agy/` (§2), `experiments/F46_non_charges/V2_agy/` et
`experiments/F47_cristaux_charges/V2_agy/` (§3), un `LOG.md` daté. Message de fin : ce qui passe, ce qui échoue, le
temps réel, tes désaccords avec cette consigne.

## 5. Lancement (pour Xav)
```sh
cd ~/xdev/AgoraSwarmHermes && PYTHONPATH=src python3 -c "
from pathlib import Path
from agora_control.integrations.worktree_manager import create_isolated_worktree
print(create_isolated_worktree(repo_dir=Path('/home/xavkal/SocrateAI-Scientific-FrustratedOptimality'),
      worktrees_root=Path('/mnt/data/xdev-cache/agora-wt'), tool='agy', task_id='cert-check-v2',
      base_ref='agora/claude/cert-check-materials'))"
# depuis le worktree imprimé (sonder le quota d'abord : agy -p ok --print-timeout 30s) :
mkdir -p /mnt/data/xdev-cache/agy-v2
agy --model "Gemini Carbon (High)" --mode auto --print-timeout 180m \
    --log-file /mnt/data/xdev-cache/agy-v2/agy.log \
    -p "$(cat experiments/F44_temoins/CONSIGNE_AGY_relance.md)" \
    > /mnt/data/xdev-cache/agy-v2/stdout.txt 2> /mnt/data/xdev-cache/agy-v2/stderr.txt
```
Noms de modèles exacts (`agy --model help`) : `Gemini Carbon (High)`, `Gemini Neon (High)`, `Gemini Helium (High)`,
`Gemini Hydrogen (High)`. Il n'y a pas de « Gemini 4 … ». Le modèle **par défaut** d'`agy` est tiers et son quota était
épuisé le 22 déc. (74 h) ; les modèles Gemini ont leur propre quota, donc toujours passer `--model` explicitement.
Si `RESOURCE_EXHAUSTED` sur un modèle Gemini : attendre la remise à zéro, ne pas basculer `agy` sur un modèle Claude.
