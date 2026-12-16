import sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'forester_v33'))
from profile33 import *
import csv
def bounds(a,p=0,mode='split',sh=0,dr=0):
 s=np.sin(a);c=np.cos(a)
 upper=[limits(body,a),shoulders(a)-sh*s]
 lower=[limits(box(-1.276,0,.40,1.6),a),np.array([-1,1])[:,None]*(.14*s+.75*c)]
 if mode=='cut':
    upper=[shoulders(a)-sh*s]
    for L,cond in [(upper,True),(lower,False)]:
        points=[box(x,y,w,h) for name,m,x,y,z,w,h,l in boxes[:-1] if (z>=1.8)==cond]
        if cond:points.append(box(0,0,1.21,1.16))
        L.append(limits(np.vstack(points),a))
 if mode=='separate':
    upper=[limits(body,a)]
    lower.append(shoulders(a)-sh*s)
 lower.append(drive(a)-dr*s)
 return combine(*upper)-p*s,combine(*lower)-p*s
def grid(a,p=0,mode='split',sh=0,dr=0):
 u,l=bounds(a,p,mode,sh,dr)
 return np.maximum(u[1,:,None],l[1])-np.minimum(u[0,:,None],l[0])
def path(W,delta,order=0):
 # monotone motion can be decomposed into steps along the lattice axes or diagonal
 n=len(W);D=np.full((n+1,n+1),np.inf);D[0,0]=0
 for i in range(n):
    for j in range(max(0,i-delta),min(n,i+delta+1)):
        if order*(i-j)<0:continue
        D[i+1,j+1]=max(W[i,j],min(D[i,j],D[i,j+1],D[i+1,j]))
 i=j=n;out=[]
 while i and j:
    out.append([i-1,j-1,W[i-1,j-1]])
    _,i,j=min((D[x,y],x,y) for x,y in [(i-1,j-1),(i-1,j),(i,j-1)])
 return D[-1,-1],np.array(out[::-1])
if __name__=='__main__':
 a=np.deg2rad(np.linspace(0,90,181))
 for mode in ['split','cut','separate']:
    for p in [-1.5,-1,-.5,0,.5]:
        w=grid(a,p,mode)
        print(mode,p,np.round([path(w,d)[0] for d in [0,30,60,180]],4))
def collisions(delta,p=0):
 # Positive delta = upper angle minus lower angle. Coordinates of lower modules in upper frame.
 results=[]
 for name,m,x,y,z,w,h,l in boxes[:-1]:
    for tag,X0,rad,za,zb in [('rack',.50,.085,-.76,1.50),('flange',.50,.22,1.50,1.556),('body',.50,.153,1.556,2.9)]:
        if z-l/2>zb or z+l/2<za:continue
        for sign in (-1,1):
            xx=p+(X0-p)*np.cos(delta)-sign*1.04*np.sin(delta)
            yy=(X0-p)*np.sin(delta)+sign*1.04*np.cos(delta)
            d=np.hypot(np.maximum(abs(xx-x)-w/2,0),np.maximum(abs(yy-y)-h/2,0))-rad
            results.append((d,name,tag,sign))
 return results
