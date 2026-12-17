import math
from fractions import Fraction
def pair_counts(lattice_basis, basis_pts, N, R=30):
    """average over basis sites of #points of the periodic config at squared distance v (v<=N); exact for integer norms"""
    (a,b),(c,d)=lattice_basis
    cnt={}
    k=len(basis_pts)
    for s in basis_pts:
        for t in basis_pts:
            for m in range(-R,R+1):
                for n in range(-R,R+1):
                    x=m*a+n*c+t[0]-s[0]; y=m*b+n*d+t[1]-s[1]
                    yield_v=None
                    cnt.setdefault((x,y),0)
                    cnt[(x,y)]+=1
    return cnt
# Work in coordinates of O_K = Z[w], w=e^{i pi/3}: norm(m+nw)=m^2+mn+n^2 ; square lattice Z[i]: m^2+n^2
def zeta_coeffs(norm, sublattice_gens, basis, N, R=40):
    res={}
    k=len(basis)
    for s in basis:
        for t in basis:
            for i in range(-R,R+1):
                for j in range(-R,R+1):
                    x=(i*sublattice_gens[0][0]+j*sublattice_gens[1][0]+t[0]-s[0],
                       i*sublattice_gens[0][1]+j*sublattice_gens[1][1]+t[1]-s[1])
                    v=norm(*x)
                    if 0<v<=N: res[v]=res.get(v,0)+Fraction(1,k)
    return res
nA2=lambda m,n:m*m+m*n+n*n
nZ2=lambda m,n:m*m+n*n
N=300
A2=zeta_coeffs(nA2,((1,0),(0,1)),[(0,0)],N)
Z2=zeta_coeffs(nZ2,((1,0),(0,1)),[(0,0)],N)
def times_poly(base,poly,N):  # poly: dict scale->coef  (sum coef * k^{-s}) acting on norms
    out={}
    for v,c in base.items():
        for k,co in poly.items():
            if v*k<=N: out[v*k]=out.get(v*k,0)+c*co
    return out
def same(a,b,N): return all(a.get(v,0)==b.get(v,0) for v in range(1,N+1))
# kagome: 2*O_K + {0,1,w}
kag=zeta_coeffs(nA2,((2,0),(0,2)),[(0,0),(1,0),(0,1)],N)
print("kagome == (2+4^-s)/3 * zeta_A2 :",same(kag,times_poly(A2,{1:Fraction(2,3),4:Fraction(1,3)},N),N))
# honeycomb in O_K coords: A2 minus coset of sqrt(-3)O_K ; sqrt(-3) ~ 1+w (norm 3): sublattice gens (1+w),(w*(1+w)) = (1,1),(-1,2)
hc=zeta_coeffs(nA2,((1,1),(-1,2)),[(0,0),(1,0)],N)
print("honeycomb == (1+3^-s)/2 * zeta_A2:",same(hc,times_poly(A2,{1:Fraction(1,2),3:Fraction(1,2)},N),N))
# Lieb lattice: Z^2 minus (1,1)+2Z^2 => 2Z^2+{(0,0),(1,0),(0,1)}
lieb=zeta_coeffs(nZ2,((2,0),(0,2)),[(0,0),(1,0),(0,1)],N)
# test: is lieb = P * zeta_Z2 for a Dirichlet polynomial P in 2^{-s}? solve P coefficients from small norms
from itertools import product
# compute quotient series Q = lieb / Z2 (Dirichlet division) and see if finite
def ddiv(a,b,N):
    q={}
    b1=b[1]
    for n in range(1,N+1):
        s=a.get(n,0)-sum(q[d]*b.get(n//d,0) for d in q if n%d==0 and d<n)
        if s!=0:
            q[n]=Fraction(s,1)/b1
    return q
print("kagome/zeta_A2 =",ddiv(kag,A2,N))
print("lieb/zeta_Z2   =",{k:str(v) for k,v in list(ddiv(lieb,Z2,N).items())[:15]})
# checkerboard-type: Z^2 with 2-point basis {(0,0),(1,0)} mod 2Z^2... that's a lattice. Try 'square with one center removed' variants:
# rectangular 'brick': 2Z^2 + {(0,0),(1,0)} is a lattice (Z x 2Z). skip.
