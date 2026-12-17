from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v45'))
from rock45 import *
h0,A,_=bases()
def geom(h,R,a):
 t,b=np.radians([h,max(a,h0)])
 if t<=b:return rail,A.world(rail)[2]
 return rail+[R*(np.cos(b)-np.cos(t)),0,R*(np.sin(b)-np.sin(t))],A.world(rail)[2]-R*(t-b)
def roll(h,R,a):
 pt,Z=geom(h,R,a)
 B=copy(A);B.o=A.o+np.array([0,0,Z])-A.world(pt)+[A.world(pt)[0],0,0]
 return turn(h,0,-1.347,1.347,pt,B)
def clearance46(Q,omit=()):
 vals=[]
 for n,m,x,y,k,w,H,l in boxes+extra:
    if n.startswith('runner') or n=='cross0' or n in omit:continue
    vals.append((Q.world(np.array([x,y,k]))[1]-abs(Q.T[:,1])@np.array([w,H,l])/2,n))
 return min(vals)
def effort(h,R,a,m=30,mu=.25):
 Q,v,c,g=roll(h,R,a)
 return solve45(Q,v,c,'rail',mu,6,m,point=geom(h,R,a)[0],pair=True)
if __name__=='__main__':
 for R,a in [(2,5),(4,4),(6,4),(8,3),(12,3)]:
    print(R,a)
    for h in [8,10,12,14,16,18]:
        Q,v,c,g=roll(h,R,a)
        print(h,geom(h,R,a)[0][2].round(2),round(clearance46(Q)[0],3),clearance46(Q,['lower'])[1],round(clearance46(Q,['lower'])[0],3),round(feet(Q,v),3),g,round(effort(h,R,a)[0],3))
