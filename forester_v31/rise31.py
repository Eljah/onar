import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v30'))
from rise import *
from pack import D0
# s, angle, hip z, d, hand vertical force (one), seat support fraction
keys31=np.array([[0,70,H0,1.65,0,1],[40,114,H0,1.65,0,1],
 [50,114,H0,1.65,82,0],[62,119,1.27,1.53,60,0],
 [74,125,1.45,1.39,41,0],[84,131,1.50,1.35,28,0],[92,131,1.50,1.35,0,0],
 [104,130,1.90,1.05,0,0],[116,126,2.4,.84,0,0],
 [128,118,3.2,.54,0,0],[140,107,4.2,.04,0,0],[154,98,5.05,-.35,0,0],[164,90,5.05,-.35,0,0]])
def smooth31(u):
 u=np.clip(u,0,1)
 return u**3*(10-15*u+6*u*u)
def calc(dt=.05,left=0,right=0,ground=0,span=1.38):
 t=np.linspace(-24,164,round(188/dt)+1)
 j=np.clip(np.searchsorted(keys31[:,0],t)-1,0,len(keys31)-2)
 b,e=keys31[j],keys31[j+1]
 a,H,d,F,frac=(b+(e-b)*smooth31((t-b[:,0])/(e[:,0]-b[:,0]))[:,None]).T[1:]
 si,co=np.sin(np.radians(a)),np.cos(np.radians(a))
 def pt(x,z):return np.stack(np.broadcast_arrays(x+0*t,z+0*t),1)
 B=pt(-d,H);S=pt(-d-2.8*co,H+2.8*si);A=pt(0,.5)
 R=np.hypot(d,H-.5);l=np.sqrt(6.25-(R**2+.13**2)/4)/R
 K=pt(-d/2+l*(H-.5),(H+.5)/2+l*d)
 beta=np.arccos((R**2+.13**2)/12.5-1)
 cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta+np.radians(13)))
 lever=2.08*.53*np.sin(beta+np.radians(13))/cyl
 hipang=np.degrees(np.arctan2(B[:,0]-K[:,0],H-K[:,1]))+90-a
 ankang=np.degrees(np.arctan2(K[:,0],K[:,1]-.5))
 # Independent seat angle; return to the torso only after lift-off
 phi=70+np.degrees(np.arcsin((ground+radius-H0)/hypot(ax,az))-np.arcsin((radius-H0)/hypot(ax,az)))
 angle=phi+(a-phi)*smooth31((t-92)/36)
 u,v=np.sin(np.radians(angle)),np.cos(np.radians(angle))
 seat=pt(-d+ax*u-az*v,H+ax*v+az*u)
 assert abs(seat[0,1]-radius-ground)<1e-8
 mass=[m for m,x,h in core];pos=[pt(-d+x*si-h*co,H+x*co+h*si) for m,x,h in core]
 assert core[-1]==(350,ax,az)
 pos[-1]=seat
 n=len(pos);lat=[0.]*n;arms=[];reach=[];clear=[]
 for side,level in enumerate([left,right]):
    q=smooth31((t+24)/24)
    start=1.65-(D0-5.15)
    J=pt(-start+(start-span)*q,.48+level*q+1.6*q*(1-q));D=J-S;L=np.linalg.norm(D,axis=1)
    reach.append(L[t<=92])
    m=(L**2+1.85**2-1.95**2)/(2*L**2)
    E=S+m[:,None]*D+np.sqrt(np.maximum(0,1.85**2/L**2-m*m))[:,None]*D[:,::-1]*[1,-1]
    idx=round(116/dt);f=smooth31((t-92)/62)
    def seg(D,g,length):
        th=np.arctan2(D[idx,0],-D[idx,1])
        th=th+(g-th)*f
        return length*pt(np.sin(th),-np.cos(th))
    newE=S+seg(E-S,-.13,1.85);newJ=newE+seg(J-E,.34,1.95)
    E[t>92]=newE[t>92];J[t>92]=newJ[t>92]
    arms.append((E,J));clear.append((J[:,1]-.48-np.where(J[:,0]<-span-.55,0,level)).min())
    pos.extend([(B+K)/2,(K+A)/2,A,pt(1.67,.19) if side==0 else A+.44*(K-A),(S+E)/2,E,(E+J)/2,J])
    mass.extend([900,600,980,250,540,260,407,600])
    lat.extend((1-2*side)*np.array([.4625,.5275,.56,.5314 if side==0 else .525,1.27,1.27,1.27,1.27]))
 X=np.stack(pos,axis=1)
 forces=(np.diff(np.pad(X,((1,1),(0,0),(0,0)),mode='edge'),axis=0,n=2)/dt**2+[0,9.81])*np.array(mass)[None,:,None]*.001
 def moment(O,sl):
    x,h=(X[:,sl]-O[:,None]).transpose(2,0,1);fx,fz=forces[:,sl].transpose(2,0,1)
    return (x*fz-h*fx).sum(1)
 total=moment(B*0,slice(None))
 U=frac*total/seat[:,0]
 P=(total+2*span*F-seat[:,0]*U)/2
 fx,fz=forces.sum(1).T
 yaw,roll=np.einsum('ijk,j->ki',forces,lat)
 tau=[];foot=[]
 for side,(E,J) in enumerate(arms):
    j=n+side*8
    Ts=F*(-span-S[:,0])-moment(S,slice(j+4,j+8))
    Te=F*(-span-E[:,0])-moment(E,slice(j+6,j+8))
    Vx=(fx+(1-2*side)*yaw/.56)/2
    Vz=(fz-U-2*F+(1-2*side)*roll/.56)/2
    def leg(O,sl):return -P+O[:,0]*Vz-O[:,1]*Vx+moment(O,sl)
    Th=leg(B,slice(j,j+4));Tk=leg(K,slice(j+1,j+4));Ta=leg(A,slice(j+2,j+3+(j==n)))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=np.where(Tk>=0,bore,rod)
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    tau.append(np.c_[abs(Ts),abs(Te),abs(Th),pk,abs(Ta),abs(P/Vz),abs(Vx/Vz)])
    foot.append(Vz)
 loads=np.maximum(*tau)
 use=np.max(loads/[68.937,49.851,356.07,33,111.666,1.55,.35],axis=1)
 torque=abs((seat[:,0]+d)*U-moment(B,slice(n-1,n)))
 y=np.c_[t,a,H,d,angle,U,F,*foot,loads,cyl,hipang,ankang,torque,use,X[:,:,0]@np.array(mass)/M,P/foot[0]]
 return locals()
