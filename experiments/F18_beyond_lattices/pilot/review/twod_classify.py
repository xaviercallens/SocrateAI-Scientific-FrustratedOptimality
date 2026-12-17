"""Two-point configs N*O + {0,1} in O = Z[w] (A2) or Z[i] (square). Pair-zeta coefficient c(x) depends on x mod N.
On units (O/N)^x, unit-average g, then count characters in support = rank of multiplicative translates.
rank==1 => P*L(psi) candidate (Euler-product type); rank>=2 => combination of >=2 Hecke L-functions
(zeros in Re s>1 expected by Righetti/Booker-Thorne-type theorems; NOT checked here)."""
import numpy as np, itertools
def ring(kind):
    if kind=="A2": mul=lambda a,b,N:((a[0]*b[0]-a[1]*b[1])%N,(a[0]*b[1]+a[1]*b[0]+a[1]*b[1])%N); units=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
    else: mul=lambda a,b,N:((a[0]*b[0]-a[1]*b[1])%N,(a[0]*b[1]+a[1]*b[0])%N); units=[(1,0),(0,1),(-1,0),(0,-1)]
    return mul,units
def classify(kind,N,basis):
    mul,units=ring(kind)
    els=[(a,b) for a in range(N) for b in range(N)]
    one=(1%N,0)
    inv={x for x in els if any(mul(x,y,N)==one for y in els)}
    # c(x mod N) = average over sites s of #{t in basis : x + s - t ≡ 0 mod N}  i.e. x ≡ t - s
    c={x:0.0 for x in els}
    for s in basis:
        for t in basis:
            c[((t[0]-s[0])%N,(t[1]-s[1])%N)]+=1/len(basis)
    U=[(u[0]%N,u[1]%N) for u in units]
    g={x:np.mean([c[mul(u,x,N)] for u in U]) for x in inv}
    G=sorted(inv)
    M=np.array([[g[mul(a,x,N)] for x in G] for a in G])
    return len(G), int(np.linalg.matrix_rank(M,tol=1e-9)), sum(1 for x in G if g[x]!=0)
for kind in ("A2","Z2"):
    for N in range(2,9):
        G,r,supp=classify(kind,N,[(0,0),(1,0)])
        print(f"{kind} N={N}: |(O/N)^x|={G:3d}  #characters in support={r}  -> {'Euler-product type (P*L)' if r==1 else 'combination'}")
