\\ PISTE2 : tous les 2-voisins de Kneser d'un réseau pair unimodulaire de dimension 16 (PARI/GP).
\\ Identification : indice du réseau des racines (1 : E8+E8 ; 2 : D16+). Arithmétique entière exacte.
gram(gens) = { my(B = mathnf(gens)); (B~*B)/4 };          \\ gens : colonnes en coordonnées doublées
G8() = { my(g = matrix(8,9)); for(i=1,7, g[i,i]=2; g[i+1,i]=-2); g[7,8]=2; g[8,8]=2; for(i=1,8, g[i,9]=1); gram(g) };
G16() = { my(g = matrix(16,17)); for(i=1,15, g[i,i]=2; g[i+1,i]=-2); g[15,16]=2; g[16,16]=2; for(i=1,16, g[i,17]=1); gram(g) };
ident(G) = { my(T = qflllgram(G), G2 = T~*G*T, m = qfminim(G2, 2)); if(m[1] != 480, return(-m[1])); abs(matdet(mathnf(m[3]))) };
\\ type d'une classe de E8+E8 : 1 = (0,s) ou (s,0) ; 2 = (s,s') ; 3 = (r,r')
typ(c, G) = { my(a = vectorv(16,i, if(i<=8, c[i], 0)), b = c - a, qa = (a~*G*a) % 4, qb = (b~*G*b) % 4);
  if(a == 0 || b == 0, 1, if(qa == 0 && qb == 0, 2, if(qa == 2 && qb == 2, 3, 0))) };
kn(G, kmax, split) = {
  my(n = 16, res = matrix(4,3), c, q, w, j, M, H, GN, d, t);       \\ res[type, 1..3] = indice 1, indice 2, anomalie
  for(k = 1, kmax,
    c = vectorv(n, i, bittest(k, i-1)); q = c~*G*c;
    if(q % 4, next);
    t = if(split, typ(c, G), 4); if(t == 0, t = 4);
    if(q % 8, w = (G*c) % 2; j = 0; for(i=1,n, if(w[i], j = i; break)); c[j] += 2; q = c~*G*c; if(q % 8, error("ajustement")));
    w = (G*c) % 2; j = 0; for(i=1,n, if(w[i], j = i; break));
    M = matrix(n, n+1);
    for(i=1,n, if(i == j, M[j,i] = 4, M[i,i] = 2; if(w[i], M[j,i] = 2)); M[i,n+1] = c[i]);
    H = mathnf(M); GN = (H~*G*H)/4;
    if(matsize(H)[2] != n || denominator(GN) != 1 || matdet(GN) != 1 || vecmax(vector(n,i, GN[i,i] % 2)) != 0, res[t,3]++; next);
    d = ident(GN);
    if(d == 1, res[t,1]++, if(d == 2, res[t,2]++, res[t,3]++)));
  res };
