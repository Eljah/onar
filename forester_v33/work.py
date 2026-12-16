import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v29'))
from model import *
from solve import core
from pack import boxes
from itertools import product
def work(dt=.05,sy=1.35,offset=0,park=.52,lean=0,dh=0,twist=0):
 t=np.linspace(0,73,round(73/dt)+1)
 poses=[pose(v) for v in t]
 H,D,N,tree,U,F=[np.array([o[k] for o in poses]) for k in [0,1,2,4,5,6]]
 H[:,0]+=offset*r(t,53,57)*(1-r(t,67,73))
 u=r(t,55,59)*(1-r(t,65,69));H[:,2]+=dh*u
 ang=np.arctan2(D[:,0],D[:,2])-lean*u;D=np.c_[np.sin(ang),0*t,np.cos(ang)];N=np.cross(Y,D)
 def local(P):
    return np.array([np.sum((P-H)*n,axis=-1) for n in [N,Y,D]]).T
 arms=[]; legs=[]
 for j,s in enumerate([-1,1]):
    A,W,C=[np.array([o[3][j][k] for o in poses]) for k in [2,7,8]]
    move=(1-r(t,7.6,11)+r(t,65,69))[:,None]*(park*N+(.35 if park else 0)*s*Y)
    W+=move;C+=move
    slide=(offset*r(t,53,57)*(1-r(t,67,73)))[:,None]*U
    W+=slide;C+=slide
    F=np.array([o[6] for o in poses]);rot=twist*u;W+=(.44*(1-np.cos(rot))-.87*np.sin(rot))[:,None]*F+s*(.87*(np.cos(rot)-1)-.44*np.sin(rot))[:,None]*Y
    B=H+s*.43*Y;v=A-B
    K=(B+A)/2+np.cross(v,Y)/np.linalg.norm(np.cross(v,Y),axis=1)[:,None]*np.sqrt(6.25-(v*v).sum(1)/4)[:,None]
    S=H+2.8*D+s*sy*Y
    v=W-S;l=np.hypot(v[:,0],v[:,2]);co=((v*v).sum(1)+1.85**2-1.95**2)/(3.7*l)
    phi=np.arctan2(v[:,2],v[:,0])+np.arccos(co.clip(-1,1))
    E=S+1.85*np.c_[np.cos(phi),0*t,np.sin(phi)]
    arms.append((S,E,W,C));legs.append((B,K,A))
 return locals()
def gap(r,points,j):
 p=points*np.array([1,2*j-1,1])
 x,y,z=p.T
 def cylinder(R,a,b):return np.hypot(np.maximum(np.hypot(x-.5,y-1.04)-R,0),np.maximum(0,np.maximum(a-z,z-b)))
 return np.array([cylinder(.22,1.50,1.556),cylinder(.153,1.556,2.9),cylinder(.085,-.76,1.5),np.hypot(np.maximum(np.hypot(x,z)-.53,0),np.maximum(abs(y-1.04)-.06,0))])
def check(m):
 t=m['t'];local=m['local']
 for j,(S,E,W,C) in enumerate(m['arms']):
    for P,Q,R in [(S,E,.14),(E,W,.14),(W,C,.11),(*m['legs'][j][:2],.32),(*m['legs'][j][1:],.32)]:
        g=np.min([gap(m,local(P+f*(Q-P)),j) for f in np.linspace(0,1,41)],0)-R
        print(j,np.round(g.min(1),3),t[g.argmin(1)])
    print('L',np.linalg.norm(S-W,axis=1).max(),'error',abs(np.linalg.norm(E-W,axis=1)-1.95).max(),'minZ',E[:,2].min())
if __name__=='__main__':check(work())
