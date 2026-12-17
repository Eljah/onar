from sector import *
from check import clear,newpads
from scipy.interpolate import PchipInterpolator
def follow(m):
 a=m['a'];n=len(a);i=np.arange(n);start=a>73.365983314;end=a<19.95446818
 A,B,C,M=m['mass'];cx=m['x']+(A*np.sin(m['t'])+B*np.sin(m['u']))/M;cz=C/M;W=M*.00981
 xb=np.array([contact(m,j)[1] for j in i])
 e,k=m['e'],m['k']
 xe=np.where(start,.16,1.33)
 xk=np.where(start,-1.18,np.interp(a,[0,20,35,50,65,73.366],[-1.0,-1.0,-.63,-.02,.49,.74]))
 ze=2.8+dz(e,xe);zk=-dz(k,xk)
 # Before dual contact, solve longitudinal position of knee with fixed elbow load.
 E0=30+4.0564069*(90-a)/(90-73.366)
 lo=np.full(n,-1.18);hi=np.full(n,.3)
 for _ in range(50):
    mid=(lo+hi)/2
    K0=(W*(2.8-cz)+E0*(ze-2.8))/(2.8+dz(k,mid))
    residual=E0*(xe-xb)+K0*(mid-xb)-W*(cx-xb)
    lo=np.where(residual<0,mid,lo);hi=np.where(residual>=0,mid,hi)
 xk=np.where(start,mid,xk);zk=-dz(k,xk)
 # Feasible range for knee load. Other loads affine in K.
 low=np.zeros(n);high=356.07/k[1]
 c0=W*(cx-xb)/(xe-xb);c1=(xb-xk)/(xe-xb)
 def le(p,q):
    nonlocal low,high
    with np.errstate(divide="ignore"):
        low=np.where(p<0,np.maximum(low,q/p),low)
        high=np.where(p>0,np.minimum(high,q/p),high)
 le(-c1,c0);le(c1,68.937/e[1]-c0);le(1+c1,W-c0)
 l=np.where(end,.39,-.30);r=np.where(end,4.97,3.95)
 le(c1*(ze-l)+zk-l,W*(cz-l)-c0*(ze-l))
 le(-c1*(ze-r)-zk+r,-W*(cz-r)+c0*(ze-r))
 K=np.where(start,K0,low+.73*(high-low));E=np.where(start,E0,c0+c1*K)
 F=W-E-K;z=(W*cz-E*ze-K*zk)/F
 return locals()
def report(r):
 for j in [slice(0,134),slice(134,615),slice(615,None)]:
    E,K,e,k=[r[t] for t in ('E','K','e','k')]
    print(np.c_[r['a'],E,K,E*e[1],K*k[1]][j].min(0).round(3),np.c_[r['a'],E,K,E*e[1],K*k[1]][j].max(0).round(3))
def checkpath(r):
 m=r['m'];gaps=[]
 newpads[:]=[("upper",25,-1.858,sg*.982,3.75,.024,.12,.4) for sg in [-1,1]]+[("lower",25,-1.75,sg*.982,-.10,.24,.12,.4) for sg in [-1,1]]
 for tag,R,Z,L in [('e',.14,2.8,1.85),('k',.32,0,2.5)]:
    v=m[tag];P=np.c_[v[0],v[3]+R,np.full(len(v[0]),Z)]
    Q=np.c_[r['x'+tag],np.full(len(P),R),r['z'+tag]]
    assert np.max(abs(np.linalg.norm(Q-P,axis=1)-L))<1e-6
    ang=m['t' if tag=='e' else 'u']
    angle=np.degrees(np.arcsin(((Q[:,0]-P[:,0])*np.cos(ang)-(Q[:,1]-P[:,1])*np.sin(ang))/L))
    body=clear(m,P,Q,R)-L/200
    u=m['u'];s=np.sin(u);c=np.cos(u)
    def distance(f):
        x,y,z=(P+(Q-P)*f).T;x-=m['x'];y-=m['h']
        pts=np.c_[.6+x*s+y*c,x*c-y*s,z]
        return work.gap(None,pts,1).min(0)-R-L/400
    g=np.minimum.reduce([distance(f) for f in np.linspace(0,1,201)])
    print(tag,angle.min(),angle.max(),g.min(),m['a'][g.argmin()])
    gaps.extend([angle,body,g])
 return gaps
