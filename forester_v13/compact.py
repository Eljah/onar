"""Check the full roll diameter of the triangulated ONAR mesh."""
from pathlib import Path
import sys,os,inspect,subprocess,csv
import numpy as np
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
from math import sin,cos,sqrt,atan2,pi
root=Path(__file__).resolve().parent
v=root.parent/'forester_v12'
sys.path.insert(0,str(v))
os.chdir(root)
subprocess.run(['gcc','-shared','-fPIC','-O3',str(v/'raster.c'),'-o','raster.so','-lm'],check=True)
import animate as a
from rise import X,Y,Z,point,unit,pose
def packed(t):
 H,U,F,S,E,M,K,A=pose(-4)
 S=S-recess*Z
 # Link lengths fixed. Both elbows and wrists remain outside the pack.
 def link(o,y,z,L,d):
    return o+d*sqrt(L*L-(z-o[2])**2-(y-o[1])**2)*X+(y-o[1])*Y+(z-o[2])*Z
 E=link(S,1.119,H[2]-.71,2.1,-1)
 M=link(E,1.035,H[2]-.34,2.25,-1)
 K=link(H+.43*Y,.50,H[2]-.53,2.50,1)
 A=link(K,.56,H[2]-.86,2.50,1)
 return H,U,F,S,E,M,K,A
# Clip the forward surfaces to a new housing depth. This specifies
# a redesign of the housing, not an actuator on the existing robot.
src=inspect.getsource(a.model).replace('def model(t):','def modified(t):').replace('def panel(x,z,sz,col):box(H+x*F+z*U,sz,col,F,Y,U)','''def panel(x,z,sz,col):
    lo=x-sz[0]/2;hi=min(x+sz[0]/2,cap)
    if hi>lo:box(H+(hi+lo)/2*F+z*U,[hi-lo,*sz[1:]],col,F,Y,U)''').replace('cyl(H+2.8*U','cyl(H-recess*Z+2.8*U')
exec(src,a.__dict__)
def mesh(depth=2,offset=0,fold=True):
 global cap,recess
 a.cap=depth;recess=a.recess=offset
 a.pose=packed if fold else pose
 tri,col=a.modified(-4)
 a.pose=pose
 return tri,col
def hull(tri):
 q=tri.reshape(-1,3)[:,1:];return q[ConvexHull(q).vertices]
def calc(tri):
 q=hull(tri)
 diff=q[:,None]-q[None,:];dist=np.linalg.norm(diff,axis=2)
 i,j=np.unravel_index(dist.argmax(),dist.shape)
 return dist.max(),np.degrees(atan2(*(q[i]-q[j])[::-1]))%180,np.ptp(q[:,1]),np.ptp(q[:,0]),*q[i],*q[j]
def sweep():
 cases=[('v12',2,0,False),('extended',2,0,True),('housing',.60,0,True),('v13',.60,.36,True)]
 with open('results/designs.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('case cap offset width_max angle_deg side back y1 z1 y2 z2'.split())
    for label,d,r,k in cases:
        tri,_=mesh(d,r,k)
        w.writerow([label,d,r,*np.round(calc(tri),6)])
 with open('results/roll.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('case angle width centered_y free_y slip_distance free_envelope'.split())
    for label,d,r,k in cases:
        tri,_=mesh(d,r,k);q=hull(tri)-[0,1.94]
        free=slip=old=0;left=1e6;right=-1e6
        for j in range(1801):
            rad=j*pi/1800;step=pi/1800
            u=q@[cos(rad),-sin(rad)];center=-(min(u)+max(u))/2
            if j:
                dy=step*min(q@[sin(rad-step/2),cos(rad-step/2)])
                free+=dy;slip+=abs(center-old-dy)
            old=center
            left=min(left,free+min(u));right=max(right,free+max(u))
            w.writerow([label,*np.round([j/10,np.ptp(u),center,free,slip,right-left],6)])
            if j in (900,1800):print(label,j/10,free,slip,right-left)
if __name__=='__main__':sweep()
