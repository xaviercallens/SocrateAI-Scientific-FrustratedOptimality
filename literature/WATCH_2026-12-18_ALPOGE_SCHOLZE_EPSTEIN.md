# Veille bibliographique et formelle (18 décembre 2026) : Alpöge, Scholze, OpenAI, zêtas d'Epstein et réseaux

> **Statut :** Note de veille datée du 18 décembre 2026. **Aucune promotion de tier** (`AGENTS.md`, règle 3). **Aucun énoncé Lean figé modifié** (règle 1). **Aucune revendication de nouveauté** (`LL.md`, LL-13). Les prépublications, billets et dépôts GitHub cités ci-dessous ne sont **pas relus par des pairs** sauf mention contraire ; ils ne doivent jamais être cités comme des théorèmes établis sans mention de leur statut.
> **Rédaction :** Google Antigravity (Gemini), à la suite du point de suivi du 18 décembre 2026. En attente de relecture humaine et d'un vérificateur indépendant (`AGENTS.md`, règle 2).

### Légende des niveaux de lecture

Chaque source ci-dessous porte explicitement son niveau de vérification réel le 18 décembre 2026 :

| Code | Signification |
|---|---|
| `[T]` | Page primaire ou texte complet consulté directement |
| `[A]` | Résumé (abstract) et métadonnées d'en-tête consultés directement |
| `[P]` | Article de presse ou synthèse tierce consulté directement |
| `[S]` | Extrait de moteur de recherche ou citation secondaire uniquement (**document source non ouvert**) |
| `[in repo]` | Vérifié directement dans un fichier du présent dépôt |

---

## 0. Synthèse exécutive

