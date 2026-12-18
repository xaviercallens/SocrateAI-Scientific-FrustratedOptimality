import mpmath as mp
mp.mp.dps=30
T3=lambda t: mp.jtheta(3,0,mp.exp(-mp.pi*t))**3
def Z3(s):
    s=mp.mpf(s)
    I=mp.quad(lambda t:(t**(s-1)+t**(mp.mpf(1)/2-s))*(T3(t)-1),[1,3,10,60,400])
    return mp.pi**s*(I-1/s+1/(s-mp.mpf(3)/2))/mp.gamma(s)
def Z3_4(s):  # producer's variant: Theta=th3(4t)^3, ThetaInv=t^1.5 th3(t)^3, minus 1/(3/2-s)
    s=mp.mpf(s)
    f=lambda t: t**(s-1)*(mp.jtheta(3,0,mp.exp(-4*mp.pi*t))**3-1)+t**(-s-1)*t**1.5*T3(t)
    I=mp.quad(f,[1,3,10,60,400]); return mp.pi**s*(I-1/s-1/(mp.mpf(3)/2-s))/mp.gamma(s)
print('Z3(3) formula',mp.nstr(Z3(3),12),'direct',mp.nstr(sum(mp.mpf(1)/(x*x+y*y+z*z)**3 for x in range(-25,26) for y in range(-25,26) for z in range(-25,26) if x*x+y*y+z*z),12))
for sg in ('1.5617316131617681','1.5617095782921695','1.6548841407490118'):
    print(sg,'true Z3',mp.nstr(Z3(sg),8),'producer-variant',mp.nstr(Z3_4(sg),8))
