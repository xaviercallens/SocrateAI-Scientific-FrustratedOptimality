# Reproduire les résultats sur le réseau de Leech

Quatre niveaux, du plus rapide au plus long. Chacun se lance avec une commande, dit `PASS` ou `FAIL` étape par étape,
et rend un code de sortie 0 seulement si tout passe. Rien ne suppose notre machine.

| Niveau | Ce qui est contrôlé | Commande | Durée mesurée (*) |
|---|---|---|---|
| 0 | les fichiers sont ceux que nous avons publiés | `sha256sum -c --quiet SHA256SUMS` | quelques secondes |
| 1 | les certificats numériques (Arb) se recalculent | `python3 -I repro/numeric.py` | 5 min |
| 2 | les preuves Lean M1 à M4 et F1 compilent, axiomes, relecture par `leanchecker` | `repro/lean.sh` | 15 min, plus le téléchargement de Mathlib (environ 5 Go) |
| 3 | les mêmes, plus les 51 zéros (M3′) | `repro/lean.sh m3p` | 3 h 30 |

(*) Deux cœurs d'un Intel i7-4930MX de 2013, priorité basse ; téléchargements non compris.

## Niveau 0 : intégrité

    git clone https://github.com/xaviercallens/SocrateAI-Scientific-FrustratedOptimality.git
    cd SocrateAI-Scientific-FrustratedOptimality
    git checkout $(git log -1 --format=%H -- SHA256SUMS)
    sha256sum -c --quiet SHA256SUMS        # n'affiche rien si tout est bon

`SHA256SUMS` contient une ligne par fichier suivi par git, sauf lui-même. Il décrit le commit qui l'a modifié en
dernier ; c'est le rôle du `git checkout` ci-dessus. Plus tard, des fichiers ont pu changer normalement :
`python3 -I repro/sha256.py check` dit lesquels, y compris les fichiers ajoutés. Sous macOS : `shasum -a 256 -c SHA256SUMS`.

