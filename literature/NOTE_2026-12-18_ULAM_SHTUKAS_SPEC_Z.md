# Lecture critique `[T]` et utilisation : *Shtukas over $\operatorname{Spec}\mathbb{Z}$* (Ulam.AI, 15 déc. 2026)

> **Statut :** Note de lecture primaire `[T]` et vérifications reproductibles (18 décembre 2026). **Aucune promotion de tier** (`AGENTS.md`, règle 3). **Aucun énoncé Lean figé modifié** (règle 1). **Aucune revendication de nouveauté** (`LL.md`, LL-13). Les prépublications Ulam.AI et les archives Alpöge ne sont **pas relues par des pairs**. En attente de relecture humaine et d'un vérificateur indépendant (règle 2).
> **Grille de lecture :** `program.md` (lignes 31–34) — lecture de la définition candidate des chtoucas absolus au travers de [`Ladder.E2.MultiplicityEngine`](../lean/FrustratedOptimality/LadderE1.lean).

---

## 1. Identification exacte et levée d'ambiguïté (trois PDF Ulam.AI distincts)

La veille précédente (`literature/WATCH_2026-12-18_ALPOGE_SCHOLZE_EPSTEIN.md`, §2.2) ne distinguait que deux documents d'Ulam.AI et ne citait le brouillon du 15 décembre que par voie secondaire `[P/S]`. L'examen direct de `https://www.ulam.ai/archive/` montre **trois** documents distincts (attention au tiret bas `_` vs tiret `-`) :

