# Independent check: P = qZ u (qZ+r); a(n) = coefficient of n^{-s} in
# Z_P(s) = (1/2) sum_{i,j} sum_{x in qZ, x+v_j-v_i != 0} |x+v_j-v_i|^{-s} / 2   (halved so that Z_Z = zeta)
# Here we use the convention matching the review's q=3 output; we print both normalisations' D.
import cmath, math, sys
from math import gcd
import flint
N = 1200
def mu(n):
    r=1; m=n; p=2
    while p*p<=m:
        if m%p==0:
            m//=p
            if m%p==0: return 0
            r=-r
        p+=1
    if m>1: r=-r
    return r
MU=[0]+[mu(n) for n in range(1,N+1)]
def coeffs(q,r):
    # count, for each n>=1, #{(i,j,x): |x+v_j-v_i| = n}, divided by k=2 ; v=(0,r)
    a=[0]*(N+1)
    for d in (0,0,r,-r):
        for n in range(1,N+1):
            # x in qZ with |x+d| = n : x+d = n or x+d=-n
            if (n-d)%q==0: a[n]+=1
            if (-n-d)%q==0: a[n]+=1
    # divide by k=2, keep as Fraction-free (all even?) 
    return [x/2 for x in a]
def prim_chars(f):
    if f==1: return [[1+0j]]
    G=flint.dirichlet_group(f); e=G.exponent()
    out=[]
    for m in range(1,f+1):
        if gcd(m,f)!=1: continue
        c=flint.dirichlet_char(f,m)
        if f>1 and not c.is_primitive(): continue
        vals=[0j]*f
        for n in range(f):
            if gcd(n,f)==1: vals[n]=cmath.exp(2j*math.pi*int(c.chi_exponent(n))/int(e))
        out.append(vals)
    return out
def test(a,f,vals):
    b=[0j]*(N+1)
    for d in range(1,N+1):
        if a[d]==0: continue
        for m in range(1,N//d+1):
            if MU[m]: b[d*m]+=a[d]*MU[m]*vals[m%f]
    supp=[n for n in range(1,N+1) if abs(b[n])>1e-9]
    return supp,b
res={}
for q in range(2,31):
    for r in range(1,q):
        if gcd(r,q)!=1: continue
        a=coeffs(q,r)
        hits=[]
        for f in [d for d in range(1,q+1) if q%d==0]:
            for vals in prim_chars(f):
                supp,b=test(a,f,vals)
                if supp and max(supp)<=q*q:
                    hits.append((f,[ (n, round(b[n].real,6)+ (round(b[n].imag,6)*1j if abs(b[n].imag)>1e-9 else 0)) for n in supp]))
        res[(q,r)]=hits
for q in range(2,31):
    rs=[r for r in range(1,q) if gcd(r,q)==1]
    eul=[r for r in rs if res[(q,r)]]
    phi=len(rs)
    print(q,'phi',phi,'euler-type r:',eul, ('D:'+str(res[(q,eul[0])]) if eul else ''))