1. **Correction factuelle majeure sur Alpöge (7 → 16 déc. 2026) :** l'état « rien de nouveau depuis les 41 énoncés du 7 décembre » est **dépassé**. Le 12 décembre, Levent Alpöge a transmis 14 archives Lean à Andrew Sutherland (MIT). Entre le 12 et le 16 décembre, Sutherland a vérifié et publié les archives originales et une **édition lisible** (`15` projets, `100 327` modules, `14 579 190` lignes de Lean `v4.34.1`) : **41/41 énoncés** prouvés, **448/448 contrôles** passés (2 comparateurs + 5 noyaux + `lake comparator`) et **50/50 rejeux** complets (`leanchecker --fresh` et `lean4lean --fresh`), sur les 3 axiomes standard uniquement `[T]`. Le code original était toutefois **obfusqué** (`282 317` identifiants codés), et la fidélité sémantique des énoncés reste expressément hors du périmètre des noyaux `[T, P]`.
2. **Chtoucas absolus — la définition reste absente :** selon Peter Scholze (MathOverflow `#518553`, réponse `#519575`, édition du 14 déc. 2026), Alpöge lui a indiqué que **le code Lean publié ne contient pas la définition des chtoucas** `[T]`. Le brouillon d'ULAM.AI du 15 décembre (`shtukas-over-spec-z.pdf`, 60 pp., désormais lu directement `[T]` dans `literature/NOTE_2026-12-18_ULAM_SHTUKAS_SPEC_Z.md`) infère une condition de Frobenius (`w347031`) dans 6 projets (en précisant qu'il s'agit de sa propre inférence). En conséquence, la règle de `program.md` (**budget réduit, 1 jour au plus** sur `LadderE1.lean` / `MultiplicityEngine` tant que la « bonne définition » n'est pas publiée) **demeure active**.
3. **OpenAI `openai/math` (12–15 déc. 2026) :** sur le lot du 12 décembre (12 manuscrits), Sutherland rapporte au 14–15 décembre **ERH** (famille 384, `199 784` lignes) : tous contrôles verts ; **`abc`** (famille 383, `248 201` lignes) : **4/4 challenges verts** après correction du fichier challenge de `MinimalFourTermException` le 15 déc. (preuves inchangées au bit près) ; **conjecture de Schanuel** (famille 382, `1 410 020` lignes, incluant l'indépendance algébrique jointe de $\pi$ et des $\log p$) : tous les contrôles achevés verts (y compris `lean4lean --fresh`), seul `leanchecker --fresh` mono-processus ayant saturé les 384 Go de RAM après 24 h 35 sans rien rejeter `[T]`. Quatre autres papiers (dont la conjecture de Beal) ont été ajoutés le 14 déc. au soir `[P]`.
4. **Réseaux et zêtas d'Epstein 3D (audit `LL-13`) :** la prépublication de **Matthew J. Colbrook** (1er déc. 2026, Zenodo `10.5281/zenodo.24718708`, formalisation Lean 4.35 `epstein-transition-lean` du 11 déc. 2026) n'était jusqu'ici répertoriée que par son `README` dans `literature/FORMAL_revue_2026-12.md` et n'est **pas encore citée** dans nos articles `.tex`. Son texte mentionne explicitement le réseau `m.c.c.` (`K`) et l'inégalité $2\theta_K(t) < \theta_F(t) + \theta_B(t)$ pour $t$ assez grand, qui s'inverse après intégration de Mellin à $s = 3/2$ `[A/S]`. Une comparaison prioritaire (`FD-S4`) s'impose avant toute revendication de nouveauté sur `C3-sharp`, `F20` et `F25`.
5. **Correctif `D1`–`D4` — ouvert en PR #5 (en attente d'audit indépendant) :** absent de `/home/antigravity/upload/` et du dépôt en début de veille, le correctif a été ouvert entre-temps dans la **PR #5** (`repro/harden-controls-ll16`, commit `4b384cf`, 18 déc. 2026 à 11 h 33 UTC, 13 fichiers dont `repro/test_controls.py` et `repro/FIX_LL16.md`). Aucun fichier `repro/` ni `lean/` n'est modifié ici (`AGENTS.md`, règle 2) ; la PR #5 reste à auditer indépendamment.

---

## 1. Alpöge–Anonymous–Claude (7 → 16 décembre 2026)

> **Pourquoi le point de presse transmis indiquait encore « rien de nouveau » :** l'article Medium / Towards AI cité (`https://pub.towardsai.net/an-anthropic-mathematician-says-claude-helped-prove-the-abc-conjecture-149ebab79bfc`, Aya Mahmoud ; page inaccessible au navigateur) reflète d'après les extraits de recherche l'état antérieur au 12 décembre (« 41 files of theorem… » sans preuves) `[S]`. À ne pas confondre non plus avec l'archive RH/GRH du **20 novembre 2026** (`17 374 215` lignes de Lean `4.33.1`, `[S]`).

### 1.1 Chronologie vérifiée

| Date (2026) | Événement | Source |
|---|---|---|
| 7 déc. | Levent Alpöge annonce 41 énoncés Lean (`statements_only.tar.gz`, avec `sorry`), obtenus avec Claude et un co-auteur anonyme, sans publier les preuves ni de fichier définissant les « chtoucas absolus ». | `[T]` MIT, `[S]` Kingy |
| 12 déc. | Le même après-midi que la publication d'OpenAI, Alpöge envoie **14 archives** (`.tar`) en privé à Andrew Sutherland (MIT). | `[T]` MIT, `[P]` Quanta |
| 12–14 déc. | Sutherland compile et vérifie les 15 projets « tels que reçus » en bac à sable : les noyaux Lean défaut et `paranoid` acceptent chaque cible et chaque énoncé correspond au fichier publié. Quelques vérificateurs externes s'arrêtent sans rien rejeter (`con-leche`/`con-ron` embarqués sur 18/56 fichiers, `nanoda` en débordement de pile sur 2, `lean4lean` de `VojtaConjecture` non terminé). | `[T]` MIT |
| 14–15 déc. | Publication des archives originales (`original/`). Onze corrections locales (sans changer aucun énoncé) permettent à tous les vérificateurs externes de terminer. Création mécanique d'une édition lisible (`projects/`) + une 12e correction dans `EpsDetFinThree.lean` (deux appels `simp` remplacés par `ac_rfl`, car le renommage modifiait l'ordre canonique des facteurs). | `[T]` MIT |
| 16 déc. (16 h 08 UTC) | Édition lisible finale (`https://github.com/AndrewVSutherland/alpoge-anon-claude`) : `2 193` déclarations, espaces de noms et champs nommés individuellement (`504` repris des énoncés publiés), le reste renommé par dictionnaire sur les `282 317` codes. Correction de 3 lignes dans 3 fichiers non importés des projets 14 et 15. Recompilation et contrôle complets verts. | `[T]` MIT |
| 17 déc. | *Quanta Magazine* (Konstantin Kakaes) documente l'obfuscation et les critiques communautaires (Johan Commelin, Daniel Litt, et communiqué du 15 déc. de l'*Advisory Group on Mathematics and Artificial Intelligence*). | `[P]` Quanta |

### 1.2 Métriques exactes de la vérification MIT (`math.mit.edu/~drew/alpoge-anon-claude/`) `[T]`

