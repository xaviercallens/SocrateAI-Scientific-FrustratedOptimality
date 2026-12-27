# ADDENDUM 2 à PREREG N3 — 26 décembre 2026, après le contrôle K1, avant tout balayage

Rédigé avec l'assistance d'une IA (Claude Code). Le PREREG n'est pas modifié.

**K1 a ÉCHOUÉ tel qu'écrit : 11 points sur 12** (`out/k1.txt`, conservé). Le point en défaut est
s = 11,5 + 14,134725 i, choisi par moi sur un zéro de ζ(s − 11) : |G| y vaut 1,1·10⁻⁷, l'écart absolu entre Rust et Arb
est 2,2·10⁻¹⁴, donc l'écart **relatif** est 2·10⁻⁷ > 10⁻⁹. Erreur de conception du contrôle (un critère relatif en un
point où la fonction s'annule), pas un défaut constaté de l'évaluateur ; mais le critère figé n'est pas tenu et le
verdict « K1 échoué » reste.

Contrôle de remplacement, **défini après avoir vu les nombres** (donc plus faible qu'un contrôle figé) :
K1′ : |G_Rust − G_Arb| < 10⁻¹¹ (1 + |G|) aux mêmes 12 points. Le plus grand écart absolu observé est 8,4·10⁻¹² (à
s = 11 + 999 i, |G| = 10,7). La recherche de zéros a besoin d'une précision absolue, c'est ce que K1′ mesure.
Je poursuis le balayage sur cette base ; chaque zéro retenu est de toute façon certifié en Arb, sans passer par Rust.
