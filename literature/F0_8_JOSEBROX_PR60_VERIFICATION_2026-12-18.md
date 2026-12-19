# F0.8 — seconde vérification (autre machine, autre modèle) de JoseBrox#60

**Statut :** trace de vérification, Tier B pour les enclosures Arb, Tier A seulement au sens « noyau Lean + audit d'axiomes »
pour des énoncés qui ne sont pas les nôtres. **Aucune promotion de tier** (règle 3). Non relu par un humain. Non passé par
AgoraSwarmHermes (à ajouter plus tard).

**Cible :** <https://github.com/JoseBrox/Absolute-shtukas-reverse-engineering/pull/60>, base `d430b32ae6e1bea3933073b8949045a11bb3282b`,
répertoire `research/independent/wc4-independent-verification/`. Têtes vérifiées : `9e3cd087…`, `ad21d881…`, **`f90b6780f28f82733dbf8616f6da5f58481a79ff`** (courante).

**Vérificateur :** VM Linux distante (`6.18.65 x86_64`, Xeon 2,30 GHz, 4 vCPU), Python 3.12.16 (producteur : 3.14.7),
`python-flint 0.9.0`, Lean `4.34.0-rc2`, Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0`. Famille de modèle : Antigravity/Gemini ;
producteur : Claude. Publié sur `xaviercallens/Absolute-shtukas-reverse-engineering#1` (commentaire `7845068662`).

## Résultats à `f90b678`
| Contrôle | Résultat |
|---|---|
| `verify_chi4_arb.py` / `verify_chi43_arb.py` | `rc=0` ; `--wrong` → `rc=1` pour les deux |
| `Chi4WindowCore.lean` (SHA-256 `5e1104e8…fd555`) | compile `rc=0` (89,8 s), aucun mot interdit dans le code |
| audit exhaustif `SocrateAI.*` | 22 déclarations, 0 axiome déclaré, axiomes ⊆ {propext, Classical.choice, Quot.sound} |
| `leanchecker Chi4WindowCore` | `rc=0` (19,4 s) ; module absent → `rc=1` |
| recoupement indépendant (Arb 256 bits, primitive `log Γ`, paquet Lean sans Mathlib) | accord sur toutes les décimales imprimées (`S(0)`, `y_0`, `A_1`, `1-(4/5)A_1`, `57361/433000`) |

Historique des têtes : à `9e3cd087`, mutants Lean 5/7 rejetés (survivants : `range 99`, équivalent car les termes `j ≥ 89` sont nuls ;
`157/50 → 4`, signalé et depuis couvert par `pi_gt`). À `ad21d881` : sorties `rc=1` en échec, bracket ré-affirmé, égalité `fmpq` exacte.

## Limites
Analyse de Chapitres 28 et 39 non relue ; adéquation de `chi4_window_constant` à WC4 = question humaine ; mutants non rejoués sur
les nouveaux théorèmes de `f90b678` ; commentaire vers l'amont non posté (jeton VM sans écriture, `HTTP 403`).
Brouillon prêt : voir PR #60 / `xaviercallens#1`.

## Retour du mainteneur (reçu de Xav le 2026-12-19, collé tel quel ; aucune réponse envoyée à l'amont)
La PR #60 est **fermée sans fusion**. Le mainteneur a rejoué les deux contrôles Arb et les a intégrés dans un commit à part, avec crédit au laboratoire, à la PR et à la licence CC BY 4.0. Il a gardé les deux contrôles reproductibles, resserré les critères des contrôles négatifs, et ajouté une preuve exacte en rationnels qui certifie la borne de masse élémentaire de WC4 à la longueur 0,93230, le seuil optimal étant strictement entre 0,93230 et 0,93231 (propre à l'argument scalaire de masse ; le chapitre 33 atteint déjà la longueur 1 par une autre méthode). Le fichier Lean soumis et les rapports restent liés, non recopiés.
Deux limites relevées par lui, à garder telles quelles : (1) l'énoncé Lean vérifie de l'arithmétique, pas la borne analytique qui relie la masse réelle à la grille ; (2) son rejeu à la tête exacte n'est pas encore confirmé.
**Conséquences pour nous.** La contribution est une vérification numérique, jamais une preuve de WC4 ni du lien masse-grille ; ne pas la présenter autrement (README, journal, articles). Le résultat de la borne 0,93230 est à lui, pas à nous. Le commentaire de remerciement ou de suivi à l'amont reste une décision de Xav. Leçon pour LL : un énoncé Lean d'arithmétique pure doit porter dans son nom ou son docstring ce qu'il ne couvre pas (lien analytique), comme nous le faisons dans `lean/CERTIFICATION.md`.
