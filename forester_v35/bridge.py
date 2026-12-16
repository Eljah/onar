from check import *
from scipy.optimize import brentq,linprog
m=motion();m['mass']=modified(dict(m,mass=mass()))
i=133
# x of rear pad = -1.87, shoulder = -.35; depth difference 1.52
t=brentq(lambda t:1.52*np.cos(t)-.308*np.sin(t)-.14,m['t'][i+1],m['t'][i])
print(np.degrees(t))
p=(m['t'][i]-t)/(m['t'][i]-m['t'][i+1]);u=m['u'][i]*(1-p)+m['u'][i+1]*p
s,c=np.sin(t),np.cos(t);h=.95*c+1.35*s+.14
from search import bounds
U=bounds(np.array([t]),.6,'split',.35)[0][:,0];L=bounds(np.array([u]),.6,'split',.35)[1][:,0]
x=-(max(U[1],L[1],.12)+min(U[0],L[0],-.12))/2
A,B,C,M=m["mass"];A-=122.9;C-=45;cx=x+(A*s+B*np.sin(u))/M;cz=C/M;W=.00981*M
S=x-.95*s+1.35*c;K=x-.6*np.sin(u)+.43*np.cos(u);D=x-2.47*s+1.042*c
v=h-.6*np.cos(u)-.43*np.sin(u)-.32;rk=np.sqrt(6.25-v*v)
newpads[:]=[("upper",25,-1.858,sg*.982,3.75,.024,.12,.4) for sg in [-1,1]]+[("lower",25,-1.75,sg*.982,-.10,.24,.12,.4) for sg in [-1,1]]
rows=[]
for f in np.linspace(0,1,201):
 e,k=np.array([.39,-1.18])*(1-f)+np.array([1.33,.74])*f
 ze=2.8+np.sqrt(1.85**2-(e-S)**2);zk=-np.sqrt(rk**2-(k-K)**2)
 mat=np.array([[1]*5,[e,k,S,D,D],[ze,zk,2.8,-.30,3.95]])
 # restrict to one type of body support at start and finish
 res=linprog([0,1,0,0,0],A_eq=mat,b_eq=W*np.array([1,cx,cz]),bounds=[(0,68.937/1.85),(0,356.07/rk),(0,0 if f==1 else None)]+[(0,0 if f==0 else None)]*2)
 rows.append([f,e,ze,k,zk,*(res.x if res.success else [np.nan]*5)])
r=np.array(rows)
print('failed',r[np.isnan(r[:,5]),0][:10],r[0],r[-1],np.nanmin(r[:,6]))
save('bridge',r,'fraction,E,Ze,K,Zk,elbow,knee,shoulder,padLow,padHigh')
def phase(e,ze,k,zk,off):
 mat=np.array([[1]*5,[e,k,S,D,D],[ze,zk,2.8,-.30,3.95]])
 caps=[68.937/1.85,356.07/rk,None,None,None]
 for j in off:caps[j]=0
 res=linprog([1,1,0,0,0],A_eq=mat,b_eq=W*np.array([1,cx,cz]),bounds=[(0,y) for y in caps])
 assert res.success
 return res.x
e0,z0,k0,w0=r[0,1:5];e1,z1,k1,w1=r[-1,1:5]
forces=np.array([r[0,5:],phase(e0,z0,k0,w0,[0,1]),r[-1,5:]])
assert np.isfinite(forces).all()
print(forces)
save('handoff',forces,'elbow,knee,shoulder,padLow,padHigh')
def sweep(tag,x0,x1,side):
 f=np.linspace(0,1,301);o=f*0
 if tag=='e':
    j=S;R=.14;Z=2.8;L=1.85;H=R;ang=t
    X=x0*(1-f)+x1*f;Y=R+.15*np.sin(np.pi*f);Zq=Z+np.sqrt(L**2-(X-j)**2-(Y-H)**2)
 else:
    j=K;R=.32;Z=0;L=2.5;H=v+R;ang=u
    X=k0*(1-f)+k1*f;Y=R+.15*np.sin(np.pi*f)
    Zq=-np.sqrt(L**2-(X-K)**2-(Y-H)**2)
 P=np.c_[o+j,o+H,o+Z];Q=np.c_[X,Y,Zq]
 d=clear(dict(x=o+x,h=o+h,t=o+t),P,Q,R)
 from work import gap
 def gd(b):
    dx,dy,dz=(P+b*(Q-P)).T; dx-=x;dy-=h
    return gap(None,np.c_[.6+dx*np.sin(u)+dy*np.cos(u),dx*np.cos(u)-dy*np.sin(u),dz],1).min(0)-R
 driv=np.minimum.reduce([gd(b) for b in np.linspace(0,1,501)])
 print("drive",driv.min())
 alpha=np.degrees(np.arcsin(((X-j)*np.cos(ang)-(Y-H)*np.sin(ang))/L))
 print(tag,max(abs(alpha)),d.min())
 return np.c_[f,Q,alpha,d,driv]
save("swing",np.vstack([sweep("e",e0,e1,1),sweep("k",k0,k1,0)]),"fraction,X,height,Z,angle,gap,drive")
