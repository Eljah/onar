from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v38'))
from limbs import *
M=poses()
W=M['W']
sh=.3125
cx=M['cx'][0]
cz=M['cz']
# Axes x across road, y above floor, z along torso. Rotate about bottom shoulder contact.
extra=[("upper",25,-1.858,s*.982,3.75,.024,.12,.4) for s in (-1,1)]+[("lower",25,-1.75,s*.982,-.10,.24,.12,.4) for s in (-1,1)]+[('head',0,0,0,4.175,1.21,1.16,1.55)]
class Pose:
 def __init__(self,deg=0,lift=0):
    p=np.radians(deg);c,s=np.cos(p),np.sin(p)
    self.T=np.array([[1.,0,0],[0,-c,-s],[0,-s,c]])
    self.o=np.array([.6625,1.49*c+2.8*s+lift,2.8+1.49*s-2.8*c])
    self.cg=self.world(np.array([cx-.6625,0,cz]))
    self.Js=self.world(np.array([[-.35,-1.35,2.8],[-.35,1.35,2.8],[0,-.43,0],[0,.43,0]]))
 def world(self,p):return p@self.T+self.o
 def local(self,p):return (p-self.o)@self.T
def gap(p):
 p=p.reshape(-1,3).copy();p[:,1]=abs(p[:,1])
 g=np.minimum(original(None,p,1)[:3].min(0),sector(p,0))
 for name,m,x,y,z,w,h,l in boxes+extra:
    if y<0:continue
    d=np.maximum(0,abs(p-[x,y,z])-np.array([w,h,l])/2)
    g=np.minimum(g,np.sqrt((d*d).sum(1)))
 return g
def sample(P,Q,r,n=40):
 v=np.linspace(0,1,n+1);dist=np.linalg.norm(P-Q,axis=-1)
 return gap(P[:,None,:]+(Q-P)[:,None,:]*v[None,:,None]).reshape(len(P),-1).min(1)-r-dist/(2*n)
def filterbody(pose,J,K,D,r,n):
 j,k,d=map(pose.local,(J,K,D))
 ok=np.ones(len(k),bool)
 for a,b in [(j,k),(k,d)]:
    # coarse rejection then refine
    for f in (4,16,n):
        idx=np.where(ok)[0]
        if not len(idx):return ok
        g=sample(a[idx],b[idx],r,f)
        if f!=n:g+=norm(a[idx]-b[idx])/(2*f)
        ok[idx]=g>=0
 return ok
def opts(pose,j,g=.2,n=72,screen=True):
 arm=j<2;J=pose.Js[j];r=.14 if arm else .32
 x,z=np.meshgrid(np.arange(-1,1.01,g),np.arange(2.8,6.61,g) if arm else np.arange(-4.8,.01,g))
 D=np.c_[x.ravel(),np.full(x.size,.48 if arm else .50),z.ravel()]
 K,ok,cap=chains(J,D,arm,n)
 good=ok[:,None]&(abs(K[:,:,0])<=1.5-r)&(K[:,:,1]>=r)&(abs((K-J)@pose.T[1])<(.707107*(1.85 if arm else 2.5)))
 if not arm:good&=(K[:,:,1]-.5>=2.5*np.cos(np.radians(51)))
 a,b=np.where(good);K=K[a,b];D=D[a]
 if screen:
    valid=filterbody(pose,np.broadcast_to(J,K.shape),K,D,r,60)
    K,D,a=K[valid],D[valid],a[valid]
 rows=[]
 for off in ([0] if arm else [0,.4,.8,1.2,1.55]):
    P=D+[0,0,off]
    f=np.minimum((68.937 if arm else 356.07)/np.maximum(norm((P-J)[:,[0,2]]),1e-8),(cap if arm else cap[a])/np.maximum(norm((P-K)[:,[0,2]]),1e-8))
    if off:f=np.minimum(f,111.666/off)
    rows.append(np.c_[P,f,D,K])
 return np.vstack(rows)
if __name__=='__main__':
 for h in [.05,.30,.6]:
    p=Pose(0,h);print(h,p.cg,p.Js)
    a=[opts(p,j) for j in range(4)]
    print([len(v) for v in a],support([(v[:,:3],v[:,3]) for v in a],p.cg[0],p.cg[2])/W,flush=True)
