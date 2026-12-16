from trajectory import *
from pack import saddles
from scipy.interpolate import CubicSpline
from scipy.optimize import linprog
import csv
def gap(r):
 H,d,k,z,sx,sz,ex,ez,wx,si,co=[r[n] for n in 'H d k z sx sz ex ez wx si co'.split()]
 lines=[[(0,.43,H),(k,.495,z)],[(k,.495,z),(d,.56,r.get("h",.5))],[(sx,1.27,sz),(ex,1.27,ez)],[(ex,1.27,ez),(wx,1.27,r.get("wz",.48))],[(d-1.55,.56,r.get("h",.5)-.25),(d+1.55,.56,r.get("h",.5)-.25)]]
 B=np.array([b[2:] for b in boxes+saddles]);out=[]
 for line,radius in zip(lines,[.32,.32,.2,.2,.25]):
    x,y,u=np.linspace(*line,101).T
    P=np.c_[x*si+(u-H)*co,y,-x*co+(u-H)*si]
    D=np.abs(P[:,None]-B[:,:3])-B[:,3:]/2
    out.append(np.min(np.linalg.norm(D.clip(0),axis=2)+np.minimum(0,D.max(2)))-radius)
 return out
def one(r,cap=1):
 # max total load on hands and min total load on hands with one supporting arm
 dx,sz,arm,sx,wx,ex,ez,d,cg,span=[r[n] for n in 'dx sz arm sx wx ex ez d cg span'.split()]
 A=[];B=[]
 def pair(x,y,z,t):
    A.extend([[x,y],[-x,-y]]);B.extend([t-z,t+z])
 pair(dx,sz,-G*(arm-1807*sx),68.937*cap)
 pair(wx-ex,ez,-G*803.5*(wx-ex),49.851*cap)
 pair(span,-.5,2*W*(cg-d)-G*250*1.67,2*111.666)
 for sign in [-1,1]:
    A.extend([[sign*span+1.55,0],[-.35,sign],[.35,sign]])
    B.extend([2*W*(1.55-sign*(cg-d)),0,.7*W])
 res=linprog([1,0],A_ub=A,b_ub=B,bounds=[(0,2*W),(None,None)])
 return res.x[0] if res.success else np.nan
if __name__=='__main__':
 span=5.15;p=build(span,70);fn=CubicSpline(np.arange(len(p)),p)
 with open('track.csv','w') as f:
    wr=csv.writer(f);wr.writerow('angle H d F Q hip knee ankle hand_reach elbow_height back_gap mu COP Ts Te usage min_constraint thigh shin arm forearm foot one_min_kN two_min_kN'.split())
    for a in np.linspace(0,70,701):
        v=fn(a);r=state(a,v,span)
        wr.writerow([a,*v,r['hip'],degrees(r['knee']),r['ankle'],r['L'],r['ez'],r['gap'],abs(r['Q'])/min(r['F'],r['V']),r['Ta']/r['V'],r['Ts'],r['Te'],max(r['ratios']),min(r['limits']),*gap(r),one(r),one(r,2)])
 t=np.genfromtxt('track.csv',delimiter=',',names=True)
 for n in t.dtype.names:
    q=t[n];print(n,np.nanmin(q),np.nanmax(q),np.isfinite(q).sum())
