import re, sys, itertools
from fractions import Fraction
from collections import Counter
src=open(sys.argv[1]).read()
body=re.search(r'def block[^\n]*:=\s*!!\[(.*?)\]',src,re.S).group(1)
B=[[int(x) for x in row.split(',')] for row in body.split(';')]
assert len(B)==12 and all(len(r)==12 for r in B)
G=[[int(i==j) for j in range(12)]+B[i] for i in range(12)]
C=set()
for a in range(4096):
    w=[0]*24
    for i in range(12):
        if a>>i&1: w=[(x+y)&1 for x,y in zip(w,G[i])]
    C.add(tuple(w))
print('codewords',len(C),'weights',sorted(Counter(map(sum,C)).items()))
assert all(sum(x*y for x,y in zip(r,s))%2==0 for r in G for s in G); print('self-orthogonal: yes (dim 12, so self-dual)')
# Leech lattice exactly as Leech/Basic.lean: B = {y in Z^24 : y mod 2 in C, sum y = 0 mod 4}, L = B u (s+B), form = dot/2.
# Work with doubled coordinates u=2y (integers); then form(y,y') = u.u'/8.
s2=[-3]+[1]*23
def e(i): return [int(k==i) for k in range(24)]
gens=[]
for r in G:
    assert sum(r)%4==0; gens.append([2*x for x in r])
for i in range(23): gens.append([4*(a-b) for a,b in zip(e(i),e(i+1))])
gens.append([8*x for x in e(0)]); gens.append([4*(a+b) for a,b in zip(e(0),e(1))]); gens.append(s2)
def hnf(M):
    M=[r[:] for r in M]; out=[]
    for c in range(24):
        piv=[r for r in M if r[c]]; rest=[r for r in M if not r[c]]
        while len(piv)>1:
            piv.sort(key=lambda r:abs(r[c])); p=piv[0]; new=[p]
            for r in piv[1:]:
                q=r[c]//p[c]; t=[a-q*b for a,b in zip(r,p)]
                (new if t[c] else rest).append(t)
            piv=new
        out.append(piv[0]); M=rest
    assert all(not any(r) for r in M); return out
basis=hnf(gens)
Gram=[[Fraction(sum(a*b for a,b in zip(u,v)),8) for v in basis] for u in basis]
print('rank',len(basis),'Gram integral',all(x.denominator==1 for r in Gram for x in r),'even diagonal',all(Gram[i][i]%2==0 for i in range(24)))
# exact LDL^T : pivots positive (positive definite) and product = det
A=[r[:] for r in Gram]; det=Fraction(1); piv=[]
for i in range(24):
    p=A[i][i]; piv.append(p); det*=p
    for j in range(i+1,24):
        f=A[j][i]/p
        for k in range(i,24): A[j][k]-=f*A[i][k]
print('det',det,'positive definite',all(p>0 for p in piv))
def inB(y):  # y integer vector
    return tuple(t&1 for t in y) in C and sum(y)%4==0
def inL(u):  # u = 2y
    if all(t%2==0 for t in u) and inB([t//2 for t in u]): return True
    d=[a-b for a,b in zip(u,s2)]
    return all(t%2==0 for t in d) and inB([t//2 for t in d])
# All vectors of form value 2 and 4: u.u = 16 and 32.
for norm in (2,4):
    target=8*norm; integral=0; half=0
    # u all even: y=u/2 in B, y.y = target/4; y mod 2 = c, weight(c) <= y.y
    yy=target//4
    def shells(n,budget,parity):
        # number of y with y mod 2 = parity, y.y = yy, sum y mod 4 -> Counter
        dp=Counter({(0,0):1})
        for i in range(n):
            nd=Counter()
            for (q,sm),ct in dp.items():
                for t in (-4,-3,-2,-1,0,1,2,3,4):
                    if t%2==parity[i] and q+t*t<=yy: nd[(q+t*t,(sm+t)%4)]+=ct
            dp=nd
        return dp[(yy,0)]
    cache={}
    for c in C:
        w=sum(c)
        if w>yy: continue
        if w not in cache: cache[w]=shells(24,yy,[1]*w+[0]*(24-w))
        integral+=cache[w]
    # u all odd: entries from {±1,±3,±5}, u.u = target with 24 entries
    if target>=24:
        extra=target-24
        assert extra in (8,)  # exactly one entry ±3, others ±1
        for c in C:
            for j in range(24):
                u=[]
                for i in range(24):
                    mag=3 if i==j else 1
                    cand=[t for t in (mag,-mag) if (t-s2[i])%2==0 and ((t-s2[i])//2)%2==c[i]]
                    assert len(cand)==1; u.append(cand[0])
                if inL(u): half+=1; assert sum(x*x for x in u)==target
    print(f'norm {norm}: integral-coset {integral}, half-integral coset {half}, total {integral+half}')
# Shell counts m=1..6 straight from the definition, against (65520/691)(sigma11 - tau), tau from q*prod(1-q^n)^24.
M=6; top=32*M
def dp(residues, modu, summod):
    # residues[i] = allowed residue of u_i modulo modu; returns Counter{(u.u, sum u mod summod)}
    d=Counter({(0,0):1})
    for res in residues:
        nd=Counter(); R=int(top**.5)+1
        vals=[t for t in range(-R,R+1) if t%modu==res and t*t<=top]
        for (q,sm),ct in d.items():
            for t in vals:
                if q+t*t<=top: nd[(q+t*t,(sm+t)%summod)]+=ct
        d=nd
    return d
tot=Counter()
# integral coset: u=2y, u_i = 2 c_i mod 4, sum u = 0 mod 8
for w,ct in Counter(map(sum,C)).items():
    d=dp([2]*w+[0]*(24-w),4,8)
    for m in range(M+1): tot[m]+=ct*d[(16*m,0)]
# half-integral coset: u=s2+2k, u_i = s2_i+2c_i mod 4, sum u = 20 = 4 mod 8
for n1,ct in Counter(sum((s2[i]+2*c[i])%4==1 for i in range(24)) for c in C).items():
    d=dp([1]*n1+[3]*(24-n1),4,8)
    for m in range(M+1): tot[m]+=ct*d[(16*m,4)]
tau=[0,1]+[0]*(M-1)
for n in range(1,M+1):
    for _ in range(24):
        for k in range(M,n-1,-1): tau[k]-=tau[k-n]
for m in range(1,M+1):
    s=sum(d**11 for d in range(1,m+1) if m%d==0); f=Fraction(65520,691)*(s-tau[m])
    print('m',m,'direct count',tot[m],'formula',f,'tau',tau[m],tot[m]==f)
print('r(0)',tot[0])
