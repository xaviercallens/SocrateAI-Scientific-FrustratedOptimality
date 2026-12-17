from fractions import Fraction as F
M=400; R=60
def counts(normf, lat, basis):
    # lat: function (a,b)->point tuple in Z^2 coords of underlying ring; basis: list of points
    k=len(basis); c=[F(0)]*(M+1)
    for vi in basis:
        for vj in basis:
            for a in range(-R,R+1):
                for b in range(-R,R+1):
                    x=lat(a,b); p=(x[0]+vj[0]-vi[0], x[1]+vj[1]-vi[1])
                    n=normf(p)
                    if 0<n<=M: c[n]+=F(1,k)
    return c
eis=lambda p: p[0]*p[0]-p[0]*p[1]+p[1]*p[1]   # a+b*omega
gau=lambda p: p[0]*p[0]+p[1]*p[1]
def r(normf):
    c=[0]*(M+1)
    for a in range(-R,R+1):
        for b in range(-R,R+1):
            n=normf((a,b))
            if 0<n<=M: c[n]+=1
    return c
rA=r(eis); rZ=r(gau)
# honeycomb: Lambda=(1-omega)Z[omega]: (1-w)(a+bw)=a+bw-aw-bw^2 ; w^2=-1-w -> a+b + (b-a+b)w = (a+b) + (2b-a)w
hon=counts(eis, lambda a,b:(a+b,2*b-a), [(1,0),(-1,0)])
kag=counts(eis, lambda a,b:(2*a,2*b), [(0,0),(1,0),(0,1)])
lie=counts(gau, lambda a,b:(2*a,2*b), [(0,0),(1,0),(0,1)])
def g(c,m,d): return c[m//d] if m%d==0 else 0
ok_h=all(hon[m]==F(rA[m]+g(rA,m,3),2) for m in range(1,M+1))
ok_k=all(kag[m]==F(2*rA[m]+g(rA,m,4),3) for m in range(1,M+1))
ok_l=all(lie[m]==F(2*rZ[m]+g(rZ,m,4),3) for m in range(1,M+1))
print('honeycomb',ok_h,'kagome',ok_k,'lieb',ok_l)
print('honeycomb min nonzero norm', min(m for m in range(1,M+1) if hon[m]))