- **Base logicielle :** Lean `v4.34.1` et Mathlib `d13f23b7`, aucune autre dépendance.
- **Volume :** `14` tarballs, `15` projets Lean ; comptés projet par projet (plusieurs fichiers apparaissent dans plusieurs projets), **`100 327` modules** et **`14 579 190` lignes** de Lean au-dessus de Mathlib. Compilation sur machine 192 cœurs (AMD EPYC 9R14 / 9R45) depuis un Mathlib précompilé.
- **Énoncés publiés :** **`41/41`** prouvés, par **`59` théorèmes** dans **`56` fichiers de preuve** (incluant `abc` sur $\mathbb{Q}$, sur corps de nombres et relatif, holomorphie d'Artin, conjecture de Dedekind, ERH, Faltings/Mordell/Roth/Ridout/Shafarevich/Subspace effectifs, Bombieri–Lang, Bogomolov–Miyaoka–Yau, Erdős–Szemerédi, Fueter–Pólya, uniformité de Serre, problème de Skolem et positivité, Szpiro, torsion, Vojta, Zilber–Pink).
- **Les 8 contrôles par fichier** (sur exports `lean4export`) : `con-leche --compare`, `con-ron --compare`, noyau Lean `v4.36.0` défaut (`leanchecker --from-export`), `leanchecker-paranoid`, `nanoda`, `con-leche`, `con-ron`, `lake comparator` → **`448/448` passent**.
- **Rejeux de clôture complète** (depuis zéro, Mathlib inclus) : `leanchecker --fresh` (`v4.34.1`) et `lean4lean --fresh` (`v4.34.1`) → **`50/50` passent**.
- **Axiomes et traçabilité :** chaque cible dépend uniquement des trois axiomes standard (`propext`, `Classical.choice`, `Quot.sound`). Exports `lean4export` compressés `zstd` (~30 Go) et horodatages **RFC 3161** archivés. Le script `tools/check_final.py` reconstruit chaque fichier de l'édition lisible à partir des archives reçues, des tables `names/` et de `edits/edits.patch`.
- **Théorèmes supplémentaires et ponts :** **`62`** théorèmes additionnels identifiés dans les preuves ; **`60`** disposent d'un énoncé autonome sur Mathlib seul et passent **`480/480`** contrôles (3 ont nécessité un second passage de `lake comparator` avec `nanoda` mono-thread après un débordement de pile). Onze courts fichiers font le pont entre ces théorèmes supplémentaires et `Formal Conjectures` (`14` énoncés conformes, `2` négations, `8` résultats partiels — comparaison d'énoncés, pas de preuve), en plus des ponts vers `Formal Conjectures` pour deux énoncés publiés (`abc` rationnel et `ERH`, `[T, P]`).
- **Projet le plus proche de notre dépôt :** **`14-l-function-zeros`** (`release: project-zeros`) — `ArtinHolomorphy`, `DedekindConjecture`, `ExtendedRiemannHypothesis` : **`6 408` modules**, **`918 800` lignes**, compilation en `29 min 54 s`, tous contrôles verts.

### 1.3 Obfuscation et réserves essentielles

- **Obfuscation :** les archives reçues contenaient des identifiants tels que `lemma w230929.v036057` (`282 317` codes). D'après Sutherland (cité par *Quanta*), les preuves ont été « assainies par renommage de variables » pour limiter les fuites d'informations sur le modèle interne d'Anthropic `[P]`.
- **Fidélité sémantique (*specification gap*) :** Sutherland rappelle explicitement : *« These checks show that Lean accepts proofs of the published statements. Whether those statements say what is intended is a separate question, not settled here. »* `[T]`. Johan Commelin (Mathlib Initiative, cité par *Quanta*) souligne qu'à la différence des énoncés d'OpenAI du 12 décembre (pris dans Mathlib / `Formal Conjectures`), ceux d'Alpöge reposent sur une quantité importante de code neuf `[P]`.

---

## 2. Chtoucas absolus, Peter Scholze, ULAM.AI et rétro-ingénierie

### 2.1 Position exacte de Peter Scholze (MathOverflow `#518553`) `[T]`

Dans sa réponse et ses commentaires sur `https://mathoverflow.net/questions/518553/` (10 déc. 2026, édités les 12 et 14 déc. 2026), Peter Scholze précise :

1. **Correspondance terminologique :** sans connaître le contenu mathématique des revendications d'Alpöge, il rapporte après un contact récent que *« his "absolute shtuka" is meant to be what I call a "shtuka over Spec(Z)" »*, objet hypothétique de son cours actuel au MPIM (Bonn).
2. **Précision sur la vulgarisation (« les entiers vus comme une forme ») :** le résumé X cité par l'utilisateur (`https://x.com/plevchen/status/2131137897851912626`, non ouvert directement `[S]`) est une formule grand public approximative. En géométrie algébrique, $\operatorname{Spec}(\mathbb{Z}) = \{(0)\} \cup \{(p) : p \text{ premier}\}$ est le *schéma* (spectre) des entiers, analogue arithmétique d'une courbe sur $\mathbb{F}_q$. La glose « forme » provient probablement soit de l'analogie géométrique avec une courbe, soit du mot allemand *Gestalten* (« formes / figures »), sujet d'un cours antérieur de Scholze (2026) qu'il juge décisif dans son programme (avec la géométrisation de Langlands local réel).
3. **Objet pertinent pour les problèmes diophantiens :** Scholze ajoute que, pour les problèmes diophantiens, l'élément central n'est pas tant les chtoucas eux-mêmes que **l'espace sur lequel ils vivent** — une *« Weil-type incarnation of $\operatorname{Spec}(\mathbb{Z})$ »* admettant une notion de différentielles et une **classe de Kodaira–Spencer arithmétique**.
4. **Édition du 12 déc. 2026 :** dans les papiers déposés par OpenAI (`abc`, Vojta, etc.), aucune mention de « chtoucas » ; leur méthode est entièrement sans rapport avec son travail.
5. **Édition critique du 14 déc. 2026 :** *« The Lean announced by Alpöge has been made public. Alpöge told me that the definition of shtukas is not in there. »*

