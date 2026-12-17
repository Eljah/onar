from route44 import *
from pathlib import Path
import os
import verify44
def variant():
 old=v0.copy()
 Path('wide').mkdir(exist_ok=True);os.chdir('wide')
 v0[2,2:,2]-=.34
 Q,v,c,g=route(0);v0[:]=v
 rows=[];pts=[]
 for j in [2,3]:
    for t in np.linspace(0,1,41):
        u=old.copy()
        u[2,j,2]-=.34*t;u[2,j,1]+=.035*np.sin(np.pi*t)
        k,ok,lim=joints(Q,j,u[2,j:j+1],np.array([np.pi]))
        u[1,j]=k[0];assert ok[0] and k[0,1]-u[2,j,1]>=2.5*np.cos(np.radians(51))
        caps=[joints(Q,m,u[2,m:m+1],np.array([np.pi]))[2][0] for m in [2,3]]
        f=fit(Q,u,caps,mu=.25,free=j)
        assert f[0]<1
        pts.append(u);rows.append([j,t,*f])
    old=u
 assert abs(u-v0).max()<1e-7
 pts=np.array(pts);gaps=check([(Q,u,None,None) for u in pts],180)
 cr=cross(dict(J=pts[:,0],K=pts[:,1],D=pts[:,2]))
 assert min(gaps[:,1:].min(),cr.min())>0
 save('adjust',np.c_[rows,gaps,cr],'leg,t,use,E1,E2,W1,W2,F1,F2,rail,mu,shear,elbowGap,floor,wall,limbWall,wristGap,bodyGap,linkGap')
 verify44.validate(.4)
 import handoff
if __name__=='__main__':variant()
