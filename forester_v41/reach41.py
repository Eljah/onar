from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'forester_v39'))
from find import *
from scipy.optimize import linprog
data=np.loadtxt(root/'forester_v39/chosen.csv',delimiter=',',skiprows=1)
arc=np.loadtxt(root/'forester_v40/arc.csv',delimiter=',',skiprows=1)[901:1802]
corr=np.loadtxt(root/'forester_v40/corridor.csv',delimiter=',',skiprows=1)
def position(a):
 i=round(a*10);P=pose(1);c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
 local=P.local(P.Js);P.o=P.world(np.array([.6,0,0]))+[corr[i,4],arc[i,3],0]
 P.T=np.array([[c,-s,0],[s,c,0],[0,0,1]])@P.T
 P.local=lambda v:(v-P.o)@P.T.T
 P.o-=P.T[0]*.6;P.Js=P.world(local)
 return P
def options(P,j,n=50000,seed=42):
 rng=np.random.default_rng(seed+j)
 arm=j<2;r=.14 if arm else .32
 D=np.c_[rng.uniform(-1.02,1.02,n),np.full(n,.48 if arm else .5),rng.uniform(.2,6.6,n) if arm else rng.uniform(-4.9,-2.55,n)]
 h=rng.uniform(0,2*np.pi,n)
 K,ok,cap=joints(P,j,D,h)
 ix=np.where(ok)[0][:(5000 if arm else 100)]
 if arm:ix=ix[gap(P.local(D[ix]))>.48]
 ix=ix[filterbody(P,np.broadcast_to(P.Js[j],K[ix].shape),K[ix],D[ix],r,80)]
 return np.c_[D[ix],h[ix],K[ix],cap[ix]]
if __name__=='__main__':
 for a in (0,5,10,15,20,30,45,60,75,90):
    P=position(a);o=[options(P,j) for j in range(4)]
    print(a,P.Js[0].round(2),[len(v) for v in o],np.round(np.percentile(o[0][:,2],[0,100]),2) if len(o[0]) else '-')