### 2.2 ULAM.AI : trois documents distincts *(mis à jour `[T]` le 18 déc. 2026)*

> Voir la lecture critique complète `[T]` dans `literature/NOTE_2026-12-18_ULAM_SHTUKAS_SPEC_Z.md` (avec recoupement direct des modules Lean `M32461.lean`, `M69616.lean`, `M29208.lean`, évaluation sur la grille `Ladder.E2.MultiplicityEngine`, et script reproductible `literature/check_ulam_shtuka_props.py`).

1. **Brouillon du 15 décembre 2026 — *Shtukas over $\operatorname{Spec}\mathbb{Z}$: definition, calculus and use* `[T]` :**
   - PDF (60 pp., `https://www.ulam.ai/archive/shtukas-over-spec-z.pdf`, SHA-256 `9288b547…ad3ba1`) et source TeX (`https://www.ulam.ai/archive/shtukas-over-spec-z.tex`, SHA-256 `72b699dd…2147a`), signés `\author{ulam.ai}` (annoncés par P. Chojecki).
   - Extrait `v746865` (présent dans les 15 projets) et `w347031` (présent dans 6 projets : `01`, `02`, `06`, `13`, `zeros`, `zilber-pink` ; **absent** du projet `11` sur `abc` rationnel). L'appellation « chtouca sur $\operatorname{Spec}\mathbb{Z}$ » est explicitement déclarée comme une **inférence d'Ulam.AI** ; ni l'existence, ni `abc`, ni ERH, ni Artin ne sont prouvés dans ce document.
2. **Suite catégorielle (datée 15 déc., mise en ligne 16 déc. 2026) — *Arithmetic shtukas over $\operatorname{Spec}\mathbb{Z}$* `[A]` :**
   - `https://www.ulam.ai/archive/arithmetic-shtukas.pdf` *(tiret simple, 36 pp., `771 234 o`)*. Propose des catégories abéliennes sur $\mathbb{Z}$ dont `v746865` serait l'ombre numérique (existence ouverte ; dans `JoseBrox` `CP121-C`, l'axiome de torsion d'exposant borné `Z2` tel qu'imprimé est réfuté en présence de complétude générique).
3. **Prépublication antérieure du 26 septembre 2026 `[S, extraits directs du PDF]` :**
   - Przemysław Chojecki (Ulam AI), *Arithmetic Shtukas with Moving Legs and Arithmetic Descent* (`https://www.ulam.ai/archive/arithmetic_shtukas.pdf`, *tiret bas*, 26 sept. 2026). Travail antérieur à l'annonce d'Alpöge, inspiré par Scholze : montre qu'un flot divisible ($\mathbb{R}_{\ge 1}$) ne peut porter de modification non triviale le long d'un diviseur invariant fixe (Prop. 2.7), introduit des *clocked shtukas* à pattes mobiles sur le *Gestalt* $[\mathcal{M}(\mathbb{Z})]_{\mathrm{Berk}}$, et précise explicitement (§1.4) ne pas construire l'espace global de Scholze.

### 2.3 Rétro-ingénierie communautaire (`JoseBrox`) `[S]`

