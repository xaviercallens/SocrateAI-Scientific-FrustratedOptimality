# exact dominance check: integer a(n) (n<=N), sigma = k/2000 exact, tail bound of Lemma tail
from flint import arb, ctx, fmpq
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from coef import q
ctx.prec=200
N=20000
def coefs(kind):
    import math
    a=[0]*(N+1); R=int(math.isqrt(N))+1
    for x in range(-R,R+1):
        for y in range(-R,R+1):
            xy=x*x+y*y
            if xy>N: continue
            for z in range(-R,R+1):
                n=xy+z*z
                if 0<n<=N: a[n]+=q(kind,x,y,z)
    return a
def tau(s,N):
    R=arb(N).sqrt(); h=arb(3).sqrt()/2
    return (R/(R-h))**(2*s)*4*arb.pi()*(R-h)**(3-2*s)/(2*s-3)
for kind,k in (("nacl",4580),("cscl",4726),("zns",4413)):
    a=coefs(kind); n1=min(n for n in range(1,N+1) if a[n])
    for kk in (k,k-1):
        s=arb(kk)/2000
        rest=sum((abs(a[n])*arb(n)**(-s) for n in range(n1+1,N+1) if a[n]),arb(0))+tau(s,N)
        m=abs(a[n1])*arb(n1)**(-s)-rest
        print(kind,kk/2000,m.str(5),m>0)
