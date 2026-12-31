# PREUVE_N1 — du sup sur le tore à σ\* pour A₁²⁴ et A₂¹² (30 déc. 2026)

**Statut.** Rédaction complète demandée par VR-32 (défaut D1). Producteur : Claude. L'argument du §4 suit celui qu'agy a
reconstruit dans `V2_agy/REPORT.md` (tâche 4) ; ce texte-ci n'a pas été relu. Aucun palier.
**Antériorité interne.** L'encadrement de σ\* par cette forme close est le théorème B de H1 (`../F9_frontier/H1/RESULT.md`,
14 déc. 2026). Ce texte ajoute trois points que H1 dit ne pas montrer ou traite autrement : l'unicité de la racine et
l'égalité σ\* = racine (§3, §4), la non-atteinte (§5), et le lemme 1 à la main pour tout p ≥ 2 et tout σ > 12.

## 1. Cadre
Pour Re s > 12, soit κ = κ(h) = 1 − 691h/2730, avec h ∈ {2, 3}, donc 0 < κ < 1. On pose
G(s) = L(Δ, s)/(ζ(s)ζ(s−11)) = Π_p g_p(p^{−s}), g_p(z) = (1−z)(1−p¹¹z)/(1−τ(p)z+p¹¹z²).
- ζ(s) et ζ(s−11) ne s'annulent pas (produits eulériens absolument convergents). L(Δ, s) non plus : par Deligne, 1−τ(p)z+p¹¹z² =
  (1−αz)(1−ᾱz) avec |α| = p^{11/2}, et le produit converge absolument pour Re s > 13/2.
- Z_N(s) = (65520/691)·(ζ(s)ζ(s−11) − κ L(Δ, s)). Donc **Z_N(s) = 0 ⟺ G(s) = 1/κ**.
- −log g_p(z) = Σ_k c_{p,k} z^k avec c_{p,k} = (1+p^{11k}−α^k−ᾱ^k)/k ≥ (p^{11k/2}−1)²/k > 0. On pose m_p(σ) = −log g_p(p^{−σ}) > 0.
  Pour |z| ≤ p^{−σ}, |log g_p(z)| ≤ m_p(σ), et Σ_p m_p(σ) = −log G(σ) < ∞ pour σ > 12.
- S(σ) = Σ_p log g_p(−p^{−σ}).

## 2. Lemme 1 (maximum global)
*Pour σ > 12, tout p et tout θ : |g_p(p^{−σ}e^{iθ})| ≤ g_p(−p^{−σ}), avec égalité seulement si θ ≡ π mod 2π.*
Soit x = p^{−σ}, y = p¹¹x < 1/2, u = p^{11/2}x < 2^{−13/2}, et c = 1 + cos θ ≥ 0.
- Numérateur. Pour 0 < a < 1, |1−ae^{iθ}|²/(1+a)² = 1 − 2ac/(1+a)². Comme log(1−w) ≤ −w, log|1−ae^{iθ}| ≤ log(1+a) − ac/(1+a)².
  Avec a = y, la perte est au moins yc/(1+y)² ; avec a = x, elle est ≥ 0.
- Dénominateur. −log|1−τ(p)z+p¹¹z²| = Σ_k (2/k) cos(kφ) u^k cos(kθ), où α = p^{11/2}e^{iφ}. Comme |sin kβ| ≤ k|sin β|,
  |cos kθ − (−1)^k| ≤ k²c. Le gain est donc au plus c Σ_k 2k u^k = 2uc/(1−u)².
- Comparaison. y/u = p^{11/2} ≥ 2^{11/2} > 45,2 ; (1+y)² < 9/4 ; (1−u)² > 0,978. Donc perte/gain > 45,2·0,978/(2·2,25) > 9,8 > 1.
  Si c > 0, l'inégalité est stricte. ∎

