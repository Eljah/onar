from seat52 import *
s0=descend(1)
k0,e0=map(polar,np.diff(s0[2][:,1],axis=0))
def swing(t):
 Q,L,v,d,c,g=s0
 knots=np.array([[k0,e0],[-35,5],[-15,60],[15,80],[55,100],[100,130],[140,165],[160,180]])
 a,b=[np.interp(t,np.linspace(0,1,len(knots)),u) for u in knots.T]
 return Q,L,arm(v,1,a,b),d,c,g
def lean(t,y=ys,z=zs,end=44):
 s=pose(y,z,0)
 Q,L,v,d,c,g=s
 d=s0[3]+t*(end-s0[3])
 Q=torso(d,0);Q.o=L.o.copy()
 v[0,:2]=Q.world(A.local(V[0,:2]))
 for i in [0,1]:v=arm(v,i,160+t*10,180+t*10,1.347-.007*t,1.008-.008*t)
 return Q,L,v,d,c,g
if __name__=='__main__':
 print(k0,e0)
 for t in np.linspace(0,1,15):
    s=swing(t)
    print('s',round(t,2),np.round(gaps52(s),3),round(run(s)[0],3),flush=True)
 for t in np.linspace(0,1,11):
    s=lean(t)
    print('b',round(t,2),np.round(gaps52(s),3),np.round(run(s)[[0,5,6,7]],3))
 for d in [44,45,46,47,48]:
    s=lean(1,end=d)
    print(d,run(s,seat=False)[0],solve49.ratios.round(3),flush=True)
