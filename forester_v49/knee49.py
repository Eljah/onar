from path49 import *
def knee(Q,v):
 d=norm(v[0,2]-v[2,2])
 beta=np.arccos(d*d/12.5-1)+np.radians(13)
 return np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta))
def scan():
 h=74.92
 vstart[2]=old[2];vstart[2,:2,2]-=.48
 def pose(d):
    vstart[2,2:,2]=-2.91+d
    return pose49(h,reach(h,0))
 def at(d):
    Q,v,c,g=pose(d)
    cg=(Q.world(centre)*sum(basekg)*G+(np.repeat(w,2,axis=1)[:,:,None]*v).sum((0,1)))/W
    return [d,knee(Q,v),int(g),cg[2]-v[2,2,2]-1.55]
 k=brentq(lambda d:at(d)[1]-1.61,0,.5)
 rows=[at(d) for d in np.r_[np.linspace(0,.8,81),k]]
 print(rows[0],rows[-1])
 save('knee',rows,'forward,cylinder,ik,outside')
if __name__=='__main__':scan()
