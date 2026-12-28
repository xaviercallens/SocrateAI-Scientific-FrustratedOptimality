# PC — Blende : 2,196 (PR 57) ou 2,2065 (F41) ?

28 déc. 2026. Producteur : Claude (Claude Code, machine de Xav). Lot PC du PREREG `prereg/PINCE` (sha256
ad87494ed4f984b3…). Lecture et rejeu seulement. Aucun palier n'est posé ; V2 faite par agy sur 3eb59c9 : accept_with_notes (fin du fichier).
`paper/` n'a pas été touché.

## Réponse

**C'est la même quantité, et aucun des deux calculs n'est faux.** Les deux scripts certifient la même
inégalité de dominance de la première couche pour la même série |a(n)| :

S(σ) = Σ_{n ≠ 3} |a(n)| n^{−σ} / (|a(3)| 3^{−σ}) < 1, ce qui équivaut à « marge > 0 » dans F41.

Les deux nombres sont deux **majorants certifiés** du même seuil vrai σ_dom ≈ 2,19553. 2,196 est le plus serré.
L'écart vient de la **queue** (n > N) : F41 la borne par tout ℤ³, ce qui revient à prendre une densité 1 au lieu de 1/8.
Elle est ainsi environ 8 fois trop large. Le pas de grille ne joue pas : 2,196 = 4392/2000 est sur la grille de F41.

## Lignes de code (commits sur `main` @ 2959e0e)

| | F41 (`fbb3b58`) | PR 57, h117 (`8105005`) |
|---|---|---|
| quantité | `experiments/F41_diamond_dominance/E1/dom_diamond_v3.py:56-58` : `margin(k) = a1·(n1/4)^(−s) − (Σ_{n≠n1} k_n (n/4)^(−s) + tail_d(s))` | `experiments/XCHECK_ramanujan_round10/h117.py:48-49` : `S = (partial(4..N) + tail) / (3^(−s)·|a(3)|)` |
| coefficients | `dom_diamond_v3.py:11-27`, comptes du diamant (n en unités de 1/4) | `h117.py:21`, `|a_zns(n)| = [8∣n] r₃(n/4) + [n ≡ 3 mod 8] r₃(n)/2` |
| troncature | `dom_diamond_v3.py:8`, N = 20 000 | `h117.py:17-18`, N = 142² = 20 164 |
| queue | `dom_diamond_v3.py:9-10`, `tail_d(s) = 4^s · tail3(s)`, majorant de Σ_{v ∈ ℤ³, \|v\|²>N} \|v\|^{−2s} (densité 1) | `h117.py:22,42-45` puis `round10_lib.py:184-202`, `tail3(s, 142, m=4, 1/8, 1/8, …)` : encadrement des deux côtés, densité de classes 1/8 |
| grille | `dom_diamond_v3.py:65-71`, pas 1/2000, bissection → k = 4413 | `h117.py:57-60`, deux abscisses fixées 2,195 et 2,196 |

F32 (`experiments/F32_dominance/E1/dom_arb.py:9-14`, `80afd14`) fait le même calcul que F41, avec la même queue
`tail(s)` sur ℤ³ et des coefficients |a| + 1e-8. Cela explique pourquoi F32 et F41 donnent tous deux 2,2065.

## Ce qui a été rejoué (après le tag `prereg/PINCE`, posé le 28 déc. à 10:11:05 +0100)

1. **h117.py** (PR 57), `python3 h117.py` dans `experiments/XCHECK_ramanujan_round10/` : rc = 0 en 8 s. La sortie
   est identique à `outputs/h117_output.json`, au champ `seconds` près (`PC/h117_replay_output.json`).
   S_zns(2,195) ∈ [1,000884 ; 1,001285] > 1 et S_zns(2,196) ∈ [0,998857 ; 0,999254] < 1 ; témoin K3 : S_zns(2,2065) ∈ [0,97793 ; 0,97830].
2. **dom_diamond_v3.py** (F41), python-flint 0.9.0, 200 bits, sur une copie isolée : rc = 0 en 43 s. La sortie est
   identique à `E1/v3_run_output.txt` ; seule la ligne de durée ajoutée par `time` diffère (`PC/f41_v3_replay_output.txt`).
   k = 4413, σ_dom = 2,2065, marge [0,007231534864 ± 9,44e-15] ; tous les contrôles passent.
