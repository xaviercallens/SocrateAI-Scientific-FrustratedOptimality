import mpmath as mp, itertools, sys
mp.mp.dps = 40
def th(k, tau):  # th_k(tau) with nome q = exp(-pi tau), th2=sum q^{(n+1/2)^2}
    q = mp.exp(-mp.pi*tau)
    return mp.jtheta(k, 0, q)   # mpmath jtheta uses nome q: th3=sum q^{n^2}, th2=2q^{1/4}...
def Th(kind, t):
    a2,a3,a4 = th(2,4*t), th(3,4*t), th(4,4*t)
    if kind=='cscl': return a3**3-a2**3
    if kind=='zns': return (a3**3+a4**3-a2**3)/2
    return a3**3
def Th_inv(kind, t):  # Theta(1/t) via transformation, my own derivation
    a2,a3,a4 = th(2,t/4), th(3,t/4), th(4,t/4); f=(t/4)**mp.mpf(1.5)
    if kind=='cscl': return f*(a3**3-a4**3)
    if kind=='zns': return f*(a3**3+a2**3-a4**3)/2
def Lam(kind, s, t0=mp.mpf(1)):
    s = mp.mpmathify(s)
    f1 = lambda t: t**(s-1)*(Th(kind,t)-1)
    f2 = lambda u: u**(-s-1)*Th_inv(kind,u)   # = u^{-s-1}Theta(1/u)
    pts1=[t0,t0+2,t0+10,60,400]; pts2=[1/t0,1/t0+2,1/t0+10,60,400]
    I1=mp.quad(f1,pts1); I2=mp.quad(f2,pts2)
    return I1+I2-t0**s/s
def Z(kind,s,t0=1):
    s=mp.mpmathify(s); return mp.exp(s*mp.log(mp.pi))*Lam(kind,s,mp.mpf(t0))/mp.gamma(s)
def coeffs(kind,N=20):
    d={}
    for X in itertools.product(range(-6,7),repeat=3):
        n=sum(x*x for x in X)
        if n==0 or n>N: continue
        ev=[x%2==0 for x in X]
        if kind=='cscl': c=1 if all(ev) else (-1 if not any(ev) else 0)
        else:
            if all(ev): c=1 if (sum(X)//2)%2==0 else 0
            elif not any(ev): c=-1 if ((sum(X)-3)//2)%2==0 else 0
            else: c=0
        d[n]=d.get(n,0)+c
    return {k:v for k,v in sorted(d.items()) if v}
if __name__=='__main__':
    for k in ('cscl','zns'): print(k, coeffs(k))
    # Madelung and t0 independence
    for k,ref in (('cscl','1.76267477307'),('zns','1.63805505338')):
        for t0 in (1,0.6,1.7):
            z=Z(k,mp.mpf(1)/2,t0); print(k,'t0',t0,'Madelung',mp.nstr(-z.real*mp.sqrt(3),20),ref)
    # direct sum at s=3
    for k in ('cscl','zns'):
        d=coeffs(k,3000); 
        print(k,'direct s=3 (N<=3000, cube 6 limited)',mp.nstr(sum(v*mp.mpf(n)**-3 for n,v in coeffs(k,36).items()),12),'theta',mp.nstr(Z(k,3,0.6).real,12))
    # zeros
    for k,c0 in (('zns',mp.mpc('1.76173161316177','12.3044394673752')),('cscl',mp.mpc('1.85488414074901','45.3097119637443'))):
        c0 = c0 if k=='zns' else mp.mpc('1.85488414074901','45.3097119638443')
        for t0 in (1,0.6):
            z=mp.findroot(lambda s: Z(k,s,t0), c0, tol=1e-30, maxsteps=10)
            print(k,'t0',t0,'zero',mp.nstr(z.real,22),mp.nstr(z.imag,22),'|Z(c0)|',mp.nstr(abs(Z(k,c0,t0)),5),flush=True)
