from move49 import *
def tilt(h,y,z,r):
 t=np.radians(r)
 B=copy(base);B.o=np.array([-.35*np.sin(t),y,z])
 return turn(h,r,-1.347,1.347,np.zeros(3),B)
def part(d,r,y,h=70,z=Z):
 vstart[2,2:,2]=-2.91
 vstart[2,0,2]=old[2,0,2]-d
 s=tilt(h,y,z,r);Q,v,c,g=s
 print(d,r,y,g,np.round([*norm(v[2,:2]-v[0,:2]),*check([s],60)[0,2:],effort(s,8,.51)[0] if g else -1],3),flush=True)
if __name__=='__main__':
 for d in [.06,.1,.14,.18]:
    for k in range(4):
        part(d,-d*24,1.219+d*.29-k*.009)
