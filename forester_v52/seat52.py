from lower52 import *
ys=y0-A.world(P)[1];zs=-1.395
def run(s,k=10,mu=.51,seat=True):
 Q,L,v,d,c,g=s
 prev=centre.copy()
 try:
    centre[:]+=350/M*(Q.local(L.world(seatLocal))-seatLocal)
    return solve49(Q,v,c,'rail' if seat else 'lift',mu,k,30,point=Q.local(L.world(P)) if seat else None,pair=seat)
 finally:centre[:]=prev
def gaps52(s):
 Q,L,v,d,c,g=s
 def check(j,b):
    seg=v[b+1,j]-v[b,j]
    u=v[b,j]+np.linspace(0,1,201)[:,None]*seg
    a=Q.local(u);r=L.local(u)
    return np.minimum(clearance(a,r),sector(r,d)).min()-(.14 if j<2 else .32)-norm(seg)/400
 edge=min((1.5-abs(v[:,:,0])-[[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]]).ravel())
 wrist=min(clearance(Q.local(v[2,:2]),L.local(v[2,:2])))-.48
 return [min(check(j,b) for b in [0,1]) for j in range(4)]+[edge,wrist]
def descend(t):
 return pose(y0+(ys-y0)*t,z0+(zs-z0)*t,13*(1-t),138+22*t,180)
if __name__=='__main__':
 for t in np.linspace(0,1,11):
    s=descend(t)
    print(round(t,2),s[5],round(s[3],2),np.round(gaps52(s),3),round(run(s,7,seat=False)[0],3))
 print('seat',run(s),s[2],s[1].world(P))
