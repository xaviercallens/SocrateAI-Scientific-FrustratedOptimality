\\ Article 2, step 3: 2-neighbours of even unimodular lattices of rank 24 (PARI/GP). Exact integer arithmetic.
\\ Written with AI assistance (Claude Code). Generalises dim16/kneser16.gp to any rank and a full root-system name.
gram(gens) = { my(B = mathnf(gens)); (B~*B)/4 };          \\ gens: columns in doubled coordinates
G8() = { my(g = matrix(8,9)); for(i=1,7, g[i,i]=2; g[i+1,i]=-2); g[7,8]=2; g[8,8]=2; for(i=1,8, g[i,9]=1); gram(g) };

\\ Is G the Gram matrix of an even unimodular lattice?
evenuni(G) = { my(n = #G); denominator(G) == 1 && matdet(G) == 1 && vecmax(vector(n,i, G[i,i] % 2)) == 0 };

\\ 2-neighbour of the lattice with Gram G attached to the class c (0/1 column, c~*G*c = 0 mod 4, c != 0).
\\ Returns the Gram matrix of the neighbour (LLL-reduced), or 0 if a check fails.
nb(G, c) = {
  my(n = #G, q = c~*G*c, w, j, M, H, GN, T);
  if(q % 4, error("class not singular"));
  if(q % 8, w = (G*c) % 2; j = 0; for(i=1,n, if(w[i], j = i; break)); if(!j, error("zero class")); c[j] += 2; q = c~*G*c; if(q % 8, error("adjust")));
  w = (G*c) % 2; j = 0; for(i=1,n, if(w[i], j = i; break)); if(!j, error("zero class"));
  M = matrix(n, n+1);
  for(i=1,n, if(i == j, M[j,i] = 4, M[i,i] = 2; if(w[i], M[j,i] = 2)); M[i,n+1] = c[i]);
  H = mathnf(M); if(matsize(H)[2] != n, return(0));
  GN = (H~*G*H)/4; if(!evenuni(GN), return(0));
  T = qflllgram(GN); T~*GN*T };

\\ Root system of an even lattice: name such as "A11 D7 E6" (components sorted), "none" for no roots.
\\ A component is recognised by (rank, number of roots): A_n: n(n+1); D_n (n >= 4): 2n(n-1); E6: 72; E7: 126; E8: 240.
rootsys(G) = {
  my(m = qfminim(G, 2), R = m[3], k = matsize(R)[2], P, lab, ch, comps, names = List(), r, cnt, nm);
  if(k == 0, return("none"));
  P = R~*G*R; lab = vector(k, i, i);
  ch = 1; while(ch, ch = 0; for(i=1,k, for(j=i+1,k, if(P[i,j] != 0 && lab[i] != lab[j], my(a = min(lab[i],lab[j])); lab[i] = a; lab[j] = a; ch = 1))));
  comps = Set(lab);
  for(t=1,#comps, my(idx = select(i -> lab[i] == comps[t], [1..k]));
    r = matrank(vecextract(R, idx)); cnt = 2*#idx;
    nm = if(cnt == r*(r+1), Str("A", r), if(r >= 4 && cnt == 2*r*(r-1), Str("D", r), if(r == 6 && cnt == 72, "E6", if(r == 7 && cnt == 126, "E7", if(r == 8 && cnt == 240, "E8", Str("?", r, "_", cnt))))));
    listput(names, nm));
  names = vecsort(Vec(names)); my(s = names[1]); for(i=2,#names, s = Str(s, " ", names[i])); s };
nroots(G) = qfminim(G, 2)[1];