**Ce que cela ne prouve pas.** Une empreinte montre qu'un fichier n'a pas changé, pas qu'il est juste. Et comme
`SHA256SUMS` est dans le même dépôt, il protège d'une copie abîmée, pas de quelqu'un qui modifierait le dépôt entier :
pour cela, comparer avec une copie obtenue autrement (archive Zenodo, clone d'un tiers).

## Niveau 1 : calculs certifiés

Testé avec Python 3.14 (d'autres versions récentes devraient convenir), dans un environnement neuf :

    python3 -m venv .venv && . .venv/bin/activate
    python -m pip install --require-hashes -r repro/requirements.lock
    python -I repro/numeric.py

`repro/requirements.lock` fixe chaque paquet par l'empreinte publiée sur PyPI. Les scripts tournent sur une copie
temporaire dont les résultats ont été retirés ; le dépôt n'est pas modifié. Six étapes :

1. trois zéros à 90 chiffres, par deux formules différentes ;
2. ces trois zéros certifiés (principe de l'argument) ;
3. les 51 zéros certifiés ;
4. aucun zéro pour Re s ≥ 13,412 ;
5. les 51 disques **lus dans le fichier Lean**, testés par une autre méthode (Krawczyk) ;
6. les nombres de la démonstration à la main.

Les certificats sont comparés aux archives. « identical » : même fichier. « same verdicts » : mêmes réponses oui/non,
mais encadrements affichés autrement, ce qui peut arriver avec un autre processeur ou une autre version de FLINT.

Ce niveau ne refait pas la recherche des zéros (`scan.py`, 9 min), ni l'encadrement de sup Re ρ (F8), ni les
autres expériences du dépôt : voir le dossier de chacune.

## Niveaux 2 et 3 : preuves Lean

Il faut [elan](https://github.com/leanprover/elan), `git` et `python3`. Elan installe seul la version de Lean écrite
dans `lean/lean-toolchain`. Prévoir environ 10 Go de disque, et 12 Go de mémoire.

    repro/lean.sh          # niveau 2
    repro/lean.sh m3p      # niveau 3

Le script :

1. télécharge Mathlib déjà compilée (`lake exe cache get` ; `SKIP_CACHE=1` pour sauter l'étape ensuite) ;
2. compile chaque module avec `lake`, un à la fois (`LEAN_NUM_THREADS=4` pour aller plus vite, avec plus de mémoire) ;
3. demande à Lean les axiomes des théorèmes principaux (`repro/Axioms.lean`, `repro/AxiomsM3p.lean`) et refuse tout
   axiome autre que `propext`, `Classical.choice`, `Quot.sound` ; une preuve incomplète (`sorryAx`) est donc refusée ;
4. fait relire chaque module par le noyau avec `leanchecker` ;
5. compare les `.olean` obtenus à `repro/OLEAN_SHA256SUMS`, à titre d'information. Ces empreintes viennent de la construction
   du 17 déc. 2026 par ce script, depuis un clone neuf. Une autre machine ou un autre système peut donner d'autres empreintes
   sans que les preuves changent ; c'est la relecture par `leanchecker` qui compte.

Versions : Lean `v4.34.0-rc2`, Mathlib `85e3a25e006c35636f0e53b0e9296caca2685bc0` ; toutes les dépendances sont fixées
par commit dans `lean/lake-manifest.json`.

**Ce qu'il faut encore lire soi-même.** Le noyau vérifie les preuves, pas que les énoncés disent ce qu'on croit. Lire au
moins la définition de `leechCoeff` (`lean/FrustratedOptimality/LeechCoeff.lean`) et l'énoncé des théorèmes cités
dans le tableau du README. Mathlib est téléchargée compilée : on lui fait confiance, elle n'est pas relue ici.

**M5** (a(m) compte les vecteurs du réseau) utilise une autre version de Lean et une bibliothèque tierce ; il n'est pas
couvert par ces scripts. Voir `lean-m5/README.md`. Sa construction à partir d'un téléchargement neuf n'a pas été testée.

## Ce qui a déjà été reproduit

| Date | Niveau | Par qui, où | Résultat |
|---|---|---|---|
| 16–17 déc. 2026 | preuves Lean M1 à M4, M3′, F1 | un second agent Claude, clones neufs, même machine (`lean/LEECH_*_VERIFY.md`) | accepté |
| 17 déc. 2026 | 1 | agent Claude auteur des scripts, environnement neuf, même machine | 6/6, certificats identiques |
| 17 déc. 2026 | 3 | agent Claude auteur des scripts, clone neuf, même machine | 39/39 modules compilés, axiomes 17/17, `leanchecker` 39/39, 3 h 27 |
| 17 déc. 2026 | 0 et 1 | machine GitHub Actions (ubuntu-24.04, Python 3.14.10), run 50058014004, commit `5bdf074` | 6/6, certificats identiques |
| 17 déc. 2026 | 0, 1, 2 + sonde 3 (M3′ F6) | Google Antigravity (Gemini), red team indépendant, clone neuf, autre machine (Ubuntu 24.04.5, Linux 6.18.65, 4× Intel Xeon 2,30 GHz, Python 3.12.16), commit `1da4783` | 0 : 1505/1505 ; 1 : 6/6 identiques (147 s) ; 2 : 12/12 compilés, axiomes 13/13, `leanchecker` 12/12, 12/12 `.olean` identiques au bit près ; sonde 3 : `LeechZeroGen` + `LeechZeros51_M` (zéro #45) compilés, `leanchecker` OK, 2/2 `.olean` identiques au bit près ; niveau 3 complet (39 modules) non lancé (`repro/RED_TEAM_REPORT_2026-12-17_ANTIGRAVITY.md`) |
| 17 déc. 2026 | optimisation frustrée + audit red team | Google Antigravity (Gemini), même seconde machine (Rust 1.100.0, Python 3.12.16), commit `1da4783` | `rust/frustopt` 24/24 tests ; `cert_c phi3` (Φ₃ > 3×10⁻⁴, 1 784 073 boîtes, 183,7 s) et `cert_c s1` (f₁₆ m.c.c., 280 743 boîtes, 27,9 s) reproduits à la boîte près + audit Arb 100–300 bits (0 violation sur 400 boîtes et 100 000 intervalles) ; contrôles `cert2.py` OK ; 4 défauts de harnais/docs relevés (`LL.md`, LL-16) |

Par la route `lean/lc_leech.sh`, les constructions indépendantes des vérificateurs sur cette machine ont donné des `.olean`
identiques au bit près. Par `lake` (ce script), les `.olean` diffèrent de ceux de `lc_leech.sh` : les deux routes ne
produisent pas le même fichier ; deux constructions indépendantes par `lake` sur deux machines distinctes (Intel i7-4930MX
et 4× Intel Xeon, Linux 6.18.65) ont donné des `.olean` identiques au bit près sur les 14 modules comparés (les 12 du
niveau 2 plus `LeechZeroGen` et `LeechZeros51_M`).
**Aucune personne extérieure au projet n'a encore reproduit ces résultats**, à notre connaissance (l'audit
Antigravity/Gemini ci-dessus constitue une seconde certification sur une autre machine et avec un autre modèle, lancée par
le propriétaire du dépôt ; voir aussi les 4 défauts de harnais et de documentation consignés dans `LL.md`, LL-16).

Contrôles négatifs, faits le 17 déc. 2026 sur une copie : un disque de M3′ déplacé, le seuil 13,412 abaissé à 13,410 et une
sortie contenant `sorryAx` sont tous les trois refusés. Des contrôles adversariaux complémentaires menés par l'audit red
team (Antigravity/Gemini) ont cependant mis en évidence 4 contournements ou défauts dans les scripts de contrôle et la
documentation (`repro/RED_TEAM_REPORT_2026-12-17_ANTIGRAVITY.md`, `LL.md`, LL-16).

## Nous envoyer un résultat

Un échec nous intéresse autant qu'une réussite. Ouvrir une *issue* avec : le commit (`git rev-parse HEAD`), le niveau, le
système et le processeur, la sortie complète du script, et ce que vous avez modifié.

## Red team

Consigne pour un reproducteur ou une red team externe : `repro/RED_TEAM.md`.

## Pour les mainteneurs

Avant de pousser un changement, une fois tout ajouté à l'index :

    git add …
    python3 -I repro/sha256.py write && git add SHA256SUMS

`SHA256SUMS` est calculé sur le contenu ajouté à l'index de git, pas sur les fichiers de travail. Quand il change sur `main`, GitHub
refait les niveaux 0 et 1 sur une autre machine (`.github/workflows/reproduce.yml`). Quand `lean/` ou `repro/` change sur
`main`, ou à la demande (*Run workflow*), GitHub refait le niveau 2 (`.github/workflows/lean.yml`) : elan et Lean sont
téléchargés à une version fixe et vérifiés par leur empreinte sha256, puis `repro/lean.sh` tourne avec un seul fil
(16 Go de mémoire sur ces machines). Le niveau 3 n'y est pas refait. Ce workflow n'a pas encore tourné sur GitHub :
tant qu'aucune exécution verte n'y est liée, il ne compte pas comme reproduction. `lean/lake-manifest.json` doit être
suivi par git pour que les dépendances y soient celles fixées ici. `repro/OLEAN_SHA256SUMS` est à
refaire dès qu'un fichier Lean du tableau change, même un commentaire.
