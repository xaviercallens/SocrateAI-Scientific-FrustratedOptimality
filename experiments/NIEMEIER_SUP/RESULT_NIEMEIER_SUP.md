# RESULT — Bord des zéros de A₁²⁴ et A₂¹² (30 déc. 2026)

- Pré-enregistrement : `PREREG_NIEMEIER_SUP.md`, gel **producteur** sha256 4ba080ef… (le tag de Xav reste à poser). Tour non aveugle (voir le PREREG).
- Producteur : Claude (Fable 5.2). Aucun palier. **V2 agy (VR-32) : accept_with_notes** (`V2_agy/REPORT.md`) ; littérature (VR-33) faite
  (`LIT_agy/REPORT.md`). Les deux n'étaient pas aveugles. Défauts D1–D6 traités au dernier paragraphe ; ces corrections n'ont pas été relues.

> **Correction du 30 déc. 2026 : les deux valeurs ne sont pas nouvelles.** Le théorème B de H1 (`../F9_frontier/H1/RESULT.md`, 14 déc. 2026, repris dans
> l'article, section F9, item H1) donnait déjà la même forme close et des encadrements certifiés plus fins : largeurs 2·10⁻³⁰ (h = 2) et 2·10⁻²⁹
> (h = 3), plus des encadrements pour les 16 valeurs h ≥ 4. Ni le producteur, ni VR-32, ni VR-33 ne l'ont signalé. Pour ces deux nombres, le lot est
> donc un **recalcul**, et VR-32 leur apporte un contrôle par une autre famille de modèles. **Ce que le lot ajoute à H1** : l'unicité de la racine
> et l'égalité σ\* = racine, la non-atteinte (N3), un lemme 1 à la main valable pour tout p et tout σ > 12, et le zéro certifié de P4. Voir LL-57.
- Scripts : `estimate.py` (flottant, avant gel), `certify.py` (Arb, 256 bits), `search_zero.py` (recherche flottante puis Newton d'intervalles en Arb).

## Verdicts

| Prédiction | Verdict | Détail |
|---|---|---|
| **P1** σ\*(A₁²⁴) ∈ [12,567 ; 12,571] | tenue | racine de E(σ) = 1365/674 encadrée par Arb : **12,56907475897405163909206314…**, largeur 3·10⁻²⁹ |
| **P2** σ\*(A₂¹²) ∈ [12,17 ; 12,22] | tenue | racine de E(σ) = 910/219 : **12,19412678602763187294651883…**, largeur 2·10⁻²⁸ |
| **P3** zéros certifiés à gauche du bord | tenue | 12,3662 et 12,1004 < 12,5691 |
| **P4** un zéro certifié de A₁²⁴ au-delà de 12,45 | tenue | zéro unique dans le carré de demi-côté 10⁻⁹ centré en **12,494303941 + 231 499,050817799 i** (Newton d'intervalles) ; trois autres candidats flottants entre 12,470 et 12,474 |
| **P5** un zéro certifié de A₂¹² dans Re s > 12 | **non concluant** | fenêtre t ≤ 10⁶ : les quatre zéros trouvés ont des parties réelles entre 11,925 et 11,967, juste à gauche de 12. Ce n'est pas une preuve d'absence |
| **P6** littérature | faite (VR-33) | formule de Z_N : connue ; méthode générale : connue (Bombieri–Mueller, Bombieri–Ghosh) ; équation et valeurs : non trouvées **hors de ce dépôt**, mais déjà dans H1. L'existence de zéros dans Re s > 12 relève de Bohr ; Righetti 1412.6331 et Booker–Thorne, cités au PREREG, ne la donnent pas littéralement |

Contrôle du code : −log G(12,8) = 0,63579582724746916…, identique à F8-A3. Σ m_p vaut 0,8686 et 1,7529 aux deux bords, sous 2π ; cette condition de branche n'est en fait pas nécessaire (`PREUVE_N1.md`, §4a).

**Ce que ces nombres sont.** Ce sont des encadrements certifiés de la racine d'une équation. Ils ne valent σ\* que si l'énoncé N1 est vrai ; sa preuve complète est dans `PREUVE_N1.md`.

## Recoupement avec F21 et N3 (fait après coup, voir LOG.md et LL-55)

- **F21, partie B**, donne des demi-plans sans zéro : U(2) = 12,582 et U(3) = 12,199. Les racines trouvées ici, 12,5691 et 12,1941, sont en dessous : compatible. Le producteur n'avait pas lu ces deux nombres avant le calcul ; c'est le seul contrôle aveugle du lot.
- F21 notait que l'estimation « Drive » de σ\* pour h = 3 (12,270, palier X) dépassait U(3). La valeur d'ici (12,1941) lève cette incohérence, si N1 est vrai. Pour h = 2, l'estimation Drive était 12,539 ; ici 12,5691.
- **F21, partie A, et N3** : zéro certifié le plus à droite de A₁²⁴ à 12,4360 (t ≈ 1083). Le zéro de P4 (12,4943, t ≈ 231 499) est plus à droite, et reste sous le bord.
- **N3** : pour h = 3, le zéro le plus à droite jusqu'à t = 1000 est à 11,883. Ici, jusqu'à t = 10⁶ : 11,967. Les zéros montent avec la hauteur, sans passer 12 dans la fenêtre.
- Ce lot ne traite que h = 2 et h = 3 (cible positive). Pour h ≥ 4, rien de nouveau par rapport à F21 et N2.

## Preuves à la main ajoutées pendant ce tour

Version complète : `PREUVE_N1.md`. Les esquisses ci-dessous sont celles qu'agy a relues ; il a confirmé les trois lemmes.

**Lemme 1 (maximum global).** Pour σ > 12, tout premier p et tout θ : Re ℓ_p(p^{−σ}e^{iθ}) ≤ ℓ_p(−p^{−σ}), avec égalité seulement en θ = π.
*Esquisse.* Avec x = p^{−σ}, y = p^{11}x, u = p^{5,5}x : le facteur |1 − p^{11}z| perd au moins y(1+cos θ)/(1+y)² (en logarithme) quand on quitte θ = π. Le dénominateur gagne au plus (1+cos θ)·2u/(1−u)², grâce à |cos kθ − (−1)^k| ≤ k²(1+cos θ) et à Deligne. Or y/u = p^{5,5} ≥ 45 et (1+y)² ≤ 2,25, donc la perte l'emporte.

**Lemme 2 (monotonie).** S est strictement décroissante sur σ > 12 : la dérivée en x de log g_p(−x) est minorée par 2p¹¹/3 − (2p^{5,5}+1)/0,978 > 0.

**Lemme 3 (forme close).** Π_p (1 + τ(p)x + p¹¹x²)⁻¹ = Σ λ(n)τ(n)n^{−s}, avec λ la fonction de Liouville ; la queue est bornée comme dans A3.

Le passage de ces lemmes à σ\*, réduit ici à une phrase dans la première version (défaut D1), est rédigé dans `PREUVE_N1.md`, §4 et §5.

## Lecture

- L'ordre N4 est confirmé par les encadrements : 12,194 < 12,569 < 12,926.
- Le témoin P4 est parlant : en alignant les phases de 2, 3, 5, 7… sur −1, on trouve bien un zéro plus près du bord (12,494) que les deux zéros connus (12,366).
- Pour A₂¹², le bord est à 12,194, mais s'en approcher demande d'aligner beaucoup de premiers. Jusqu'à t = 10⁶, on reste à 0,03 à gauche de 12. Il faut chercher plus haut (10⁸ et au-delà), en Rust, ou par réduction de réseau (LLL) avec évaluation en Arb.

## Essai non abouti, consigné

Un préfiltre en C (`prefiltre/pre.c`) a classé les hauteurs t = (2a+1)π/log 2 jusqu'à 10⁹ selon l'alignement des premiers 3 à 23. Il a tourné (28 s) mais ses candidats n'ont pas été exploités : la certification en Arb à ces hauteurs demande une autre évaluation de ζ(s − 11) que celle de `search_zero.py`. P5 reste « non concluant ».

## Traitement des défauts de VR-32

| Défaut | Traitement |
|---|---|
| **D1** (moyen) : passage du tore à σ\* esquissé | `PREUVE_N1.md` : convergence uniforme en ω, zéro simple de H, non-annulation de ζ·ζ et de L(Δ), pas de condition de branche |
| **D2** (moyen) : témoins | Le témoin positif du PREREG (κ = 1) était **impossible** : S > 0 partout. Le producteur l'avait remplacé par −log G(12,8) sans le dire. `temoins.py` fait maintenant trois contrôles nommés : κ = 1 n'a pas de racine ; le code commun redonne σ\*(Leech) = 12,92634170047337144332771… (F8-A3) par la bonne équation (z₂ = −1, les autres +1) ; h = 2 avec la cible de h = 3 fait échouer P3 (racine 12,1941 < 12,3662) et P4 (F exclut 0 au zéro certifié). Sortie : `TEMOINS.json`. Une copie volontairement faussée fait bien échouer les trois contrôles visés |
| **D3** (mineur) : procédure | Tag `prereg/NIEMEIER_SUP` toujours à poser par Xav sur `7ed1f6b`. Relecture VR-32 non aveugle, dit en tête |
| **D4** (mineur) : commentaire de `certify.py` | **Point contesté.** Avec la définition de F8-A3, m_p = −log g_p(p^{−σ}), l'égalité Σ m_p = −log G(σ) est exacte et tous les coefficients sont positifs, quel que soit le signe de τ(p). La définition manquait dans le script : elle y est. Les bornes d'agy (0,7935 et 2,1004) portent sur une autre quantité, l'argument |
| **D5** (mineur) : scripts | (a) `ZERO_h2.json` : nombres simples. (b) Constante 1000 remplacée par 37 ; la recherche a été faite en Python, pas en Rust comme le prévoyait le PREREG. (c) `pre.c` : C standard, et 13 premiers (3 à 43) par défaut ; `np = 8` redonne la sortie de l'ancienne version à l'octet près (t ≤ 10⁶). L'essai consigné, à 8 premiers, ne pouvait pas suffire pour h = 3 |
| **D6** (info) : P5, P6 | P6 mise à jour. P5 reste « non concluant » pour la localisation d'un zéro ; l'existence, elle, suit de N1 et de H1 |

Après correction, `certify.py 90` et `search_zero.py 2 12.5 1e6` ont été rejoués : mêmes encadrements, chiffre pour chiffre.

## Dépôt voisin (Ramanujan)

Le paquet Lean `dualscale/lean-niemeier` de
[SocrateAI-Scientific-Agora-RamanujanNeuroSymbolic](https://github.com/xaviercallens/SocrateAI-Scientific-Agora-RamanujanNeuroSymbolic/tree/main/dualscale/lean-niemeier)
traite les mêmes séries, et importe déjà en Lean le certificat de Leech de ce dépôt-ci.
- Là-bas, en Lean : Z_N = Z_Leech + 24h·L(Δ, s) (`Niemeier/Zeros.lean`) et deux zéros de A₁²⁴ dans Re s > 12, à 12,3662 et 12,1004 (`Niemeier/ComplexZero.lean`).
- Ici, à la main et en Arb : la valeur de σ\* (H1 pour les 24 réseaux, ce lot pour h = 2 et 3) et le zéro 12,4943. Rien de cela n'est en Lean.
- Avant d'ouvrir un lot sur ces séries, lire les deux : H1 ici, `README.md` de `lean-niemeier` là-bas.

## Suite

1. Relecture par agy des corrections : `PREUVE_N1.md`, `temoins.py`, et la réponse au défaut D4.
2. Avant toute publication, lire en entier la thèse de C. Schmeller (Würzburg, 2021), que VR-33 n'a vue qu'en extraits : elle traite la fonction zêta du réseau de Leech.
3. P5 : agy signale trois candidats flottants de A₂¹² à droite de 12 (dès t ≈ 4,08·10⁷, partie réelle ≈ 12,0049), non certifiés (palier X).
4. Extension du certificat Lean (`ComplexZero.lean`) au zéro 12,494.
