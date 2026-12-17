# count O^x-orbits on (O/N)^x for O=Z[i], Z[omega]
def run(name, mul, units):
    for N in range(2,9):
        els=[(a,b) for a in range(N) for b in range(N)]
        def m(x,y): p=mul(x,y); return (p[0]%N,p[1]%N)
        one=(1,0)
        U=[x for x in els if any(m(x,y)==one for y in els)]
        seen=set(); orb=0
        for x in U:
            if x in seen: continue
            orb+=1
            for u in units: seen.add(m(u,x))
        # orbits of {+-1}-cosets: the two-point set N O u (N O +1): coefficient indicator of {+1,-1}; Euler-type conj iff one orbit
        print(name,'N=%d |(O/N)^x|=%d orbits=%d'%(N,len(U),orb))
gmul=lambda x,y:(x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0])
# omega^2=-1-omega: (a+bw)(c+dw)=ac+(ad+bc)w+bd w^2 = ac-bd + (ad+bc-bd)w
emul=lambda x,y:(x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]-x[1]*y[1])
run('Z[i]',gmul,[(1,0),(-1,0),(0,1),(0,-1)])
run('Z[w]',emul,[(1,0),(-1,0),(0,1),(0,-1),(-1,-1),(1,1)])
