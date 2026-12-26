# Exploratoire, après verdict : où |Z_Q1| est-il le plus petit dans la fenêtre ? (étage X, aucun critère)
import math,json
from flint import acb, ctx, dirichlet_char
ctx.prec=64
def find(q,f):
    for n in range(1,q):
        if math.gcd(n,q)==1:
            ch=dirichlet_char(q,n)
            if all(abs(complex(ch(k))-f(k))<1e-12 for k in range(1,2*q)): return ch
c20=lambda d: 0 if math.gcd(d,20)>1 else (1 if d%20 in (1,3,7,9) else -1)
c4=lambda d: 0 if d%2==0 else (1 if d%4==1 else -1)
c5=lambda d: 0 if d%5==0 else (1 if d%5 in (1,4) else -1)
a,b,c=find(20,c20),find(4,c4),find(5,c5)
Z=lambda s: s.zeta()*a.l(s)+b.l(s)*c.l(s)
res={}
for sg in (1.02,1.10,1.20):
    m=min((abs(complex(Z(acb(sg,0.05*k)))),0.05*k) for k in range(1,4001)); res[str(sg)]=m
json.dump(res,open('EXPLO_min.json','w'),indent=1); print(res)
