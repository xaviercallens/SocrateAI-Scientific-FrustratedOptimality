# independent brute force of shell coefficients, exact via integer arithmetic (cos values via Fractions of sqrt5 not needed: float, 1e-9)
import math, itertools
def c(m,x,y,z):
    if m=='nacl': return (-1)**((x+y+z)%2)
    if m=='col': return (-1)**((x+y)%2)
    if m=='tri3': return math.cos(2*math.pi*((x+y+z)%3)/3)
    if m=='pent': return math.cos(2*math.pi*((x+2*y+3*z)%5)/5)
    if m=='pent2': return math.cos(2*math.pi*((x+y+2*z)%5)/5)
R=3  # |x|<=2 suffices for n<=8
for m in ['nacl','col','pent2','tri3','pent']:
    a={}
    for x,y,z in itertools.product(range(-R,R+1),repeat=3):
        n=x*x+y*y+z*z
        if 0<n<=8: a[n]=a.get(n,0)+c(m,x,y,z)
    sh=[(n,round(a[n],6)) for n in sorted(a) if abs(a[n])>1e-9]
    (n1,c1),(n2,c2)=sh[0],sh[1]
    o=next((n,cc) for n,cc in sh if n>n1 and cc*c1<0)
    TA=2*math.pi/math.log(n2/n1); TB=2*math.pi/math.log(o[0]/n1)
    print(m,sh,'A: T=%.3f off=%s'%(TA,0 if c1*c2<0 else 0.5),'B: n=%d T=%.3f'%(o[0],TB))
