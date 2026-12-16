from diag import *
from scipy.optimize import differential_evolution
from scipy.spatial import ConvexHull
core=[*boxes,head]
def hull(points):return points[ConvexHull(points).vertices]
base=hull(np.vstack([corners(b)[:,:2] for b in core]))
def rect(x,y,w,h):
 return np.array([[x-w,y-h],[x+w,y-h],[x+w,y+h],[x-w,y+h]])
def geom(q):
 hip,knee,ank=np.radians(q);sh=hip+knee;phi=sh-ank
 K=np.array([-2.5*sin(hip),-2.5*cos(hip)])
 A=K-2.5*np.array([sin(sh),cos(sh)])
 R=np.array([[cos(phi),sin(phi)],[-sin(phi),cos(phi)]])
 sole=rect(0,-.39,1.55,.11)@R.T+A
 # previous right leg housing projects beyond toe
 saw=rect(1.67,-.31,.13,.10)@R.T+A
 return K,A,sole,saw
def parts(q,tool=True):
 K,A,sole,saw=geom(q)
 out=[base,rect(0,0,.32,.75),rect(0,0,.20,1.125),rect(K[0],0,.32,.82),rect(A[0],0,.32,.88)]
 for x in [sole[:,0].min(),sole[:,0].max()]:out.append(np.array([[x,1.095],[x,-1.095]]))
 if tool:out.append(rect(saw[:,0].mean(),-.525,np.ptp(saw[:,0])/2,.425))
 return np.vstack(out)
def cost(q,tool=True):
 K,A,sole,saw=geom(q)
 d=cdist(parts(q,tool),parts(q,tool)).max()
 cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*cos(radians(q[1]+26)))
 return d+20*max(0,1.61-cyl,cyl-2.518,K[1]+.5,A[1]-K[1]+.4,max(sole[:,1])-K[1]+.35)
if __name__=='__main__':
 for tool in [True,False]:
    for limit in [51,70,85]:
        a=differential_evolution(lambda q:cost(q,tool),[(-60,20.55),(5,129),(-14,limit)],seed=2,tol=1e-7,maxiter=60)
        print(tool,limit,a.x,a.fun,geom(a.x)[:2],flush=True)
