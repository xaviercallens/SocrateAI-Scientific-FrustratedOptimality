# F6x — estimation de sup Re ρ par le tore de Kronecker (exploratoire, Tier C)

Préenregistré (tag `prereg/F6x`). Idée : par Bohr/Kronecker, l'adhérence de {Z(σ+it)} est l'image de
H(σ,θ) = Σ a(n) n^{-σ} e^{iΣ_p v_p(n)θ_p}. Un zéro à Re s = σ existe « en pratique » si H s'annule sur le tore.
Test : 400 termes, 78 premiers, 200 départs aléatoires par σ (moindres carrés, graine 20261214), comparé au reste exact
R_N(σ) = Z(σ) − Σ_{n≤400} a(n)n^{-σ}.

| σ | min trouvé | reste R_N | min ≤ R_N ? |
|---|---|---|---|
| 12,696 (contrôle) | 9,4e-15 | 2,10 | oui |
| 12,7 | 8,0e-15 | 2,04 | oui |
| 12,8 | 3,6e-15 | 0,98 | oui |
| 12,9 | 8,0e-16 | 0,48 | oui |
| 13,0 | 1,71 | 0,237 | **non** |
| 13,1 | 3,24 | 0,118 | non |
| 13,2 | 4,33 | 0,060 | non |
| 13,3 | 5,14 | 0,030 | non |
| 13,4 | 5,70 | 0,015 | non |

**Lecture prudente.** Le contrôle (σ = 12,696, abscisse d'un zéro certifié) passe. La transition tombe entre 12,9 et 13,0 :
estimation heuristique σ_K ∈ ]12,9 ; 13,0[. Ce n'est PAS un résultat : (i) un minimiseur local qui échoue ne prouve pas que
le minimum global est > R_N ; (ii) le reste R_N est borné par le terme exact, mais l'annulation à 1e-15 sur les 400 premiers
termes dit seulement que le tore est assez grand pour les annuler ; (iii) aucune certification par boules. Les bornes
certifiées restent : sup Re ρ ∈ ]12,6864 ; 13,412[ (12,696 est le centre du carré certifié, pas la borne). Aucune promotion de tier.
Durée : 55 min (un cœur). Sortie : `kronecker_torus_output.txt/.json`.
