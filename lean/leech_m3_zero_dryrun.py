# Dry run of the LeechZero1.lean error budget (floating point / Arb, not part of any proof).
# Run: /mnt/data/xdev-cache/venv-arb/bin/python -I lean/leech_m3_zero_dryrun.py
from flint import acb, arb, ctx, fmpq
ctx.prec=300
N,m=30,5
c=acb(arb(1238401494645)/10**11, arb(2332995957480)/10**11)
h=arb(4)/10**6; r=arb(2)/10**6
def sig(k,n): return sum(d**k for d in range(1,n+1) if n%d==0)
def tau(n):
    v=65520*sig(11,n)+691*1008*sig(5,n)-691*254016*sum(sig(5,k)*sig(5,n-k) for k in range(1,n))
    assert v%762048==0; return v//762048
B={2:fmpq(1,6),4:fmpq(-1,30),6:fmpq(1,42),8:fmpq(-1,30),10:fmpq(5,66)}
def fact(n): return 1 if n<2 else n*fact(n-1)
def emMain(w):
    S=sum((acb(n)**(-w) for n in range(1,N)),acb(0))
    S+=acb(N)**(1-w)/(w-1)+acb(N)**(-w)/2
    for j in range(1,2*m):
        if j+1 in B:
            poch=acb(1)
            for i in range(j): poch*=w+i
            S+=poch*arb(B[j+1])/fact(j+1)*acb(N)**(-w-j)
    return S
def emErr(R,):
    p=arb(1)
    for i in range(2*m): p*=R+i
    return p*arb(5)/66/fact(2*m)/arb(N)**(2*m)/(2*m)
def Z(s):
    K=arb(65520)/691
    A=emMain(s); Bv=emMain(s-11); T=sum((tau(n)*acb(n)**(-s) for n in range(1,N+1)),acb(0))
    e1=emErr(27); e2=emErr(24); et=arb(6)/5/(5*arb(N)**5)
    G=K*(A*Bv-T)
    err=K*(e1*abs(Bv)+e2*abs(A)+e1*e2+et)
    exact=K*(s.zeta()*(s-11).zeta()-T)
    return G,err,e1,e2,et,abs(A),abs(Bv)
g0=Z(c); g1=Z(c+h)
for g in (g0,g1): print("G",g[0].str(8,radius=False),"|G|",abs(g[0]).str(5),"err",g[1].str(5),"e1",g[2].str(3),"e2",g[3].str(3),"tau",g[4].str(3),g[5].str(3),g[6].str(3))
a=(g1[0]-g0[0])/h
# independent reference value and derivatives
def Zref(s,NN=4000):
    K=arb(65520)/691
    tl=tauref
    return K*(s.zeta()*(s-11).zeta()-sum((t*acb(n+1)**(-s) for n,t in enumerate(tl)),acb(0)))
tauref=[tau(n) for n in range(1,201)]
print("ref |Z(c)|",abs(Zref(c)).str(5))
print("ref Z'",((Zref(c+h/1000)-Zref(c))/(h/1000)).str(8,radius=False))
print("slope",a.str(8,radius=False),abs(a).str(6))
B0=arb(259)*9; M=B0*100
eps=abs(g0[0])+g0[1]
eta=M*h+(g0[1]+g1[1])/h
K=M*r+eta
rhs=(abs(a)-K)*r
print("M",M.str(5),"eps",eps.str(5),"eta",eta.str(5),"K",K.str(5),"|a|/K",(abs(a)/K).str(4),"rhs",rhs.str(5),"rhs/eps",(rhs/eps).str(4))
