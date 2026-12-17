from fractions import Fraction as F
import math, cmath
N=600
chi5=[0,1,-1,-1,1]
a=[0]+[F(2) if n%5==0 else (F(1) if n%5 in (1,4) else F(0)) for n in range(1,N+1)]
rev=[0]+[F(1,2)*(1+(1 if n%5==0 else 0)) + F(1,2)*chi5[n%5] for n in range(1,N+1)]
cor=[0]+[F(1,2)*(1+(3 if n%5==0 else 0)) + F(1,2)*chi5[n%5] for n in range(1,N+1)]
print('review q=5 formula matches:', all(a[n]==rev[n] for n in range(1,N+1)), 'first mismatch (n,actual,review):', next((n,a[n],rev[n]) for n in range(1,N+1) if a[n]!=rev[n]))
print('corrected 1/2(1+3*5^-s)zeta+1/2L matches:', all(a[n]==cor[n] for n in range(1,N+1)))
# q=6: 1-x-y+3xy=0, x=2^-s,y=3^-s, independent phases (Bohr). y=(1-x)/(1-3x); |.| ranges over [min,max] of endpoints theta=0,pi (Mobius, monotone in cos)
def feas(s):
    p=2**-s; t=3**-s
    e0=abs(1-p)/abs(1-3*p) if abs(1-3*p)>0 else float('inf'); e1=(1+p)/(1+3*p)
    return min(e0,e1)<=t<=max(e0,e1)
ss=[i/100000 for i in range(0,200001)]
fe=[s for s in ss if feas(s)]
print('q=6 sigma range [%.5f, %.5f] count %d expected %d'%(fe[0],fe[-1],len(fe),round((fe[-1]-fe[0])*100000)+1))
r=[(1+cmath.sqrt(-7))/4,(1-cmath.sqrt(-7))/4]; print('q=4 sigma=',[-math.log(abs(z))/math.log(2) for z in r])