## 3. Lemme 2 (monotonie) et racine unique
*S est strictement décroissante sur ]12, ∞[, et chaque facteur g_p(−p^{−σ}) est > 1.*
Soit f_p(x) = log g_p(−x), 0 < x < p^{−12}. Alors f_p'(x) > (2/3)p¹¹ − (2p^{11/2}+1)/0,978, qui vaut plus de 1271 en p = 2 et croît
avec p. Donc f_p est strictement croissante ; comme f_p(0) = 0, f_p(x) > 0. La série des dérivées en σ converge uniformément sur
[σ₀, ∞[ pour σ₀ > 12, donc S'(σ) < 0. ∎

Quand σ → 12⁺, S(σ) → +∞ : dans la forme close (lemme 3), ζ(σ−11)/ζ(2σ−22) → +∞ et les autres facteurs ont une limite finie non
nulle. Quand σ → ∞, S(σ) → 0. **Pour 0 < κ < 1, l'équation S(σ) = log(1/κ) a donc une racine unique σ_h > 12.**

*Conséquence : témoin impossible (VR-32 D2).* Pour κ = 1 (Leech), l'équation serait S(σ) = 0, sans solution puisque S > 0. Le témoin positif du
pré-enregistrement ne pouvait pas réussir.

**Lemme 3 (forme close).** e^{S(σ)} = ζ(σ)ζ(σ−11)L_λ(σ)/(ζ(2σ)ζ(2σ−22)), où L_λ(σ) = Σ λ(n)τ(n)n^{−σ}. En effet Π(1+p^{−σ}) = ζ(σ)/ζ(2σ),
et λ est complètement multiplicative avec λ(p) = −1, donc Σ_k τ(p^k)(−p^{−σ})^k = (1+τ(p)p^{−σ}+p^{11−2σ})^{−1}. ∎

## 4. Théorème N1 : σ\*(N) = σ_h
**(a) Pas de zéro pour Re s ≥ σ > σ_h.** Par les lemmes 1 et 2, |G(σ+it)| ≤ e^{S(σ)} < e^{S(σ_h)} = 1/κ, donc G(σ+it) ≠ 1/κ. L'argument
porte sur le module : **aucune condition de branche** (Σ m_p < 2π) n'est utilisée.

**(b) Des zéros aussi près que l'on veut de σ_h.** Pour ω = (ω_p) sur le tore, soit G(s; ω) = Π_p g_p(ω_p p^{−s}), et H(s) = G(s; −1, −1, …) − 1/κ.
1. *Convergence uniforme.* Sur Re s ≥ 12+δ, |log g_p(ω_p p^{−s})| ≤ m_p(12+δ), majorant sommable et indépendant de ω. Donc G(s; ω) est
   holomorphe en s, et ses produits partiels G_P convergent uniformément en (s, ω) sur tout compact.
2. *Zéro isolé.* Pour σ réel, H(σ) = e^{S(σ)} − 1/κ. Donc H(σ_h) = 0 et H'(σ_h) = S'(σ_h)/κ < 0 : le zéro est simple, H n'est pas constante.
3. Soit ε > 0 avec ε < σ_h − 12, tel que le disque fermé D de centre σ_h et de rayon ε ne contienne pas d'autre zéro de H. Soit
   m = min |H| sur ∂D, m > 0. On choisit P tel que |G − G_P| < m/4 sur D × tore. G_P est uniformément continue : il existe η > 0 tel que
   |ω_p + 1| < η pour tout p ≤ P entraîne |G_P(s; ω) − G_P(s; −1, …)| < m/4 sur D.
4. *Kronecker.* Les log p (p ≤ P) sont linéairement indépendants sur ℚ. Il existe donc des t arbitrairement grands avec
   |p^{−it} + 1| < η pour tout p ≤ P.
5. *Rouché.* Comme G(s+it) = G(s; (p^{−it})), on a |(G(s+it) − 1/κ) − H(s)| < 3m/4 < |H(s)| sur ∂D. Donc G(· + it) − 1/κ a exactement un zéro
   s_t dans D, et ρ = s_t + it est un zéro de Z_N avec Re ρ > σ_h − ε.

De (a) et (b), sup Re ρ = σ_h. ∎ Pour A₂¹², σ_3 > 12 : (b) montre que Z_N a une infinité de zéros dans Re s > 12, sans en localiser un seul.

## 5. N3 : σ\* n'est pas atteint
Si Z_N(σ_h + it) = 0, alors |G(σ_h+it)| = 1/κ = Π_p g_p(−p^{−σ_h}). Le lemme 1 impose l'égalité pour chaque p, donc 2^{−it} = 3^{−it} = −1 :
t log 2 = (2m+1)π et t log 3 = (2n+1)π, d'où 3^{|2m+1|} = 2^{|2n+1|}, impossible. ∎

## Ce qui est importé
Deligne ; théorème de Kronecker (forme continue) ; théorème de Rouché ; θ_N = E₁₂ + (24h − 65520/691)Δ (Hecke). Non formalisé en Lean.
Les valeurs numériques de σ_h viennent de `certify.py` (Arb), de H1 et de VR-32 (PARI/GP).