3. **Pont** (`PC/pc_bridge.py`, sortie `PC/pc_bridge_output.txt`). Il réutilise les fonctions des deux scripts sans
   changer de méthode. Il trouve **0 écart** entre les comptes de F41 et les |a_zns| de h117 pour n ≤ 20 000, et la même
   première couche (n = 3, coefficient 4). À σ = 2,196, en unités de F41 :

| | partielle / premier terme | queue / premier terme | S |
|---|---|---|---|
| F41 | 0,99586 (n ≤ 20 000) | 0,026496 | 1,02235 > 1, marge négative |
| h117 | [0,995874 ; 0,995875] (n ≤ 20 164) | [0,002983 ; 0,003380] | [0,998857 ; 0,999254] < 1 |

Sans queue, F41 donnerait déjà 0,99586 < 1. Tout l'écart vient donc de la queue : 0,0265 / 0,0032 ≈ 8, soit le
rapport des densités (ℤ³ entier contre 1/8).

## Verdict de PC1 (prédiction figée)

Le texte figé de PC1 dit : « les deux nombres mesurent des choses différentes (S n'est pas l'équation de dominance
de F41, ou la queue est traitée autrement). Si c'est la même quantité, l'un des deux calculs est faux. »

- La branche « S n'est pas l'équation de dominance de F41 » est **fausse** : c'est la même équation, avec les mêmes coefficients.
- La branche « la queue est traitée autrement » est **vraie** : c'est toute la différence.
- La phrase conditionnelle est **fausse** : on a bien la même quantité, mais aucun calcul n'est faux. Ce sont deux
  majorants du même seuil, le second plus fin.

PC1 est donc **tenue par sa seconde branche**. Son cadre (« même quantité ⇒ un calcul faux ») était erroné.

## Ce que cela implique (rien n'est modifié)

- Le seuil vrai de dominance de la blende (et du diamant, qui a les mêmes |a|) est dans ]2,195 ; 2,196[. Cela
  s'accorde avec 2,19553254307… trouvé par le vérificateur V2 de F41 (`F41_diamond_dominance/RESULT.md`).
- h117 donne Re s ≥ 2,196 sans zéro pour la blende. C'est un peu sous le demi-plan 2,200 cité par le PREREG pour
  l'article 1 (F42), et cela ne contredit pas les six bandes de F42 en échec sous 2,200 : ce sont des échecs de méthode, pas des zéros.
  Abaisser 2,200 ou 2,2065 dans un texte est une décision de Xav. Le palier de h117 reste « B proposé, V2 faite par agy
  (accept_with_notes, `XCHECK_ramanujan_round10/verification_agy/REPORT.md`) ».
- Je n'ai pas redérivé la borne de queue `tail3` de `round10_lib.py` : je m'appuie sur l'étape 4 du rapport d'agy
  (encadrements de la queue vérifiés jusqu'à 400²). Un vérificateur V2 de PC devrait la relire.

## Non fait

PA et PB ne sont pas commencés (arrêt à la fin du lot PC). `estim_nacl.py` est copié tel que reçu ; il n'est **pas** exécuté.

## Vérification V2 et corrections (28 déc. 2026)

Rapport : `PC/V2_agy/REPORT.md` (agy, Gemini Carbon High, commit 3eb59c9). Verdict : **accept_with_notes**. agy a redérivé `tail3` sur
papier (encadrement valable des deux côtés), l'a testé jusqu'à n = 10⁶, a recalculé S avec deux bibliothèques et confirme que tout l'écart vient de la queue.
Corrigé ensuite : deux bornes basses arrondies vers l'intérieur (1,000885 → 1,000884 ; 0,998858 → 0,998857) ; `pc_bridge.py` rendait
rc = 0 même avec un coefficient faussé (il échoue maintenant : mutant rejoué, rc = 1) et n'imprimait pas la somme partielle de h117.
Note F3 (sans effet sur le résultat) : F32 ajoute 1e-8 aussi au premier coefficient, ce qui décale sa marge de +6,5·10⁻¹⁰ du mauvais côté.
Ces corrections sont du texte de producteur : elles ne sont pas couvertes par le rapport.
