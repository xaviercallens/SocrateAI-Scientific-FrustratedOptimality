# PREREG — Le bord des zéros des réseaux de Niemeier A₁²⁴ et A₂¹² (brouillon, 30 déc. 2026)

**Statut.** Brouillon rédigé par Claude (Fable 5.2). À figer par Xav (sha256, tag). Palier de départ : C pour les énoncés, X pour les nombres ci-dessous. Voie ascendante (budget de 30 %) ; à ne lancer qu'après KEPA et la revue V2 du hub, sauf décision contraire de Xav.

**Ce tour n'est pas aveugle.** J'ai lu les deux zéros certifiés de A₁²⁴ (parties réelles 12,3662 et 12,1004, dépôt Ramanujan, `Niemeier/ComplexZero.lean`) avant d'écrire.

## Cadre

Pour un réseau de Niemeier N de nombre de Coxeter h et Re s > 12 :
Z_N(s) = Z_Leech(s) + 24h·L(Δ, s) (en Lean dans le dépôt Ramanujan). Avec les notations de F8-A3,

  Z_N(s) = 0 ⟺ G(s) = 1/κ(h), κ(h) = 1 − 691h/2730.

Leech est le cas κ = 1. Le seuil 2730/691 ≈ 3,95 est le point où κ change de signe : κ > 0 pour h ∈ {0, 2, 3}, κ < 0 pour h ≥ 4.

## Énoncés proposés (h = 2 et h = 3, κ > 0)

Sur le tore de Bohr, G_σ(z) = exp Λ_σ(z). On pose S(σ) = Λ_σ(−1, −1, −1, …) = Σ_p log g_p(−p^{−σ}), réel, décroissant.

**N1 (formule du bord).** σ\*(N) est l'unique racine de S(σ) = log(1/κ(h)), soit log(1365/674) pour A₁²⁴ et log(910/219) pour A₂¹².
- Majoration : pour tout z, Re Λ_σ(z) ≤ S(σ), avec égalité seulement en z = (−1, −1, …). Il faut pour cela que chaque Re ℓ_p(p^{−σ}e^{iθ}) soit maximal en θ = π seulement ; pour p = 2, la condition locale est 2^{−σ} < c₁/(4c₂) = 2^{−11,98}, vraie pour σ > 12. Le maximum global est à prouver.
- Branche : il faut Σ_p m_p(σ\*) < 2π, pour que G = 1/κ impose Λ = log(1/κ) exactement.
- Minoration : Kronecker puis Hurwitz, comme pour Leech.

**N2 (forme close).** e^{S(σ)} = ζ(σ)ζ(σ−11)·L_λ(σ) / (ζ(2σ)ζ(2σ−22)), où L_λ(σ) = Π_p (1 + τ(p)p^{−σ} + p^{11−2σ})^{−1} est la série de Δ tordue par la fonction de Liouville.

**N3 (non-atteinte).** σ\*(N) n'est atteint par aucun zéro : l'unique solution sur le tore est z = (−1, −1, …), et aucun t réel ne donne 2^{−it} = 3^{−it} = −1 (il faudrait log 3/log 2 rationnel).

**N4 (ordre).** σ\*(A₂¹²) < σ\*(A₁²⁴) < σ\*(Leech) = 12,9263….

Remarque : pour ces deux réseaux, le bord est plus simple que pour Leech. Il n'y a pas de frustration : tous les premiers « tirent du même côté » (z_p = −1). Pour Leech, la cible G = 1 oblige le premier 2 à s'opposer à tous les autres.

## Estimation flottante avant gel (étage X, `estimate.py`)

Produit sur les premiers p < 4000 et queue estimée par une intégrale. Contrôle : m₂ + M à σ = 12,8 donne 0,635797 (F8-A3 : 0,6357958).

| Réseau | h | cible | σ\* estimé | queue | Σ m_p(σ\*) |
|---|---|---|---|---|---|
| A₁²⁴ | 2 | 0,705680 | 12,5691 | 0,0016 | 0,87 < 2π |
| A₂¹² | 3 | 1,424373 | 12,194 | 0,085 (grossière) | 1,75 < 2π |

## Prédictions figées

- **P1.** Certification Arb : σ\*(A₁²⁴) ∈ [12,567 ; 12,571]. Hors de cet intervalle : réfuté.
- **P2.** σ\*(A₂¹²) ∈ [12,17 ; 12,22].
- **P3.** Les deux zéros certifiés de A₁²⁴ sont à gauche du bord : 12,3662 < σ\*. Tout zéro certifié de partie réelle > σ\* réfute N1.
- **P4 (témoin positif).** En cherchant des t où 2^{−it}, 3^{−it}, 5^{−it}, 7^{−it} sont simultanément proches de −1, on certifie au moins un zéro de A₁²⁴ de partie réelle > 12,45. Fenêtre : t ≤ 10⁶. Si aucun n'est trouvé : « non concluant », pas « négatif ».
- **P5 (A₂¹²).** Au moins un zéro certifié de A₂¹² dans Re s > 12, ce qui fermerait le « non prouvé » du README Ramanujan. Même fenêtre, même règle.
- **P6 (littérature).** L'existence de zéros dans Re s > 12 pour les 23 réseaux est un cas d'un théorème connu (Righetti, arXiv:1412.6331, ou Booker–Thorne). Si oui, on cite. La formule N1–N2 n'a pas été cherchée dans la littérature : à faire avant toute revendication.

## Témoins et outils

- Témoin positif : la méthode redonne σ\*(Leech) à 10⁻⁶ quand on remet κ = 1 dans le code commun.
- Témoin négatif : avec la mauvaise cible (h = 2 traité avec κ de h = 3), P3 ou P4 doit échouer.
- Arb à 256 bits ; boucles de recherche de t en Rust ; certificat de zéro : celui de `LeechZeroGen.lean`, déjà étendu à h quelconque dans `ComplexZero.lean`.

## Hors champ

Les 21 réseaux avec h ≥ 4 : la cible est négative, donc Λ = log|1/κ| + iπ(2k+1). Le maximum n'est plus en un point symétrique ; le problème redevient frustré, comme pour Leech. Attendu seulement, sans prédiction chiffrée : σ\* très proche de 12, et minimal pour A₃⁸ (cible −80,3).

## Rôles

Claude spécifie ; Claude Code implémente dans FrustratedOptimality (`experiments/NIEMEIER_SUP/`) ; agy vérifie ; Xav décide des paliers. Aucun lien avec la shtuka, K3 ou la cosmologie.
