from collections import defaultdict
def q(kind,x,y,z):
    ev=lambda v: v%2==0
    if kind=="nacl": return 1 if (x+y+z)%2==0 else -1
    if kind=="cscl": return 1 if ev(x) and ev(y) and ev(z) else (-1 if not(ev(x) or ev(y) or ev(z)) else 0)
    if kind=="zns":
        if ev(x) and ev(y) and ev(z) and (x//2+y//2+z//2)%2==0: return 1
        if (not ev(x)) and (not ev(y)) and (not ev(z)) and ((x-1)//2+(y-1)//2+(z-1)//2)%2==0: return -1
        return 0
if __name__=="__main__":
  for kind in ("nacl","cscl","zns"):
     a=defaultdict(int); R=6
     for x in range(-R,R+1):
         for y in range(-R,R+1):
             for z in range(-R,R+1):
                 n=x*x+y*y+z*z
                 if 0<n<=12: a[n]+=q(kind,x,y,z)
     print(kind, {n:a[n] for n in sorted(a) if a[n]})
