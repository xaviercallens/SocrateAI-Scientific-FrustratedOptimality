# Estimation grossière (palier X) AVANT de figer : bord des zéros de Z_NaCl lu sur le tore, configurations réelles.
# Z_NaCl(s) = sum (-1)^n r_3(n) n^{-s}. Relèvement : n^{-it} -> prod_p z_p^{v_p(n)}, z_p = ±1 pour p <= 29.
import numpy as np, itertools
N=60000
r3=np.zeros(N+1,dtype=np.int64); R=int(N**.5)+1
x=np.arange(-R,R+1); sq=x*x
for a in sq:
    for b in sq:
        if a+b>N: continue
        c=sq[a+b+sq<=N]; np.add.at(r3,a+b+c,1)
r3[0]=0; n=np.arange(N+1); b=np.where(n%2==0,1,-1)*r3
P=[2,3,5,7,11,13,17,19,23,29]
V=np.zeros((len(P),N+1),dtype=np.int64)
for i,p in enumerate(P):
    m=n.copy(); m[0]=1
    while True:
        d=(m%p==0)&(n>0)
        if not d.any(): break
        V[i]+=d; m=np.where(d,m//p,m)
def F(sig,signs):
    w=b[1:]*n[1:].astype(float)**(-sig); par=(V[:,1:]*(np.array(signs)[:,None]==-1)).sum(0)%2
    return np.sum(np.where(par==1,-w,w))
best=None
for signs in itertools.product([1,-1],repeat=len(P)):
    vals=[F(s,signs) for s in (1.6,2.6)]
    if np.sign(vals[0])!=np.sign(vals[1]):
        lo,hi=1.6,2.6
        for _ in range(30):
            mid=(lo+hi)/2
            if np.sign(F(mid,signs))==np.sign(vals[0]): lo=mid
            else: hi=mid
        if best is None or lo>best[0]: best=(lo,signs)
print('N =',N,' plus grand sigma de changement de signe (configurations réelles, 10 premiers) :',best)
print('ligne réelle (tous +1) F(2.0), F(2.24) =',F(2.0,[1]*10),F(2.24,[1]*10))
print('ordre de la queue à sigma=2 : ~', float(np.sum(np.abs(b[N//2:])*n[N//2:].astype(float)**-2.0)))
