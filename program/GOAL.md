# GOAL — zéros de la zêta d'Epstein de Leech (projet Kal-Vénus)

**But.** Établir, au plus haut niveau de preuve disponible, où se trouvent les zéros de ζ_Λ dans Re s > 12,
et publier le résultat honnêtement (Zenodo, puis préprint), sans surdéclarer.

**Mesure de progrès** : nombre d'échelons clos (Tier B avec certificat archivé, ou Tier A sans `sorry`),
chacun relu par un second agent ou par le propriétaire (règles 2 et 3 de `AGENTS.md`).

## Échelons (état au 14 déc. 2026)

| id | Échelon | Critère de clôture | État |
|---|---|---|---|
| F1 | 3 zéros certifiés (Re s > 12) | certificat Arb reproduit | fait, relecture en attente |
| F1-bis | zéros pour 0 < Im s ≤ 200 | un certificat Arb par zéro | fait (14 zéros), relecture en attente |
| F2 | pas de zéro pour Re s ≥ σ₀ | certificat Arb | fait : σ₀ = 13,412 (`certify_dominance.py`) |
| F3 | comparer à Strömbergsson–Södergren (σ_L générique) | calcul écrit, source lue | fait (Tier C) : Leech au 6e–12e percentile de la loi limite |
| F4 | revue de littérature complète (zbMATH, MathSciNet) | verdict humain | revue faite (`literature/F4_revue.md`, vérifiée : `literature/F4_VERIFY.md`, accept_with_notes ; MathSciNet non accessible) ; verdict recommandé « partiellement connu » : existence démontrée par Nakamura–Pańkowski 2016 (cor. 1.6), 3,2·10⁶ zéros non certifiés calculés par Proskurin 2012 ; restent à nous les certificats (zéros explicites, σ₀ = 13,412, encadrement de sup Re ρ). Textes publics corrigés le 16 déc. 2026 ; **verdict final : porte humaine** |
| F5 | étendre à Im s ≤ 1000 (scan Rust, certificat Arb) | un certificat par zéro | fait : 51 zéros certifiés (`certify_1000.py`), relecture en attente |
| F6 | resserrer l'intervalle de sup Re ρ : ]12,6864 ; 13,412[ (borne basse = bord gauche du carré certifié le plus à droite, centre 12,6964 ; borne haute certifiée) | seulement avec un argument couvrant toute la bande | intervalle dépassé par l'encadrement certifié A3 (F8) : sup Re ρ ∈ [12,926341700473371443327716103128143 ; …128569], largeur 4·10⁻³¹ (article v3.6 ; notes du vérificateur dans `experiments/F8_decisive/RESULTS.md`) ; méthode de Bombieri–Ghosh 2011 (th. 7), compatible avec le max. observé 12,85 de Proskurin ; clôture à décider par le propriétaire |
| L1 | S1 : r_{A2}(n) = 6 Σ χ₋₃(d) | `lake build` vert, `#print axioms` | ouvert ; estimation 14 déc. : plusieurs semaines (Mathlib 85e3a25e n'a ni la formule de Jacobi pour r₂, ni le comptage d'idéaux par norme ; il a `three_pid` et `NumberField.dedekindZeta`) |
| L2 | S2 : série de l'énergie de A2 | idem, dépend de L1 | ouvert |
| L3 | zéros de Leech vérifiés par Lean | arithmétique d'intervalles vérifiée | **fait** (17 déc. 2026) : F1.0–F1.2 de `LeechZeros.lean`, 51 zéros (M3′), une infinité (M4) ; tier A par décision de Xav (`LL.md`, LL-14) |
| Z1 | brouillon Zenodo | F1, F2, F4 relus ; décision humaine | **bloqué : porte humaine** |
| A2-Sp | application GKP 3 modes ($d=6$) : $\Phi_6^{\mathrm{amb,Sp}} \ge \Phi_6 \ge t_6 > 0$ (Arb) + exploration `frustopt` sur $\mathbb{H}_3$ | design validé, `prereg/A2-Sp` tagué, puis certificat Arb + vérification indépendante | **design prêt** (`experiments/F8_decisive/DESIGN_AXE_A2_BOSONIC_GKP.md`), **bloqué : après A2 + porte humaine** |

## Portes humaines (jamais franchies par un agent seul)

1. Promotion de tier (C vers B, B vers A).
2. Changement du sens d'un énoncé Lean (ex. LL-6, `hχ`).
3. Création d'une release GitHub, d'un DOI Zenodo, d'un dépôt arXiv.
4. Suppression de fichiers ou de caches.
5. Choix du nom d'auteur, de la licence, de la revue.

## Critères d'arrêt

- 5 itérations sans échelon clos : geler la branche et en discuter.
- Un écart entre deux implémentations (Python, Rust, Arb) : arrêt immédiat, entrée dans `LL.md`.