Le dépôt `https://github.com/JoseBrox/Absolute-shtukas-reverse-engineering` (12 déc. 2026) explore une piste heuristique (cohomologie de Habiro, classes d'Eisenstein, polylogarithmes elliptiques supérieurs). Il indique explicitement ne pas reconstruire la définition non publiée d'Alpöge et qu'aucune construction globale n'est établie (les notes `CP-E01`/`CP-E02` restent locales/restreintes ; une note du 15 déc. examine deux contraintes sur les hauteurs découlant de la proposition d'ULAM.AI `[P]`).

### 2.4 Conséquence pour `program.md` et `LadderE1.lean` `[in repo]`

Dans `program.md` (lignes 31–33), le jalon `LadderE1.lean` (Stepanov–Bombieri sur $\mathbb{F}_q[X]$, `S1`–`S7`, et spécification `MultiplicityEngine`, `E2`) est encadré par la règle : *« Budget réduit, 1 jour au plus […]. Dès que la définition des « chtoucas absolus » est publiée, arrêt et lecture de la définition »*. **Cette limite reste en vigueur** tant qu'aucune définition officielle n'est publiée (le plafond n'est pas levé par l'inférence non revendiquée d'ULAM.AI). À noter également que *Levent Horizon* (15 déc.) signale que la note RH de novembre d'Alpöge et le manuscrit ERH de décembre d'OpenAI s'inspirent tous deux de la méthode de multiplicité de Stepanov (par relèvements thêta chez Alpöge, par géométrie tensorielle chez OpenAI) `[P]`.

---

## 3. OpenAI `openai/math` (11–15 décembre 2026)

Le 12 décembre 2026, OpenAI a ajouté **12 manuscrits** (datés du 11 déc., non relus par des pairs, présentés comme données de recherche brutes) dans `openai/math`, suivis de **4 autres manuscrits** le 14 décembre au soir (dont la conjecture de Beal) `[P, S]`. Le tableau ci-dessous résume les **trois** pages de vérification MIT d'Andrew Sutherland (avec Claude Code, toutes sur Lean `v4.34.1` et Mathlib `d13f23b7` identique au bit près à une copie vierge, machine 192 cœurs AMD EPYC, bac à sable sans réseau) :

| Famille `openai/math` | Commit / maj MIT (UTC) | Volume (modules / lignes) | Challenges / théorèmes | Verdict MIT | Réserves clés | Source |
|---|---|---|---|---|---|---|
| **384 — ERH** (Dedekind, RH, GRH, Hecke, Artin) | `0a7d702ba75d` / 14 déc. 01:05 | `1 081` / `199 784` | `2` / `5` (3 axiomes) | **Tous verts** (`leanchecker` et `lean4lean` sur `2 008` modules incluant `927` modules `abc`, `con-leche`, `con-ron`, `nanoda`, `paranoid`, `lake comparator`) | `ExtendedRiemannHypothesis K` quantifie sur toute `Z` vérifiant `IsDedekindZeta K Z` sans asserter l'existence du prolongement (contrairement à `HeckeArtin` qui prouve `∃ L`). Conforme textuellement à `Formal Conjectures` (`dafc97c4`). | `[T]` |
| **383 — `abc`** (classique, effectif, supérieur, 4 termes) | `d8a83e95f278` / 15 déc. 14:23 | `1 189` / `248 201` (`ClassicalABC` : `507` / `104 499`) | `4` / `11` (3 axiomes) | **4/4 verts** (tous noyaux + `lake comparator` + Comparator `v4.34.0`) | Le 12 déc., `MinimalFourTermException` échouait aux comparateurs sur un terme de preuve d'instance auxiliaire ; le 15 déc., OpenAI a édité **uniquement** le fichier challenge (exports de solution identiques au bit près). `ClassicalABC` conforme textuellement à `Formal Conjectures`. | `[T]` |
| **382 — Schanuel** ($e, \pi$, $e^e$, 4 exp., logs complexes) | `0a7d702ba75d` / 14 déc. 01:05 | `5 993` / `1 410 020` (`Schanuel` : `5 984` / `1 409 397`) | `9` / `14` (3 axiomes) | **Tous contrôles achevés verts** (y compris `lean4lean --fresh` en `1 h 05 min`, `nanoda`, `con-leche`, `con-ron`, `paranoid`, `lake comparator`) | Le rejeu mono-processus `leanchecker --fresh` (`v4.34.1`) a épuisé les `384 Go` de RAM après `24 h 35 min` sans rien rejeter (*« not a verdict »*). `schanuel`, `algebraicIndependent_e_pi`, `exp_exp_transcendental`, `four_exponentials_conjecture` conformes textuellement à `Formal Conjectures`. | `[T]` |

**Points saillants pour notre programme :**
- **D5 / D6 (RH/GRH/ERH) :** il existe désormais **deux** preuves formelles Lean indépendantes de RH/GRH/ERH (Alpöge nov./déc. et OpenAI déc., toutes deux non relues en revue et soumises au *specification gap*). Dans `ExtendedRiemannHypothesis.lean`, la preuve OpenAI est ~87× plus courte que l'archive Alpöge de novembre (`199 784` lignes contre `17,37 M`) et ~4,6× plus courte que `14-l-function-zeros` (`918 800` lignes).
- **`FD-L1` (atteinte de $\sigma^*(\Lambda_{24})$) :** la famille 382 inclut non seulement `schanuel`, mais aussi `OAI.NumberTheory.Transcendence.MixedTate.algebraicIndependent_pi_primeLogs` (indépendance algébrique jointe sur $\overline{\mathbb{Q}}$ de $\pi$ et de $\log p$ pour tous les premiers $p$). *Attention :* l'indépendance *linéaire* sur $\mathbb{Q}$ des $\{\log p\}$ était déjà inconditionnelle (théorème fondamental de l'arithmétique) ; Schanuel renforce à l'indépendance *algébrique* jointe avec $\pi$, ce qui ne règle pas automatiquement l'atteinte de $\sigma^*$ sur le tore de Bohr $\mathbb{T}^\infty$ mais ouvre un outil formel précis à examiner (`FD-S2`).
- **Beal (14 déc.) :** mentionné par *Quanta* (17 déc.) dans le lot de 4 papiers ajoutés le 14 déc. au soir `[P]` ; une page MIT dédiée n'a pas été trouvée dans nos requêtes (non vérifié directement).

---

## 4. Prépublications récentes (oct.–déc. 2026) : réseaux et zêtas d'Epstein

| Référence | Date / statut | Contenu clé | Déjà dans le dépôt ? | Lien avec nos pistes |
|---|---|---|---|---|
| **M. J. Colbrook** (DAMTP, Cambridge), *The FCC–BCC transition for the three-dimensional Epstein zeta function*, PDF DAMTP, Zenodo `10.5281/zenodo.24718708` ; cert. `MColbrook/epstein-transition-certificate` ; Lean 4.35 `MColbrook/epstein-transition-lean` (`Challenge.lean`, 28 énoncés, 11 déc.) `[A/S]` | 1er / 11 déc. 2026 — prépublication non relue, formalisée Lean 4.35 (`LeanCert`) | Règle Sarnak–Strömbergsson pour $0 < s < 3$ (convention `|v|^{-s}`, transition à $s = 3/2$ : BCC $< 3/2$, FCC $> 3/2$, les deux à $s = 3/2$), avec stabilité $O(\sqrt{\varepsilon})$ en déformation logarithmique. **Mentionne explicitement `m.c.c.` (`K`)** : $2\theta_K(t) < \theta_F(t) + \theta_B(t)$ pour $t$ assez grand, inégalité inversée après intégration ($H_{3/4}(K) > H_{3/4}(F)$). | Partiel : `FORMAL_revue_2026-12.md` (`[README only]`), `paper/itp2027/`. **Absent** de nos deux articles `.tex` et de `F9_frontier/LIT_optimality.md` ! | **Priorité `FD-S4`** : auditer la remarque `m.c.c.` face à `C3-sharp`, `F20` et `F25` (où à $\alpha^* \approx 1{,}4105$, `m.c.c.` reste au-dessus de FCC/BCC, cohérent avec $a_c \approx 10{,}7445$). |
| **Z. Qiu, X. Cheng, H. Hao, J. Liu**, `arXiv:2612.01679v1` `[A/S, in repo]` | 1er–2 déc. 2026 — prépublication non relue (Arb, non formalisée) | Même plage en convention `|x|^{-2s}` ($0 < s < 3/2$, transition à $s = 3/4$), transversale ($3/5000 < \frac{d}{ds}(H_s(B) - H_s(F)) < 9/10000$), certificat Arb (`76 535` feuilles). | **Oui** (`F9_frontier/LIT_optimality.md`, `\cite{QCHL26}` dans les deux `.tex`). | `FD-S4`, `FD-O5`. |
| **S. Luo & J. Wei**, `arXiv:2609.17356v1`, `2609.37615v1`, `2610.31456v1` ; **C. B. Muratov & M. Novaga**, `arXiv:2610.29732v1` `[in repo]` | Sept.–oct. 2026 — prépublications non relues | Thêta 3D & Epstein convergent ($s > 3/2$), $D_4$ en $d = 4$, Yukawa 3D ($\kappa_* \approx 1{,}7179$), Coulomb 3D ($s = 1/2$, BCC). | **Oui** (`F9_frontier/LIT_optimality.md`). | `FD-O2`, `FD-O5`, `FD-PQL2`. |
| *Bessel-Function Expansions and Terras decomposition of the Inhomogeneous Epstein Zeta Function with Applications to Lattice Theory*, `arXiv:2612.10574v1` (auteurs non récupérés — à vérifier avant citation dans un article) `[A/S]` | 7 déc. 2026 (ResearchGate `418989162`, 8 déc.) — prépublication non relue | Décomposition de Terras récursive pour $\mathcal{Z}_n(s, G, x, y, \mu)$ (décalage $x$, phase $y$, masse $\mu > 0$), prolongement méromorphe, zéros triviaux, constantes de Madelung, Lennard-Jones, Buckingham, Yukawa ; cite `EpsteinLib`. | **Non** | Boîte à outils pour `FD-L3` (trous profonds de Leech), `FD-PC1` (Casimir massif) et `F19`. |
| **G. Di Fratta & V. V. Slastikov**, *Vortex crystallization in rapidly rotating Bose-Einstein condensates: I. Single-crystal selection and bulk vortex density*, `arXiv:2612.25476v1` `[A]` | 15 déc. 2026 — prépublication non relue | Sélection d'un monocristal triangulaire ($A_2$) dans l'intérieur d'un condensat de Gross–Pitaevskii 2D ($\Omega \to 1$) ; déformation cumulée d'ordre 1 de divergence fixée et de partie sans divergence libre (torsion radiale). | **Non** | Contraste pour `FD-PQL1` / `FD-PQL2` (monocomposant $A_2$ vs bi-échelle). |
| **R. Stolzenberg**, *The sausage conjecture in dimensions five and higher*, `arXiv:2612.12173v1` (après l'entrée $d = 24$ `PALOMAR-2026-12-03-000076`) `[S]` | 3 / 7 déc. 2026 — prépublication non relue, produite avec Claude | Revendique la conjecture de la saucisse de L. Fejes Tóth pour $d \ge 5$ (dont $d = 24$) avec preuves Lean 4 / Mathlib (`decide` dans le noyau ; l'entrée Palomar $d = 24$ est passée par Comparator + `nanoda` + `con-ron`). | **Non** | Contraste empilements *finis* (saucisse) vs *infinis* ($\Lambda_{24}$ en $d = 24$) ; modèle de registre multi-noyaux `Palomar` (`FD-S1`). |

*Notes internes concurrentes (18 déc. 2026) `[in repo]` :* (1) `experiments/F21_niemeier/` (Claude, `35144c8`, tags `prereg/F21` et `prereg/F21-b` ; **vérifié `accept_with_notes`** dans `VERIFY.md` au commit `e398d0a`, rejeu clone neuf identique au bit près, 9 zéros relocalisés indépendamment, 4 mutants détectés, en attente de verdict humain) certifie un nouveau zéro de Leech près de `12.726345 + 1401.9757 i` (bord gauche `12.7253`, plus à droite que `12.696351 + 875.0112 i` / bord gauche `12.68635`), 3 zéros pour $h = 2$ ($A_1^{24}$), et des demi-plans sans zéro $U(h)$ pour les 19 nombres de Coxeter $h$ (réfutant les estimations Bohr de type Drive pour $h = 3$, $4$ et $46$). (2) `experiments/F22b_crystal_zeros/` (`70bb63f`, renommé à `e8468d8`, en attente de vérificateur) re-certifie 3/3 zéros rebelles ($\Re s > 3/2$) de NaCl chargé et du diamant par constantes thêta, intégration rigoureuse et Rouché (constante de Madelung NaCl à `1e-25`).

---

## 5. Correctif `D1`–`D4` (en attente) et leçons de vérification

- **État du correctif `D1`–`D4` (`LL.md`, LL-16) :** le message du 18 décembre décrit un patch (testé sur 30 cas de mutation) corrigeant l'arrondi vers le bas (`12,6863`), la vérification complète des 51 disques et de leur empreinte dans `repro/numeric.py`, le balayage global `axiom`/`sorry` de tous les modules Lean, et la suppression de la mention du workflow `lean.yml` absent. Ce correctif vient d'être ouvert dans la **PR #5** (`repro/harden-controls-ll16`, commit `4b384cf`, 18 déc. 2026 à 11 h 33 UTC, basée sur `e8468d8` ; dernier commit sur `repro/` dans `main` : `c2a2215`). Conformément à `AGENTS.md` (règle 2 : *producteur ≠ vérificateur*), nous ne modifions aucun fichier `repro/` ni `lean/` ici ; la PR #5 est prête pour un audit indépendant (30+ tests de mutation, `repro/numeric.py`, recalcul de `SHA256SUMS` après recalage sur `e398d0a`, et contrôle Lean).
- **Quatre pratiques à reprendre du protocole Sutherland (déc. 2026) pour notre piste `FD-S1` :**
  1. **Multi-noyaux sur export `lean4export` :** rejouer nos 39 modules Leech au-delà de `leanchecker` seul, avec `leanchecker-paranoid`, `nanoda`, `con-leche`, `con-ron`, `lake comparator` et `lean4lean --fresh` (les 39 modules sont ~2 570× plus petits que les 15 projets d'Alpöge, donc le coût est minime).
  2. **Séparation stricte Challenge / Solution :** comparer un fichier challenge minimal (énoncés figés seuls compilés sur un Mathlib vierge) contre la solution via `con-leche --compare` et `con-ron --compare` — ce qui élimine structurellement le risque de falsification des énoncés.
  3. **Horodatage et empreintes des exports :** archiver les SHA-256 des exports `lean4export` (et un horodatage RFC 3161) en plus de `SHA256SUMS`, et vérifier l'identité au bit près de Mathlib/dépendances en bac à sable sans réseau (pertinent aussi pour `lean-m5/` / `TauCeti`).
  4. **Transparence du *specification gap* :** conserver dans chaque `*_VERIFY.md` la relecture humaine des définitions (y compris l'existence non vacante des objets quantifiés, comme remarqué sur `IsDedekindZeta`).

---

## 6. Index des sources citées (vérifiées le 18 décembre 2026)

- `[T]` A. Sutherland (MIT), *Verification of the Alpöge–Anonymous–Claude Lean proofs* (maj 2026-12-16 16:08 UTC) : https://math.mit.edu/~drew/alpoge-anon-claude/ (dépôt : https://github.com/AndrewVSutherland/alpoge-anon-claude).
- `[T]` A. Sutherland (MIT), *The extended Riemann hypothesis: verification status* (maj 2026-12-14 01:05 UTC) : https://math.mit.edu/~drew/erh/
- `[T]` A. Sutherland (MIT), *The abc conjecture: verification status* (maj 2026-12-15 14:23 UTC) : https://math.mit.edu/~drew/abc/
- `[T]` A. Sutherland (MIT), *Schanuel's conjecture: verification status* (maj 2026-12-14 01:05 UTC) : https://math.mit.edu/~drew/schanuel/
- `[T]` P. Scholze (réponse et commentaires), *Would a shtuka over $\operatorname{Spec}\mathbb{Z}$ prove effective results in number theory?*, MathOverflow `#518553` (10 déc. 2026, éditions 12 et 14 déc. 2026) : https://mathoverflow.net/questions/518553/
- `[P]` K. Kakaes, *Among a new set of huge AI-generated proofs, evidence of intentional obfuscation*, *Quanta Magazine* (17 déc. 2026) : https://www.quantamagazine.org/updates/transformation/among-a-new-set-of-huge-ai-generated-proofs-evidence-of-intentional-obfuscation/
- `[P]` *Levent Horizon*, *What does Frobenius have to preserve?* (15–16 déc. 2026) : https://leventhorizon.com/entry/ulam-shtuka ; *Absolute shtuki* (16 déc. 2026) : https://leventhorizon.com/entry/absolute-shtuki ; *Did either group use absolute shtuki for abc?* (15–16 déc. 2026) : https://leventhorizon.com/entry/two-routes
- `[S]` P. Chojecki (Ulam AI), *Arithmetic Shtukas with Moving Legs and Arithmetic Descent* (26 sept. 2026) : https://www.ulam.ai/archive/arithmetic_shtukas.pdf
- `[T]` ulam.ai, *Shtukas over $\operatorname{Spec}\mathbb{Z}$: definition, calculus and use* (15 déc. 2026, 60 pp.) : https://www.ulam.ai/archive/shtukas-over-spec-z.pdf (source TeX : https://www.ulam.ai/archive/shtukas-over-spec-z.tex ; analysé dans `literature/NOTE_2026-12-18_ULAM_SHTUKAS_SPEC_Z.md`).
- `[A]` ulam.ai, *Arithmetic shtukas over $\operatorname{Spec}\mathbb{Z}$* (daté 15 déc., mis en ligne 16 déc. 2026, 36 pp.) : https://www.ulam.ai/archive/arithmetic-shtukas.pdf
- `[S]` J. Brox, *Absolute-shtukas-reverse-engineering* (12 déc. 2026) : https://github.com/JoseBrox/Absolute-shtukas-reverse-engineering
- `[S]` A. Mahmoud, *An Anthropic Mathematician Says Claude Helped Prove the abc Conjecture*, Towards AI / Medium (inaccessible au navigateur ; contenu antérieur au 12 déc. d'après extraits) : https://pub.towardsai.net/an-anthropic-mathematician-says-claude-helped-prove-the-abc-conjecture-149ebab79bfc
- `[A/S]` M. J. Colbrook, *The FCC–BCC transition for the three-dimensional Epstein zeta function* (1er déc. 2026) : https://www.damtp.cam.ac.uk/user/mjc249/pdfs/epstein-transition.pdf (Zenodo DOI `10.5281/zenodo.24718708`, Lean 4.35 : https://github.com/MColbrook/epstein-transition-lean, certificat : https://github.com/MColbrook/epstein-transition-certificate/).
- `[A/S]` Z. Qiu, X. Cheng, H. Hao, J. Liu, *Body-centred cubic and face-centred cubic lattices as minimizers of the three-dimensional Epstein zeta function* (1er–2 déc. 2026) : https://arxiv.org/abs/2612.01679 (également `experiments/F9_frontier/LIT_optimality.md`).
- `[A/S]` *Bessel-Function Expansions and Terras decomposition of the Inhomogeneous Epstein Zeta Function with Applications to Lattice Theory* (7 déc. 2026 ; auteurs non récupérés) : https://arxiv.org/html/2612.10574v1
- `[A]` G. Di Fratta, V. V. Slastikov, *Vortex crystallization in rapidly rotating Bose-Einstein condensates: I. Single-crystal selection and bulk vortex density* (15 déc. 2026) : https://arxiv.org/abs/2612.25476
- `[S]` R. Stolzenberg, *The sausage conjecture in dimensions five and higher* (7 déc. 2026) : https://arxiv.org/abs/2612.12173 (et entrée $d = 24$, 3 déc. 2026 : `PALOMAR-2026-12-03-000076`).