| Document / URL | Date / taille | Contenu exact | Statut de lecture |
|---|---|---|---|
| `arithmetic_shtukas.pdf` *(tiret bas)* — P. Chojecki, *Arithmetic Shtukas with Moving Legs and Arithmetic Descent* | 26 sept. 2026 | Antérieur à Alpöge : *clocked shtukas* à pattes mobiles sur $[\mathcal{M}(\mathbb{Z})]_{\mathrm{Berk}}$ (ne construit pas l'espace global de Scholze, §1.4). | `[S]` |
| **`shtukas-over-spec-z.pdf`** *(objet de la présente note)* — `\author{ulam.ai}` (annoncé par P. Chojecki), *Shtukas over $\operatorname{Spec}\mathbb{Z}$: definition, calculus and use* | 15 déc. 2026 (`12:18:58 UTC`), **60 pages**, `802 576 o` (PDF) / `301 203 o` (TeX, 1 640 lignes) | Extraction et transcription de la structure **numérique** `v746865` + condition de Frobenius `w347031` depuis les 14 archives Lean d'Alpöge (`Deicyde/alpoge-dec14`). **Ne prouve ni l'existence, ni `abc`, ni ERH, ni Artin.** | **`[T]`** (PDF SHA-256 : `9288b5471eaed7db31e592e826bb8657de0a37c0e0dedf5f15ee6d3413ad3ba1` ; TeX SHA-256 : `72b699dd9a80cfdf2e434c29cb45a89fd5a6ce5e701456743056732cec22147a`) |
| `arithmetic-shtukas.pdf` *(tiret simple)* — `\author{ulam.ai}`, *Arithmetic shtukas over $\operatorname{Spec}\mathbb{Z}$* | Daté 15 déc. 2026 (`Last-Modified: 16 déc. 10:32:30 UTC`), 36 pages, `771 234 o` | Suite **catégorielle** proposant des catégories abéliennes sur $\mathbb{Z}$ dont l'objet précédent serait l'ombre numérique. Existence ouverte ; l'axiome de torsion d'exposant borné `Z2` combiné à la complétude générique est **réfuté** tel qu'imprimé dans `JoseBrox` (`CP121-C`). | `[A]` (résumé TeX lu directement) |

*Note sur l'attribution :* le PDF porte `\author{ulam.ai}` ; le fil X d'annonce (`https://x.com/prz_chojecki/status/2132815816559087927`, non ouvert par le navigateur `[S]`) est publié par Przemek (Przemysław) Chojecki. La page `https://shtuki.wiki/entry/absolute-shtuki` (canonique `https://shtuki.space/entry/absolute-shtuki`, SPA JavaScript ; même projet de synthèse que *Levent Horizon*) renvoie explicitement vers la réponse de Peter Scholze sur MathOverflow (`https://mathoverflow.net/a/519575`, lue directement `[T]`).

---

## 2. Résolution de la tension apparente (Alpöge / Scholze / `shtuki.wiki` vs Chojecki)

Sur MathOverflow (`#519575`, question `#518553`, lu `[T]`), Peter Scholze écrit :
- en avertissement initial : *« Also, critically, I think the "key definition" mentioned by Alpöge may be different from the definition of shtukas. »*
- en édition du 14 décembre 2026 : *« The Lean announced by Alpöge has been made public. Alpöge told me that the definition of shtukas is not in there. »*

Il n'y a **pas de contradiction** avec le PDF d'Ulam.AI :

1. **Aucune définition géométrique/conceptuelle des chtoucas absolus ne figure dans le code Lean public.** Comme Ulam.AI le reconnaît expressément dans son résumé et ses §§15 et 17, il n'y a dans les 15 projets ni espace $S \times \operatorname{Spec}\mathbb{Z}$, ni théorie cohomologique, ni famille au-dessus d'objets tests $S$, ni flot unique $\mathbb{R}_{\ge 1}$ spécialisant en chaque Frobenius, ni classe de Kodaira–Spencer arithmétique, ni pattes (*legs*) au sens de Drinfeld ou Scholze–Weinstein.
2. **Ce qu'Ulam.AI a extrait est l'ombre numérique réellement compilée**, et l'appellation « chtouca sur $\operatorname{Spec}\mathbb{Z}$ » est **expressément revendiquée comme une inférence d'Ulam.AI** (§1, ligne 73 : *« The name is ours: nothing in the source says which declaration is the announced notion »*).
3. **Recoupement direct ligne à ligne dans le Lean d'Alpöge (`Deicyde/alpoge-dec14`, `[T]`) :** nous avons ouvert directement trois modules cités par la concordance (§18) d'Ulam.AI et confirmé la fidélité de leur transcription :
   - `Arithmetic/project-13/src/P/M32461.lean` (`structure v746865 extends w058570 ℚ`) : contient exactement `(A1)` objet sur $\mathbb{Q}$, `(A2)` `prod`, `(A3)` `dense`, `(A4)` modèles locaux $\ell$-typiques `pl` avec `padicValInt ℓ q` et spécialisation pure `w199037`, `(A5)` inégalité produit `w626813` pondérée par `Real.log ℓ`, et `(A6)` réductions `res`/`red` vers `AlgebraicClosure (ZMod P.1)` dont le défaut est borné par l'indice local `w738573`.
   - `Arithmetic/project-13/src/P/M69616.lean` (`def w347031`) :
     $$\forall P \text{ premier},\ \forall t \in \overline{\mathbb{F}}_P^{\kappa\times\iota},\ \forall S \in \operatorname{Sub}_M(\iota),\quad \dim\bigl(t^{(P)}_*\operatorname{red}_P S\bigr) = \dim\bigl(t_*\operatorname{red}_P S\bigr),$$
     suivi de `def w963912 : Prop := Nonempty v746865 → ∃ A : v746865, w347031 A` (Thm. 5.6(ii) : on peut toujours remplacer les réductions d'un objet arithmétique pour satisfaire `w347031`).
   - `Arithmetic/project-zeros/src/P/M29208.lean` (`def w238839`) : correspond mot pour mot à l'énoncé $P(L, \delta)$ de la Définition 12.4 (et sa variante `w536640`).
4. **Portée réelle de `w347031` :** `v746865` est présent à l'identique dans les **15 projets** (`100 481` fichiers, `39 600` distincts), tandis que `w347031` n'apparaît que dans **6 projets** (`01`, `02`, `06`, `13`, `zeros`, `zilber-pink`) et est **absent** du projet `11` (`abc` sur $\mathbb{Q}$, Roth, Subspace, groupes de classes). En d'autres termes, `abc` rationnel n'utilise même pas la condition de Frobenius, et la constante obtenue est une tour d'exponentielles $c \le 2^{2^{2^{12n+90}}}\operatorname{rad}(abc)^{1+1/(n+1)}$ (Annexe A).

---

## 3. Ce qu'est la définition — et pourquoi elle est « loin d'être jolie »

La définition complète d'Ulam.AI (Déf. 2.1, 4.1, 5.1, 5.2, 5.3) empile **cinq couches** (~29 axiomes : `(D1)–(D5)`, `(O1)–(O7)`, `(T1)–(T10)`, `(A1)–(A6)` + `w347031`, soit ~`2 500` lignes de définitions réparties sur ~`350` modules de la clôture d'imports) :

1. **Structure linéaire à dimension réelle (`(D1)–(D5)`) :** un $\mathbb{Q}$-espace $W$ muni de familles de sous-espaces distingués $\operatorname{Sub}(\iota) \subseteq W^\iota$ stables par $\cap, +, t_*, t^*$ et d'une dimension relative $\operatorname{rel} \in [0, \infty]$ normalisée par $\dim W = 1$ (cadre des géométries continues de von Neumann).
2. **Filtrations gaussiennes indexées par des chemins de partitions (`(O1)–(O7)`) :** pour toute chaîne pondérée de partitions d'un produit fini d'ensembles finis $\Omega$, une filtration $F(x)$ de $W$ telle que chaque **paire** $(F(x), F(x'))$ soit conjointement gaussienne centrée, avec covariance donnée par le produit scalaire d'entropie de Shannon sur les paires comonotones. *(Les triples n'ont pas de loi jointe prescrite : le treillis $\operatorname{Sub}_M(\mathrm{pt})$ est modulaire, pas distributif ; deux chaînes engendrent un sous-treillis distributif par Birkhoff, trois non.)*
3. **Modèles locaux de réseaux à exposants réels (`(T1)–(T10)`, `(A4)`) :** en chaque premier $\ell$, une structure de réseaux $T_\ell$ avec multiplication par $\pi^t$ ($t \in \mathbb{R}$), $q \cdot 1$ agissant comme $\pi^{v_\ell(q)}$, une spécialisation pure $\operatorname{spz}_\ell$ de rang $\dim S$, et une application continue $\lambda_\ell : \operatorname{Fil}(M) \to X_{T_\ell}$ (classiquement l'application exponentielle vers l'immeuble de Bruhat–Tits de $\mathrm{GL}_r$, Prop. 15.5).
4. **Inégalité produit entropique (`(A5)`) :** pour des marches $U_j \in \mathcal{U}_F$ et une matrice entière $v \in \mathbb{Z}^{\rho \times n}$, la somme $\sum_\ell \log \ell \sum_i \operatorname{rel}_{T_\ell}(\operatorname{spz}_\ell S_i, \operatorname{spz}_\ell S_{i-1} + v_i o_\ell)$ est majorée par un **transport optimal régularisé par entropie** :
   $$\Bigl(\sum_j \eta(\dim U_j) + \sum_{j,i}\bigl(w_{ji}\log|v_{ji}| + \eta(w_{ji})\bigr)\Bigr)^+, \qquad \eta(u) = -u\log u.$$
5. **Réductions sur $\overline{\mathbb{F}}_p$ (`(A6)`) et invariance de Frobenius (`w347031`) :** réductions $(M_p, F_p)$ dont le défaut est borné par l'indice local à $p$, plus $\dim t^{(p)}_*\operatorname{red}_p S = \dim t_*\operatorname{red}_p S$ (classiquement équivalent à la descente sur $\mathbb{F}_p$ / $\mathbb{Z}_p$, c'est-à-dire un **chtouca sans patte**, Prop. 5.4 et 15.1).

**Pourquoi l'objet est « loin d'être joli » :**
- L'axiomatique est un **échafaudage ad hoc** construit pour coder numériquement des dimensions normalisées de polynômes auxiliaires en coordonnées de Witt (dérivée arithmétique de Buium $c_1(z) = (z - z^p)/p \bmod p$), **sans** objet géométrique sous-jacent.
- Ses deux symétries (changement d'échelle $\mathbb{R}_{>0}$ de `(O4)` et torsion de Frobenius $t \mapsto t^{(p)}$ de `w347031`) **ne sont reliées par aucun axiome**.
- L'existence de `v746865` (Thm. 8.7, non relue par Ulam.AI) repose sur une **borne inférieure de complexité booléenne/tensorielle** (`w026558`, réseaux de tri et fonctions sur $\mathbb{F}_2^n$) produisant une fonctionnelle *flat* sur des tenseurs entiers placés dans $\mathbb{R}^2$, puis une *structure de Liouville* (Déf. 8.6), puis des hauteurs $J, \Delta_\ell$.

---

## 4. Lecture à travers la grille `Ladder.E2.MultiplicityEngine` (`program.md`)

`program.md` (lignes 31–34) demande de comparer toute définition candidate à notre structure naïve [`Ladder.E2.MultiplicityEngine`](../lean/FrustratedOptimality/LadderE1.lean). Voici le diagnostic exact champ par champ :

| Champ / rôle dans `Ladder.E2` | Version naïve (`LadderE1.lean`) | Remplacement réel chez Alpöge (selon Ulam.AI §§10–12) | Pourquoi `E2` ne s'instancie pas directement |
|---|---|---|---|
| `aux : ℕ → ℕ → ℤ` | Un unique entier non nul | Un objet arithmétique `v746865` + un calcul de chiffres gaussien (Déf. 10.1) + une *longueur* $\operatorname{len}(x, x') = \Theta \cdot \operatorname{rel}_{M_p}([x], [x'])$ modélisant des polynômes en **coordonnées de Witt** de poids $< N$ | Un entier ne se dérive pas ; le modèle travaille sur des dimensions *normalisées* (réelles) en caractéristique $p$ pour un $p$ sélectionné par une fonction degré (Thm. 10.4). |
| `divisible : p^m ∣ aux x m` | Divisibilité simultanée par tous les $p \le x$ | Spécialisations $\operatorname{spz}_\ell$ pondérées par $\log \ell$ + **échange de Frobenius** (Lem. 12.3 : $\dim t_* R_\iota(\sigma S) = \dim t'_* R_\iota(S)$) → borne unilatérale lissée de Chebotarev $P(L, \delta)$ **par classe de conjugaison** $c \in \Gamma$ | `P(L, δ)` sépare les classes de Frobenius pour garder des **coefficients positifs** (lemme de Landau, Prop. 12.6 et 13.2) et coupe entre $x$ et $qx$ via un premier **totalement décomposé** $q$. |
| `small : log\|aux\| ≤ m(x + O(x/m + m))` | Borne archimédienne élémentaire | Inégalité produit entropique `(A5)` + fonction degré d'Arakelov (Déf. 10.5, $\deg U \ge -h(\dim U)$) + borne de corrélation $\operatorname{Cor}_T(f)$ pour Artin (§13) | La « taille » est un maximum d'assignation régularisé par entropie, pas un module d'entier ; l'exposant est $x^{-\delta}$ pour tout $\delta < 1/2$ (pas $\delta = 1/2$ strict à cause du biais des puissances premières $p^2$ et des facteurs $\log x$). |

**Conclusion sur `FD-S3` et le plafond de 1 jour (`program.md`) :**
- Le plafond de **1 jour au plus** sur `LadderE1.lean` **reste strictement actif** (la définition officielle des chtoucas absolus n'est toujours pas publiée, et la construction réelle d'Alpöge ne passe pas par `MultiplicityEngine`).
- En revanche, si l'on décide ultérieurement d'écrire une spécification `E2-bis` (hors de ce commit, sans toucher aux énoncés figés), elle doit cibler **la chaîne $P(L, \delta) \implies$ absence de zéros/pôles sur $\Re s > 1 - \delta$** (Prop. 12.6 et 13.2 via Landau + caractère de Heilbronn), beaucoup plus courte et directement formalisable en Mathlib que `MultiplicityEngine`.

---

## 5. Synthèse des audits indépendants de `JoseBrox` (`CP-108` et `CP-121`)

Dans `JoseBrox/Absolute-shtukas-reverse-engineering` (commit `d430b32a`), deux séries d'audits indépendants évaluent les deux papiers Ulam.AI de décembre 2026 :

1. **`CP-108` (audit de `shtukas-over-spec-z.pdf`) :**
   - **Progrès positifs (`ulam-heights.md`, `ulam-disjoint-heights.md`) :** prouve les deux propriétés manquantes de la question §18(1) d'Ulam (convexité de $J(\beta)$ et invariance sous ajout d'un chemin de support disjoint) et établit la dualité minimax exacte de la borne `(A5)` :
     $$B(\beta) = \max_{\substack{w \ge 0,\; w\mathbf{1}=\mathbf{1},\; w^\top\mathbf{1} \in \partial J(\beta)}} \sum w_{ji}\log(c_{ji}/w_{ji}) = \inf_{z \in \mathbb{R}^m}\Bigl(\sum_j \log \sum_i c_{ji} e^{z_i} + J'(\beta; -z)\Bigr).$$
   - **Obstructions (`ulam-rank-frobenius.md`) :** (a) l'axiomatique n'assure pas l'unicité littérale (doubler l'objet $W \oplus W$ préserve les axiomes) ; (b) **aucun automorphisme d'ordre** du treillis distingué ne peut envoyer $F_p(x)^a \mapsto F_p(cx)^a$ à seuil fixe pour $c \ne 1$ (preuve par $\limsup$ dénombrable et Chebyshev) — ce qui répond par la négative à la question §18(7) à seuil fixe.
2. **`CP-121` (`ulam-second-audit.md`, `completion-boundary.md`, audit de `arithmetic-shtukas.pdf`) :**
   - **Réfutation du Problème 12.2 tel qu'imprimé (`CP121-C §1`) :** l'axiome de torsion d'exposant borné `Z2` (un seul entier non nul annulant tout quotient saturé) est **incompatible** avec la complétude du treillis générique (Déf. 7.3) : un seul sous-objet $S = \bigvee_i (1, p_i) B_i$ manque un rang positif modulo **chaque** premier $p_i$ (contredit `Z2`). Réparation proposée par quotient de Serre modulo rang générique nul.
   - **Exclusion des fibres de dimension finie (Problème 12.1, `ulam-second-audit.md §2`) :** même sans `S2`, aucun modèle mesurable à fibres de dimension finie (même non bornée) ne réalise la structure gaussienne infinie (rigidité finie des marches unitaires $x_j \cdot v_j = j\beta$).

---

## 6. Vérifications indépendantes et ponts concrets vers l'optimalité frustrée

Le script reproductible [`literature/check_ulam_shtuka_props.py`](check_ulam_shtuka_props.py) (sortie archivée : [`literature/check_ulam_shtuka_props.out`](check_ulam_shtuka_props.out), `python-flint 0.9.0` à 256 bits, `1,781 s`) vérifie indépendamment quatre propositions d'Ulam.AI et les applique (à titre exploratoire **Tier C**, sans numérologie) à nos réseaux :

1. **Descente de Frobenius et défaut de patte (Prop. 5.4 & 15.2) :**
   - $\mathbb{F}_4^2$ (exhaustif sur les `256` matrices) : `7` sous-espaces, `5` $\mathbb{F}_2$-rationnels (`leg = 0`), `2` avec `leg = 1`.
   - $\mathbb{F}_4^3$ (projecteur noyau exact + `1 500` matrices aléatoires, graine `20261218`) : `44` sous-espaces, `16` $\mathbb{F}_2$-rationnels (`leg = 0`), `28` avec `leg = 1`.
   - **Frustration minimale (Ex. 6.5, 3 droites de $K^2$) :** chaque paire $(Y_i, Y_j)$ admet une loi jointe binaire valide ($\mathbb{P}(Y_i=1)=1/2$, $\mathbb{P}(Y_i=Y_j=1)=0$), mais aucune loi jointe triple n'existe ($\sum_{i=1}^3 \mathbb{P}(Y_i=1) = 3/2 > 1$). *(Analogie structurelle de non-compatibilité marginale, pas d'équivalence revendiquée avec `F25`.)*
2. **Cocycle de retenue de Kontsevich / Connes–Consani (Prop. 17.2) :** congruence du quotient de Fermat vérifiée exhaustivement sur $\mathbb{F}_p^2$ pour $p \in \{3, 5, 7, 11\}$ ; identité de 1-cocycle de l'entropie binaire vérifiée à $< 10^{-70}$ en Arb 256 bits.
3. **Évaluation exploratoire de $P(L, \delta)$ (`w238839`, Déf. 12.4) sur nos corps de zêtas de réseaux (`p ≤ 1 000 000`, `78 498` premiers) :**
   - Lemme 12.5 (Frullani) vérifié : $w(1) = 25/12$, $\int_0^\infty (g(u) - g(qu))\,du/u = 4\log q$ (erreur $< 10^{-25}$ pour $q \in \{13, 37, 109\}$, tous $\equiv 1 \pmod{12}$, totalement décomposés dans $\mathbb{Q}$, $\mathbb{Q}(\sqrt{-3})$ et $\mathbb{Q}(i)$).
   - Extrait à $q = 109$ (`main = 4 log 109 / |Γ|`) :

| $x$ | Corps / classe | Somme ($p \le 10^6$) | Terme principal | Queue est. | $\sqrt{x}(\text{somme} + \text{queue} - \text{main})$ |
|---:|---|---:|---:|---:|---:|
| 40 | $\mathbb{Q}$ (`E_8`, `D6`) | `17.447985` | `18.765392` | `0.012960` | `-8.250044` |
| 100 | $\mathbb{Q}$ (`E_8`, `D6`) | `17.894990` | `18.765392` | `0.032400` | `-8.380016` |
| 100 | $\mathbb{Q}(\sqrt{-3})$, $p \equiv 1 \pmod 3$ (`A_2`, `D5`) | `8.710590` | `9.382696` | `0.016200` | `-6.559055` |
| 100 | $\mathbb{Q}(\sqrt{-3})$, $p \equiv 2 \pmod 3$ (`A_2`, `D5`) | `9.124025` | `9.382696` | `0.016200` | `-2.424711` |
| 100 | $\mathbb{Q}(i)$, $p \equiv 1 \pmod 4$ ($\mathbb{Z}^2$) | `8.707930` | `9.382696` | `0.016200` | `-6.585656` |
| 100 | $\mathbb{Q}(i)$, $p \equiv 3 \pmod 4$ ($\mathbb{Z}^2$) | `9.146183` | `9.382696` | `0.016200` | `-2.203131` |

   - On observe le biais de Chebyshev (classe décomposée systématiquement plus basse que la classe inerte) et la décroissance de l'écart en $O(\log x / \sqrt{x})$ due à l'omission des puissances premières $p^2$ — illustrant pourquoi $P(L, \delta)$ vaut pour tout $\delta < 1/2$.
   - **Pourquoi `Λ_24` (Leech) sort du périmètre :** $\zeta_{A_2}(s) = 6\zeta_{\mathbb{Q}(\sqrt{-3})}(s)$ (`D5`) et $\zeta_{E_8}(s) = 240 \cdot 2^{-s}\zeta(s)\zeta(s-3)$ (`D6`) tombent directement sous ERH de `project-zeros`. En revanche, $\zeta_{\Lambda_{24}}(s) = \frac{65520}{691}\bigl(\zeta(s)\zeta(s-11) - L(s, \Delta)\bigr)$ fait intervenir la forme cuspidale $\mathrm{GL}_2$ $\Delta$ ($\tau(2)=-24, \tau(3)=252, \tau(5)=4830, \tau(7)=-16744$, hors représentations d'Artin à image finie), et la **soustraction** brise la positivité des coefficients (lemme de Landau), d'où les zéros hors bande critique de `F1` / `F21` ($\Re s > 12$).
4. **Ombre classique de `(A5)` (Prop. 6.2) sur nos matrices de réseaux entiers (certifié par dual Sinkhorn en Arb 256 bits) :**
   Décomposition $\log|\det V| \le \log\operatorname{per}|V| \le B_{\mathrm{ent}}(V)$ avec écart de signe $\Delta_{\mathrm{sign}} = \log\operatorname{per}|V| - \log|\det V|$ et écart entropique $\Delta_{\mathrm{ent}} = B_{\mathrm{ent}}(V) - \log\operatorname{per}|V|$. **Attention : contrairement à $\log|\det V|$, $\operatorname{per}|V|$ et $B_{\mathrm{ent}}(V)$ dépendent strictement de la base choisie** (démontré par le contrôle $U \in \mathrm{SL}_2(\mathbb{Z})$).

| Matrice | $n$ | $|\det|$ | $\operatorname{per}|V|$ | $\log|\det|$ | $\log\operatorname{per}$ | $B_{\mathrm{ent}}$ | $\Delta_{\mathrm{sign}}$ | $\Delta_{\mathrm{ent}}$ | $\Delta_{\mathrm{tot}}$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $H_2$ (ex. Ulam) | 2 | 2 | 2 | `0.693147` | `0.693147` | `1.386294` | `0.000000` | `0.693147` | `0.693147` |
| $G(A_2)$ | 2 | 3 | 5 | `1.098612` | `1.609438` | `2.197225` | `0.510826` | `0.587787` | `1.098612` |
| $U \cdot G(A_2)$ *(ctrl $\mathrm{SL}_2(\mathbb{Z})$)* | 2 | 3 | 27 | `1.098612` | `3.295837` | `3.985883` | `2.197225` | `0.690046` | `2.887271` |
| $B_{\mathrm{FCC}}$ ($D_3$) | 3 | 2 | 2 | `0.693147` | `0.693147` | `2.079442` | `0.000000` | `1.386294` | `1.386294` |
| $B_{\mathrm{BCC}}$ ($2\cdot\mathrm{BCC}$) | 3 | 4 | 6 | `1.386294` | `1.791759` | `3.295837` | `0.405465` | `1.504077` | `1.909543` |
| $G(A_3)$ | 3 | 4 | 12 | `1.386294` | `2.484907` | `3.563123` | `1.098612` | `1.078217` | `2.176829` |
| $G(D_4)$ | 4 | 4 | 28 | `1.386294` | `3.332205` | `4.812118` | `1.945910` | `1.479914` | `3.425824` |
| $G(E_8)$ *(unimodulaire)* | 8 | 1 | 961 | `0.000000` | `6.867974` | `10.397536` | `6.867974` | `3.529562` | `10.397536` |
| $B(2 E_8)$ *(base simple)* | 8 | 256 | 256 | `5.545177` | `5.545177` | `6.238325` | `0.000000` | `0.693147` | `0.693147` |

*(Observation honnête : la forte différence entre $G(E_8)$ ($\Delta_{\mathrm{tot}} \approx 10{,}40$) et $B(2 E_8)$ ($\Delta_{\mathrm{tot}} = \log 2 \approx 0{,}69$) rappelle que `(A5)` ne mesure pas une optimalité intrinsèque du réseau, mais le coût d'une présentation matricielle entière via une borne d'assignation de type Hadamard/Sinkhorn ; la borne de dualité `B(β)` de `CP-108` offre en revanche un parallèle technique propre avec nos bornes minimax duales de `F25`.)*

---

## 7. Sources

- `[T]` ulam.ai, *Shtukas over $\operatorname{Spec}\mathbb{Z}$: definition, calculus and use* (15 déc. 2026, 60 pp.) : https://www.ulam.ai/archive/shtukas-over-spec-z.pdf et source TeX https://www.ulam.ai/archive/shtukas-over-spec-z.tex
- `[A]` ulam.ai, *Arithmetic shtukas over $\operatorname{Spec}\mathbb{Z}$* (daté 15 déc. 2026, mis en ligne 16 déc. 2026, 36 pp.) : https://www.ulam.ai/archive/arithmetic-shtukas.pdf
- `[S]` P. Chojecki, *Arithmetic Shtukas with Moving Legs and Arithmetic Descent* (26 sept. 2026) : https://www.ulam.ai/archive/arithmetic_shtukas.pdf
- `[T]` P. Scholze, MathOverflow `#519575` (question `#518553`, éd. 14 déc. 2026) : https://mathoverflow.net/a/519575
- `[T]` Miroir Lean `Deicyde/alpoge-dec14` (`M32461.lean`, `M69616.lean`, `project-zeros/src/P/M29208.lean`) : https://github.com/Deicyde/alpoge-dec14
- `[T]` J. Brox, `CP-108-support-audit.md`, `ulam-heights.md`, `ulam-rank-frobenius.md`, `ulam-second-audit.md`, `completion-boundary.md` (commit `d430b32a`) : https://github.com/JoseBrox/Absolute-shtukas-reverse-engineering
- `[S]` Annonce X de P. Chojecki : https://x.com/prz_chojecki/status/2132815816559087927 ; entrée broadsheet *Shtuki* (SPA JS renvoyant vers MO `#519575`) : https://shtuki.wiki/entry/absolute-shtuki
