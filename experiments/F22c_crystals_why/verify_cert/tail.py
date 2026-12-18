import mpmath as mp
mp.mp.dps=60
def th(k,tau): return mp.jtheta(k,0,mp.exp(-mp.pi*tau))
for t in (200,):
    t=mp.mpf(t)
    a2,a3,a4=th(2,t/4),th(3,t/4),th(4,t/4)
    zn=(t/4)**1.5*(a3**3+a2**3-a4**3)/2; cs=(t/4)**1.5*(a3**3-a4**3)
    claim=40*t**4*mp.exp(-mp.pi*t/4)
    print('t=200 ZnS |Theta(1/t)|',mp.nstr(zn,5),'CsCl',mp.nstr(cs,5),'claimed integrand bound 40 t^4 e^{-pi t/4}',mp.nstr(claim,5))
    print(' th2(t/4)^3 ~',mp.nstr(a2**3,5),' 8e^{-3 pi t/16}=',mp.nstr(8*mp.exp(-3*mp.pi*t/16),5))
    print(' (th3^3-th4^3) / (15 q) =',mp.nstr((a3**3-a4**3)/(15*mp.exp(-mp.pi*t/4)),5))
    # Theta(t)-1 piece
    b2,b3,b4=th(2,4*t),th(3,4*t),th(4,4*t)
    print(' |Theta_zns(t)-1| =',mp.nstr(abs((b3**3+b4**3-b2**3)/2-1),5),' claimed 10 t^3.5 e^{-4 pi t}=',mp.nstr(10*t**3.5*mp.exp(-4*mp.pi*t),5))
# real tail of integral 2 for ZnS at worst s in [1.56,2.0]+i*12.3 (|t^{-s-1}|=t^{-sigma-1}); and the claimed TAIL
T=mp.mpf(200); sig=mp.mpf('-0.9')
f=lambda t: t**(-sig-1)*(t/4)**1.5*((th(3,t/4)**3+th(2,t/4)**3-th(4,t/4)**3)/2)
tail=mp.quad(f,[200,300,500,1000])
print('true |tail| bound for ZnS at worst sigma=-0.9:',mp.nstr(tail,5),' claimed TAIL=80T^4e^{-pi T/4}=',mp.nstr(80*T**4*mp.exp(-mp.pi*T/4),5))
