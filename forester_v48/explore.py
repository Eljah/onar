from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v47'))
from load48 import *
def state48(h,d=1.4,b=.25,foot=.5):
 vstart[2,:2,2]=D[:2,2]-d
 vstart[2,2:,2]=D[2:,2]-b
 vstart[2,2:,1]=foot
 return turn(h,0,-1.347,1.347,P,base) if h>=36 else roll(h,R,a)
def run(h,d,b):
 Q,v,c,g=state48(h,d,b)
 def f(k,m):return solve48(Q,v,c,'rail',.25,k,m,point=P if h>=36 else geom(h,R,a)[0],pair=True)[0]
 print(h,d,b,g,np.round([norm(v[0,0]-v[2,0]),v[0,0,1],f(6,30),f(2,30),f(7,2),f(9,0)],3))
if __name__=='__main__':
 for h in [33,36,39,40.5]:
    for b in [0,.2,.5]:run(h,1.4,b)
 for h in range(42,71,3):run(h,1.4+(h-40)*.09,.5)
